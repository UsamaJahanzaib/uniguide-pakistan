import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { registerHooks } from 'node:module';
import { fileURLToPath, pathToFileURL } from 'node:url';
import React from 'react';
import { renderToStaticMarkup } from 'react-dom/server';
import ts from 'typescript';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const frontendRoot = path.resolve(__dirname, '..');
const srcRoot = path.join(frontendRoot, 'src');

// Minimal sessionStorage + import.meta.env shim for Node test execution
const storageMap = new Map();
globalThis.sessionStorage = {
  getItem: (k) => (storageMap.has(k) ? storageMap.get(k) : null),
  setItem: (k, v) => storageMap.set(k, String(v)),
  removeItem: (k) => storageMap.delete(k),
  clear: () => storageMap.clear(),
};

// Resolve '@/' alias and extensionless TS/TSX imports in Node 24
registerHooks({
  resolve(specifier, context, nextResolve) {
    if (specifier.startsWith('@/')) {
      const base = path.join(srcRoot, specifier.slice(2));
      for (const ext of ['.ts', '.tsx', '.js', '.mjs']) {
        if (fs.existsSync(base + ext)) {
          return nextResolve(pathToFileURL(base + ext).href, context);
        }
      }
    }
    if (specifier.startsWith('.') && context.parentURL?.startsWith('file:')) {
      const parentDir = path.dirname(fileURLToPath(context.parentURL));
      const base = path.resolve(parentDir, specifier);
      if (!fs.existsSync(base)) {
        for (const ext of ['.ts', '.tsx']) {
          if (fs.existsSync(base + ext)) {
            return nextResolve(pathToFileURL(base + ext).href, context);
          }
        }
      }
    }
    return nextResolve(specifier, context);
  },
  load(url, context, nextLoad) {
    if (url.endsWith('.tsx')) {
      const source = fs.readFileSync(fileURLToPath(url), 'utf8');
      const { outputText } = ts.transpileModule(source, {
        compilerOptions: {
          module: ts.ModuleKind.ESNext,
          target: ts.ScriptTarget.ES2022,
          jsx: ts.JsxEmit.ReactJSX,
        },
        fileName: fileURLToPath(url),
      });
      return { format: 'module', shortCircuit: true, source: outputText };
    }
    return nextLoad(url, context);
  },
});

const { resolveEnv } = await import('../src/constants/env.ts');
const { tokenStorage } = await import('../src/api/tokenStorage.ts');
const { apiClient, isRefreshExcludedUrl } = await import('../src/api/client.ts');
const { authApi } = await import('../src/services/authApi.ts');
const { Modal } = await import('../src/components/ui/Modal.tsx');
const { Dropdown } = await import('../src/components/ui/Dropdown.tsx');
const axiosModule = await import('axios');
const axios = axiosModule.default;

test('H-02 & H-03: TypeScript contracts match backend auth and publication schemas', () => {
  const apiTs = fs.readFileSync(path.join(srcRoot, 'types/api.ts'), 'utf8');
  // H-02: TokenPairResponse has role and excludes expires_in
  const tokenBlock = apiTs.match(/export interface TokenPairResponse \{[\s\S]*?\}/)?.[0] ?? '';
  assert.match(tokenBlock, /role:\s*UserRole/);
  assert.doesNotMatch(tokenBlock, /expires_in/);

  // H-03: WorkflowTransitionResponse matches backend publication.py
  const wfBlock = apiTs.match(/export interface WorkflowTransitionResponse \{[\s\S]*?\}/)?.[0] ?? '';
  for (const field of [
    'entity_type: string',
    'entity_id: string',
    'publication_state: PublicationState',
    'submitted_by: string | null',
    'approved_by: string | null',
    'approved_at: string | null',
    'published_at: string | null',
  ]) {
    assert.ok(wfBlock.includes(field), `Missing field in WorkflowTransitionResponse: ${field}`);
  }
  assert.doesNotMatch(wfBlock, /previous_state|current_state|actor_user_id/);
});

test('M-03: Production environment safeguards reject unset, localhost, and synthetic dev data', () => {
  assert.throws(
    () => resolveEnv({ VITE_APP_ENV: 'production' }),
    /VITE_API_BASE_URL must be explicitly set in production/,
  );
  assert.throws(
    () => resolveEnv({ VITE_APP_ENV: 'production', VITE_API_BASE_URL: 'http://127.0.0.1:8000/api/v1' }),
    /cannot target localhost in production/,
  );
  assert.throws(
    () => resolveEnv({ VITE_APP_ENV: 'production', VITE_API_BASE_URL: 'http://localhost:8000/api/v1' }),
    /cannot target localhost in production/,
  );
  assert.throws(
    () =>
      resolveEnv({
        VITE_APP_ENV: 'production',
        VITE_API_BASE_URL: 'https://api.uniguide.edu.pk/api/v1/',
        VITE_USE_SYNTHETIC_DEV_DATA: 'true',
      }),
    /VITE_USE_SYNTHETIC_DEV_DATA cannot be enabled in production/,
  );

  const prod = resolveEnv({
    VITE_APP_ENV: 'production',
    VITE_API_BASE_URL: 'https://api.uniguide.edu.pk/api/v1/',
    VITE_USE_SYNTHETIC_DEV_DATA: 'false',
  });
  assert.equal(prod.API_BASE_URL, 'https://api.uniguide.edu.pk/api/v1');
  assert.equal(prod.APP_ENV, 'production');
  assert.equal(prod.USE_SYNTHETIC_DEV_DATA, false);

  const dev = resolveEnv({});
  assert.equal(dev.API_BASE_URL, 'http://127.0.0.1:8000/api/v1');
  assert.equal(dev.APP_ENV, 'development');
});

test('M-02: Refresh exclusions prevent /auth/login and /auth/refresh 401 refresh loops', async () => {
  assert.equal(isRefreshExcludedUrl('/auth/login'), true);
  assert.equal(isRefreshExcludedUrl('/auth/refresh'), true);
  assert.equal(isRefreshExcludedUrl('/auth/me'), false);
  assert.equal(isRefreshExcludedUrl('/auth/logout'), false);

  tokenStorage.clear();
  tokenStorage.setTokens('old-access', 'stale-refresh');

  let refreshCalled = false;
  const origPost = axios.post;
  const origAdapter = apiClient.defaults.adapter;

  axios.post = async (url) => {
    if (String(url).includes('/auth/refresh')) refreshCalled = true;
    throw new Error('Should not refresh on /auth/login');
  };
  apiClient.defaults.adapter = async (config) => {
    const err = new axios.AxiosError('Unauthorized', '401', config, null, {
      status: 401,
      statusText: 'Unauthorized',
      headers: {},
      config,
      data: { error: { code: 'INVALID_CREDENTIALS', message: 'Bad login', request_id: null, details: [] } },
    });
    throw err;
  };

  try {
    await assert.rejects(() => authApi.login({ email: 'a@b.pk', password: 'password123' }), {
      code: 'INVALID_CREDENTIALS',
    });
    assert.equal(refreshCalled, false);
  } finally {
    axios.post = origPost;
    apiClient.defaults.adapter = origAdapter;
    tokenStorage.clear();
  }
});

test('M-01: Logout uses rotated refresh token when access token is missing or expired', async () => {
  tokenStorage.clear();
  // Simulate page reload: access token null in memory, refresh token present in sessionStorage
  storageMap.set('uniguide_refresh_token', 'refresh-v1');

  const calls = [];
  const origPost = axios.post;
  const origAdapter = apiClient.defaults.adapter;

  axios.post = async (url, body) => {
    calls.push({ kind: 'refresh', url, body });
    return {
      data: {
        access_token: 'access-v2',
        refresh_token: 'refresh-v2',
        token_type: 'bearer',
        role: 'admin',
      },
    };
  };
  apiClient.defaults.adapter = async (config) => {
    const parsedBody = typeof config.data === 'string' ? JSON.parse(config.data) : config.data;
    calls.push({ kind: 'api', url: config.url, auth: config.headers?.Authorization, body: parsedBody });
    return { status: 200, statusText: 'OK', headers: {}, config, data: { status: 'logged_out' } };
  };

  try {
    await authApi.logout();
    assert.equal(calls.length, 2);
    assert.equal(calls[0].kind, 'refresh');
    assert.deepEqual(calls[0].body, { refresh_token: 'refresh-v1' });
    assert.equal(calls[1].kind, 'api');
    assert.equal(calls[1].url, '/auth/logout');
    assert.equal(calls[1].auth, 'Bearer access-v2');
    assert.deepEqual(calls[1].body, { refresh_token: 'refresh-v2' });
    assert.equal(tokenStorage.getAccessToken(), null);
    assert.equal(tokenStorage.getRefreshToken(), null);
  } finally {
    axios.post = origPost;
    apiClient.defaults.adapter = origAdapter;
    tokenStorage.clear();
  }
});

test('M-01: Logout clears local session safely when refresh fails on expired session', async () => {
  tokenStorage.clear();
  storageMap.set('uniguide_refresh_token', 'expired-refresh');

  const origPost = axios.post;
  axios.post = async () => {
    throw new Error('Refresh expired');
  };

  try {
    await authApi.logout();
    assert.equal(tokenStorage.getAccessToken(), null);
    assert.equal(tokenStorage.getRefreshToken(), null);
  } finally {
    axios.post = origPost;
    tokenStorage.clear();
  }
});

test('M-04: Modal and Dropdown render required ARIA attributes and implement Escape/backdrop/outside-click handlers', () => {
  const modalHtml = renderToStaticMarkup(
    React.createElement(Modal, { open: true, title: 'Confirm Action', onClose: () => {} }, React.createElement('p', null, 'Body')),
  );
  assert.match(modalHtml, /role="dialog"/);
  assert.match(modalHtml, /aria-modal="true"/);
  assert.match(modalHtml, /aria-labelledby="[^"]+"/);
  assert.match(modalHtml, /aria-label="Close modal"/);

  const dropdownHtml = renderToStaticMarkup(
    React.createElement(Dropdown, {
      label: 'Actions',
      options: [{ label: 'View', onSelect: () => {} }],
    }),
  );
  assert.match(dropdownHtml, /aria-haspopup="menu"/);
  assert.match(dropdownHtml, /aria-expanded="false"/);

  // Verify source implementation has capture-phase Escape for Dropdown and defaultPrevented check + focus trap for Modal
  const modalSrc = fs.readFileSync(path.join(srcRoot, 'components/ui/Modal.tsx'), 'utf8');
  const dropdownSrc = fs.readFileSync(path.join(srcRoot, 'components/ui/Dropdown.tsx'), 'utf8');
  assert.match(modalSrc, /event\.key === 'Escape'/);
  assert.match(modalSrc, /event\.defaultPrevented/);
  assert.match(modalSrc, /event\.target === event\.currentTarget/);
  assert.match(modalSrc, /event\.key === 'Tab'/);
  assert.match(dropdownSrc, /addEventListener\('keydown', handleDocumentKeyDown, true\)/);
  assert.match(dropdownSrc, /addEventListener\('mousedown', handleOutsideClick\)/);
  assert.match(dropdownSrc, /event\.key === 'ArrowDown'/);
});

test('A11y regression: NotFoundPage does not nest <button> inside <Link>', () => {
  const notFoundSrc = fs.readFileSync(path.join(srcRoot, 'pages/NotFoundPage.tsx'), 'utf8');
  assert.doesNotMatch(notFoundSrc, /<Button/);
  assert.match(notFoundSrc, /<Link[\s\S]*to="\/"/);
});

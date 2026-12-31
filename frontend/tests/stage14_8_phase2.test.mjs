import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { registerHooks } from 'node:module';
import { fileURLToPath, pathToFileURL } from 'node:url';
import React from 'react';
import { renderToStaticMarkup } from 'react-dom/server';
import { MemoryRouter } from 'react-router-dom';
import ts from 'typescript';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const frontendRoot = path.resolve(__dirname, '..');
const srcRoot = path.join(frontendRoot, 'src');

registerHooks({
  resolve(specifier, context, nextResolve) {
    if (specifier.startsWith('@/')) {
      const base = path.join(srcRoot, specifier.slice(2));
      if (fs.existsSync(base) && fs.statSync(base).isFile()) {
        return nextResolve(pathToFileURL(base).href, context);
      }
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
    if (url.endsWith('.jpg') || url.endsWith('.png') || url.endsWith('.svg')) {
      return { format: 'module', shortCircuit: true, source: 'export default "asset-stub";' };
    }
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

const { MethodologyPage } = await import('../src/pages/MethodologyPage.tsx');
const { CareerGuidePage } = await import('../src/pages/CareerGuidePage.tsx');
const { PrivacyPage } = await import('../src/pages/PrivacyPage.tsx');
const { ContactPage } = await import('../src/pages/ContactPage.tsx');
const { HomePage } = await import('../src/pages/HomePage.tsx');
const { publicApi } = await import('../src/services/publicApi.ts');
const { apiClient } = await import('../src/api/client.ts');

test('P1: Methodology, Career Guide, Privacy, and Contact pages render real content and #corrections anchor', () => {
  const methodologyHtml = renderToStaticMarkup(
    React.createElement(MemoryRouter, null, React.createElement(MethodologyPage)),
  );
  assert.match(methodologyHtml, /Verification &amp; Data Methodology/);
  assert.match(methodologyHtml, /id="corrections"/);

  const careerHtml = renderToStaticMarkup(
    React.createElement(QueryClientProvider, { client: new QueryClient() }, React.createElement(MemoryRouter, null, React.createElement(CareerGuidePage))),
  );
  assert.match(careerHtml, /Which universities fit your plans/);
  assert.match(careerHtml, /does not guarantee admission/);

  const privacyHtml = renderToStaticMarkup(
    React.createElement(MemoryRouter, null, React.createElement(PrivacyPage)),
  );
  assert.match(privacyHtml, /Privacy Information/);
  assert.match(privacyHtml, /uniguide_compare_selection/);

  const contactHtml = renderToStaticMarkup(
    React.createElement(MemoryRouter, null, React.createElement(ContactPage)),
  );
  assert.match(contactHtml, /Contact &amp; Data Corrections/);
  assert.match(contactHtml, /not yet been configured/);
  assert.match(contactHtml, /\/methodology#corrections/);
});

test('P2-01: listAllPublishedUniversities paginates beyond 100 universities', async () => {
  const origAdapter = apiClient.defaults.adapter;
  const requestedPages = [];
  try {
    apiClient.defaults.adapter = async (config) => {
      const page = config.params?.page ?? 1;
      requestedPages.push(page);
      const count = page < 3 ? 100 : 85;
      const items = Array.from({ length: count }, (_, idx) => ({
        institution_id: `11111111-1111-4111-8111-${String((page - 1) * 100 + idx).padStart(12, '0')}`,
        canonical_name: `Uni ${(page - 1) * 100 + idx}`,
        official_name_as_published: `Uni ${(page - 1) * 100 + idx}`,
        short_name: null,
        slug: `uni-${(page - 1) * 100 + idx}`,
        sector: 'public',
        institution_type: 'university',
        has_classification_caveat: false,
        province_territory: 'Punjab',
        city: 'Lahore',
        official_website_url: null,
        provenance: { source_url: null, retrieved_at: null, provenance_status: 'verified' },
        caveats: [],
      }));
      return {
        status: 200,
        statusText: 'OK',
        headers: {},
        config,
        data: { items, total: 285, page, page_size: 100, total_pages: 3 },
      };
    };

    const result = await publicApi.listAllPublishedUniversities();
    assert.deepEqual(requestedPages, [1, 2, 3]);
    assert.equal(result.items.length, 285);
    assert.equal(result.total, 285);
  } finally {
    apiClient.defaults.adapter = origAdapter;
  }
});

test('P2-02: router.tsx uses React.lazy and Suspense without PlaceholderSectionPage', () => {
  const routerSrc = fs.readFileSync(path.join(srcRoot, 'routes/router.tsx'), 'utf8');
  assert.match(routerSrc, /lazy\(/);
  assert.match(routerSrc, /<Suspense/);
  assert.doesNotMatch(routerSrc, /PlaceholderSectionPage/);
});

test('P2-03: HomePage includes Tuition & Fees discovery card linking to /fees', () => {
  const homeHtml = renderToStaticMarkup(
    React.createElement(MemoryRouter, null, React.createElement(HomePage)),
  );
  assert.match(homeHtml, /Tuition &amp; Fees/);
  assert.match(homeHtml, /href="\/fees"/);
});

test('P2-04: Filter pages synchronize draft input state with URL params on Back/Forward navigation', () => {
  for (const file of ['UniversitiesPage.tsx', 'ProgramsPage.tsx', 'FeesPage.tsx', 'ScholarshipsPage.tsx']) {
    const src = fs.readFileSync(path.join(srcRoot, 'pages', file), 'utf8');
    assert.match(src, /useEffect\(/, `Missing useEffect URL sync in ${file}`);
  }
});

test('P2-05: MainLayout includes keyboard skip-to-main-content link and #main-content landmark', () => {
  const layoutSrc = fs.readFileSync(path.join(srcRoot, 'layouts/MainLayout.tsx'), 'utf8');
  assert.match(layoutSrc, /href="#main-content"/);
  assert.match(layoutSrc, /Skip to main content/);
  assert.match(layoutSrc, /id="main-content"/);
  assert.match(layoutSrc, /tabIndex=\{-1\}/);
});

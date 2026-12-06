import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';

const frontendRoot = path.resolve(import.meta.dirname, '..');

function readFrontend(relPath) {
  return fs.readFileSync(path.join(frontendRoot, relPath), 'utf8');
}

test('Stage 15.3: resolveEnv defaults ENABLE_PREVIEW_MODE to false and rejects it in production', async () => {
  const { resolveEnv } = await import('../src/constants/env.ts');
  const devDefault = resolveEnv({ VITE_APP_ENV: 'development' });
  assert.equal(devDefault.ENABLE_PREVIEW_MODE, false);

  const devPreview = resolveEnv({ VITE_APP_ENV: 'development', VITE_ENABLE_PREVIEW_MODE: 'true' });
  assert.equal(devPreview.ENABLE_PREVIEW_MODE, true);

  assert.throws(
    () =>
      resolveEnv({
        VITE_APP_ENV: 'production',
        VITE_API_BASE_URL: 'https://api.uniguide.pk/api/v1',
        VITE_ENABLE_PREVIEW_MODE: 'true',
      }),
    /VITE_ENABLE_PREVIEW_MODE cannot be enabled in production/,
  );
});

test('Stage 15.3: publicApi routes through /preview when ENABLE_PREVIEW_MODE is enabled', () => {
  const src = readFrontend('src/services/publicApi.ts');
  assert.match(src, /ENV\.ENABLE_PREVIEW_MODE\s*\?\s*'\/preview'\s*:\s*'\/public'/);
  assert.doesNotMatch(src, /['"]\/public\//);
});

test('Stage 15.3: MainLayout renders persistent development preview banner when ENABLE_PREVIEW_MODE is true', () => {
  const src = readFrontend('src/layouts/MainLayout.tsx');
  assert.match(src, /ENV\.ENABLE_PREVIEW_MODE/);
  assert.match(
    src,
    /DEVELOPMENT PREVIEW — Data includes draft, unverified, historical and incomplete records\. This is not official published university information\./,
  );
});

import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { registerHooks } from 'node:module';
import { fileURLToPath, pathToFileURL } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const frontendRoot = path.resolve(__dirname, '..');
const srcRoot = path.join(frontendRoot, 'src');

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
    return nextResolve(specifier, context);
  },
});

const { admissionSearchSchema } = await import('../src/schemas/search.ts');

test('Stage 14.5: admissionSearchSchema accepts only scope, institution_id, page, and page_size', () => {
  const valid = admissionSearchSchema.safeParse({
    scope: 'all',
    institution_id: '11111111-1111-4111-8111-111111111101',
    page: 1,
    page_size: 12,
  });
  assert.equal(valid.success, true);

  const invalidScope = admissionSearchSchema.safeParse({ scope: 'open_only' });
  assert.equal(invalidScope.success, false);

  const invalidUuid = admissionSearchSchema.safeParse({ institution_id: 'bad-id' });
  assert.equal(invalidUuid.success, false);
});

test('Stage 14.5: AdmissionsPage preserves all 6 admission states and avoids unsupported backend filters', () => {
  const src = fs.readFileSync(path.join(srcRoot, 'pages/AdmissionsPage.tsx'), 'utf8');
  for (const state of [
    'currently_open',
    'upcoming',
    'closed',
    'stale_open_claim',
    'unknown_undated',
    'not_announced_or_stale',
  ]) {
    assert.ok(src.includes(state), `Missing admission state handling: ${state}`);
  }
  assert.match(src, /Not exposed by current API schema/);
  assert.doesNotMatch(src, /adminApi/);
});

test('Stage 14.5: ProgramDetailPage renders structured_criteria safely when provided', () => {
  const src = fs.readFileSync(path.join(srcRoot, 'pages/ProgramDetailPage.tsx'), 'utf8');
  assert.match(src, /rule\.structured_criteria/);
  assert.match(src, /Structured Criteria/);
});

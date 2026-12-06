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

const { feeSearchSchema, scholarshipSearchSchema } = await import('../src/schemas/search.ts');

test('Stage 14.6: feeSearchSchema accepts only supported filters and rejects invalid currency or UUIDs', () => {
  const valid = feeSearchSchema.safeParse({
    scope: 'all',
    institution_id: '11111111-1111-4111-8111-111111111101',
    offering_id: '99999999-9999-4999-8999-999999999901',
    currency: 'PKR',
    page: 2,
    page_size: 12,
  });
  assert.equal(valid.success, true);

  assert.equal(feeSearchSchema.safeParse({ currency: 'EUR' }).success, false);
  assert.equal(feeSearchSchema.safeParse({ offering_id: 'invalid-uuid' }).success, false);
});

test('Stage 14.6: scholarshipSearchSchema accepts only institution_id, scholarship_type, page, and page_size', () => {
  const valid = scholarshipSearchSchema.safeParse({
    institution_id: '11111111-1111-4111-8111-111111111101',
    scholarship_type: 'merit_and_need',
    page: 1,
    page_size: 12,
  });
  assert.equal(valid.success, true);
  assert.equal(scholarshipSearchSchema.safeParse({ institution_id: 'not-a-uuid' }).success, false);
});

test('Stage 14.6: FeesPage never computes totals and preserves current, historical, and undated_uncertain classifications', () => {
  const src = fs.readFileSync(path.join(srcRoot, 'pages/FeesPage.tsx'), 'utf8');
  assert.match(src, /undated_uncertain/);
  assert.match(src, /Total fee sums are not calculated/);
  assert.doesNotMatch(src, /\.reduce\(/);
  assert.doesNotMatch(src, /adminApi/);
});

test('Stage 14.6: ScholarshipsPage preserves unknown availability and avoids fabricated deadlines or amounts', () => {
  const src = fs.readFileSync(path.join(srcRoot, 'pages/ScholarshipsPage.tsx'), 'utf8');
  assert.match(src, /Availability Unknown/);
  assert.match(src, /Closed \/ One-Time/);
  assert.match(src, /Application deadlines, numeric award amounts/);
  assert.doesNotMatch(src, /adminApi/);
});

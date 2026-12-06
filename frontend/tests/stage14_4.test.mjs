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
});

const { programSearchSchema } = await import('../src/schemas/search.ts');

test('Stage 14.4: programSearchSchema accepts only backend-supported filters and rejects invalid UUIDs', () => {
  const valid = programSearchSchema.safeParse({
    q: 'Computer Science',
    institution_id: '11111111-1111-4111-8111-111111111101',
    level: 'bachelor',
    mode: 'on_campus',
    discipline_broad: 'Computing',
    page: 2,
    page_size: 12,
  });
  assert.equal(valid.success, true);

  const invalidUuid = programSearchSchema.safeParse({
    institution_id: 'not-a-uuid',
  });
  assert.equal(invalidUuid.success, false);
});

test('Stage 14.4: ProgramsPage uses only backend-supported filters and does not fabricate categories', () => {
  const src = fs.readFileSync(path.join(srcRoot, 'pages/ProgramsPage.tsx'), 'utf8');
  assert.doesNotMatch(src, /province_filter|city_filter/);
  assert.doesNotMatch(src, /adminApi/);
  assert.match(src, /useProgramsQuery/);
  assert.match(src, /useAllPublishedUniversitiesQuery/);
});

test('Stage 14.4: ProgramDetailPage separates campus resolution, eligibility minimums, and accreditation validity', () => {
  const src = fs.readFileSync(path.join(srcRoot, 'pages/ProgramDetailPage.tsx'), 'utf8');
  assert.match(src, /useProgramDetailQuery/);
  assert.match(src, /useProgramEligibilityQuery/);
  assert.match(src, /Campus Unresolved/);
  assert.match(src, /do not guarantee/);
  assert.match(src, /Undated records should not be assumed currently valid/);
  assert.doesNotMatch(src, /adminApi/);
});

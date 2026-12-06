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

const { compareSearchSchema, compareUuidSchema } = await import('../src/schemas/search.ts');
const { publicApi } = await import('../src/services/publicApi.ts');
const { apiClient } = await import('../src/api/client.ts');
const axiosModule = await import('axios');
const axios = axiosModule.default;

test('Stage 14.7: compareSearchSchema validates 0-3 UUIDs and rejects invalid UUIDs or >3 items', () => {
  const u1 = '11111111-1111-4111-8111-111111111101';
  const u2 = '11111111-1111-4111-8111-111111111102';
  const u3 = '11111111-1111-4111-8111-111111111103';
  const u4 = '11111111-1111-4111-8111-111111111104';

  assert.equal(compareSearchSchema.safeParse({ institutions: [u1, u2] }).success, true);
  assert.equal(compareSearchSchema.safeParse({ institutions: [u1, u2, u3] }).success, true);
  assert.equal(compareSearchSchema.safeParse({ institutions: [u1, u2, u3, u4] }).success, false);
  assert.equal(compareUuidSchema.safeParse('not-a-uuid').success, false);
});

test('Stage 14.7: CompareContext enforces duplicate prevention and max 4 cap', () => {
  const src = fs.readFileSync(path.join(srcRoot, 'features/compare/CompareContext.tsx'), 'utf8');
  assert.match(src, /already in your comparison list/);
  assert.match(src, /compare up to \$\{MAX_COMPARE_INSTITUTIONS\} universities/);
  assert.match(src, /\/compare\?institutions=/);
});

test('Stage 14.7: publicApi.compare sends POST /public/compare and normalizes 404 for unavailable universities', async () => {
  const origAdapter = apiClient.defaults.adapter;
  try {
    apiClient.defaults.adapter = async (config) => {
      assert.equal(config.url, '/public/compare');
      assert.equal(config.method, 'post');
      const body = JSON.parse(config.data);
      if (body.institution_ids.includes('00000000-0000-0000-0000-000000000000')) {
        throw new axios.AxiosError('Not Found', '404', config, null, {
          status: 404,
          statusText: 'Not Found',
          headers: {},
          config,
          data: { error: { code: 'NOT_FOUND', message: 'Published institution not found', request_id: 'r1', details: [] } },
        });
      }
      return {
        status: 200,
        statusText: 'OK',
        headers: {},
        config,
        data: { institutions: [], programs: [] },
      };
    };

    const ok = await publicApi.compare({
      institution_ids: ['11111111-1111-4111-8111-111111111101', '11111111-1111-4111-8111-111111111102'],
      program_ids: [],
    });
    assert.deepEqual(ok, { institutions: [], programs: [] });

    await assert.rejects(
      () =>
        publicApi.compare({
          institution_ids: ['11111111-1111-4111-8111-111111111101', '00000000-0000-0000-0000-000000000000'],
          program_ids: [],
        }),
      { status: 404, code: 'NOT_FOUND' },
    );
  } finally {
    apiClient.defaults.adapter = origAdapter;
  }
});

test('Stage 14.7: ComparePage enforces >=2 minimum, 404 recovery, caveats, and no rankings or fee totals', () => {
  const src = fs.readFileSync(path.join(srcRoot, 'pages/ComparePage.tsx'), 'utf8');
  assert.match(src, /Select at least 2 universities to compare/);
  assert.match(src, /One or more selected universities are unavailable for public comparison/);
  assert.match(src, /Total fees are not calculated/);
  assert.match(src, /does not compute rankings or scores/);
  assert.match(src, /CaveatList/);
  assert.match(src, /ProvenanceNote/);
  assert.doesNotMatch(src, /adminApi/);
});

import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';

const frontendRoot = path.resolve(import.meta.dirname, '..');

function readFrontend(relPath) {
  return fs.readFileSync(path.join(frontendRoot, relPath), 'utf8');
}

const EXPECTED_PROVINCE_VALUES = [
  { value: 'ICT', label: 'Islamabad Capital Territory' },
  { value: 'Punjab', label: 'Punjab' },
  { value: 'Sindh', label: 'Sindh' },
  { value: 'Khyber_Pakhtunkhwa', label: 'Khyber Pakhtunkhwa' },
  { value: 'Balochistan', label: 'Balochistan' },
  { value: 'Gilgit_Baltistan', label: 'Gilgit-Baltistan' },
  { value: 'AJK', label: 'Azad Jammu & Kashmir' },
];

test('Stage 15.2: PROVINCE_OPTIONS in UniversitiesPage.tsx uses exact backend province_territory values', () => {
  const src = readFrontend('src/pages/UniversitiesPage.tsx');
  const match = src.match(/const PROVINCE_OPTIONS = \[([\s\S]*?)\];/);
  assert.ok(match, 'PROVINCE_OPTIONS array must exist in UniversitiesPage.tsx');

  const block = match[1];
  for (const { value, label } of EXPECTED_PROVINCE_VALUES) {
    assert.match(
      block,
      new RegExp(`value:\\s*'${value}'\\s*,\\s*label:\\s*'${label.replace('&', '\\&')}'`),
      `Expected PROVINCE_OPTIONS to map value '${value}' to label '${label}'`,
    );
  }

  // Ensure none of the mismatched display-name values remain as option values
  for (const bad of ['Islamabad Capital Territory', 'Khyber Pakhtunkhwa', 'Gilgit-Baltistan', 'Azad Jammu & Kashmir']) {
    assert.doesNotMatch(
      block,
      new RegExp(`value:\\s*'${bad.replace('&', '\\&')}'`),
      `Mismatched value '${bad}' must not be used as query parameter value`,
    );
  }
});

test('Stage 15.2: universitySearchSchema accepts all 7 backend province_territory values', async () => {
  const { universitySearchSchema } = await import('../src/schemas/search.ts');
  for (const { value } of EXPECTED_PROVINCE_VALUES) {
    const parsed = universitySearchSchema.safeParse({ province: value });
    assert.equal(parsed.success, true, `Schema must accept province='${value}'`);
    assert.equal(parsed.data.province, value);
  }
});

import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';

const frontendRoot = path.resolve(import.meta.dirname, '..');

function readFrontend(relPath) {
  return fs.readFileSync(path.join(frontendRoot, relPath), 'utf8');
}

test('Stage 17: tokens.css uses white background and forest green (#14532D) primary accent', () => {
  const tokens = readFrontend('src/styles/tokens.css');
  assert.match(tokens, /--color-primary:\s*#14532D;/);
  assert.match(tokens, /--color-bg:\s*#FFFFFF;/);
});

test('Stage 17: formatProvinceTerritory formats raw DB enums into readable labels', async () => {
  const { formatProvinceTerritory } = await import('../src/utilities/format.ts');
  assert.equal(formatProvinceTerritory('ICT'), 'Islamabad (ICT)');
  assert.equal(formatProvinceTerritory('Khyber_Pakhtunkhwa'), 'Khyber Pakhtunkhwa');
  assert.equal(formatProvinceTerritory('Gilgit_Baltistan'), 'Gilgit-Baltistan');
  assert.equal(formatProvinceTerritory('AJK'), 'Azad Jammu & Kashmir');
  assert.equal(formatProvinceTerritory('Punjab'), 'Punjab');
});

test('Stage 17: MAX_COMPARE_INSTITUTIONS is strictly 3', () => {
  const def = readFrontend('src/features/compare/compareContextDef.ts');
  assert.match(def, /MAX_COMPARE_INSTITUTIONS\s*=\s*3/);
});

test('Stage 17: ComparePage implements 3-university horizontal matrix with 15 attributes and expandable groups', () => {
  const src = readFrontend('src/pages/ComparePage.tsx');
  assert.match(src, /data-testid="compare-matrix-table"/);
  assert.match(src, /Highlight differences only/);
  assert.match(src, /aria-expanded=\{isOpen\}/);
  for (const label of [
    'University Name',
    'Location',
    'Province',
    'Public / Private Sector',
    'Institution Type',
    'Recognition Information',
    'Available Campuses',
    'Available Degree Programs',
    'Degree Duration',
    'Eligibility Requirements',
    'Entry Test Requirements',
    'Admission Status',
    'Fee Information',
    'Scholarships',
    'Provenance and Caveats',
  ]) {
    assert.ok(src.includes(label), `Expected comparison row '${label}' in ComparePage.tsx`);
  }
});

test('Stage 17.1: UniversitiesPage uses search-first UX with quick sector chips and More Filters', () => {
  const src = readFrontend('src/pages/UniversitiesPage.tsx');
  assert.match(src, /Search universities, cities or institutions\.\.\./);
  assert.match(src, /All Universities/);
  assert.match(src, /More Filters/);
  assert.match(src, /Clear filters/);
  assert.match(src, /id="uni-sort"/);
});

test('Stage 17.1: ComparePage uses searchable university picker, Selected Universities (X/3), and Compare Universities CTA', () => {
  const src = readFrontend('src/pages/ComparePage.tsx');
  assert.match(src, /Search for a university by name\.\.\./);
  assert.match(src, /role="combobox"/);
  assert.match(src, /role="listbox"/);
  assert.match(src, /Selected Universities \(\{stagedIds\.length\}\/\{MAX_COMPARE_INSTITUTIONS\}\)/);
  assert.match(src, /Select 2 or 3 universities to start comparing\./);
  assert.match(src, /Compare Universities/);
});

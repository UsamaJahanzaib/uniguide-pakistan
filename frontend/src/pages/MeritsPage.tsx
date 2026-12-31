import karachi from '@/constants/karachi2027.json';
import { useSearchParams } from 'react-router-dom';
import { useState } from 'react';
import { Link } from 'react-router-dom';
import { ArrowUpRight } from 'lucide-react';

// University of the Punjab, Directorate of Students Affairs, pages 5–6.
// Null means no separate value in the selected row. Do not infer a zero.
const rows = [
  ['Computer Science', 'Lahore · New Campus', 87.18, 83.33],
  ['Computer Science', 'Lahore · Old Campus', 86.02, null],
  ['Computer Science', 'Gujranwala', 81.77, null],
  ['Computer Science', 'Jhelum', 71.88, null],
  ['Software Engineering', 'Lahore · New Campus', 85.6, 80.35],
  ['Software Engineering', 'Lahore · Old Campus', 83.55, null],
  ['Information Technology', 'Lahore · New Campus', 84.13, null],
  ['Information Technology', 'Lahore · Old Campus', null, 78.59],
  ['Information Technology', 'Gujranwala', 79.17, null],
  ['Data Sciences', 'Lahore · FCIT', 86.1, 80.43],
  ['Business Administration', 'Gujranwala', 55.64, 44.24],
  ['Business Administration', 'Jhelum', 36.89, 39.27],
  ['English', 'Gujranwala', 69.08, 44.24],
  ['English', 'Jhelum', 30.35, null],
  ['Commerce', 'Gujranwala', 44.29, 40.71],
  ['Commerce', 'Jhelum', 34.36, null],
] as const;
const format = (n: number | null) => n == null ? '—' : n.toFixed(2) + '%';

function KarachiMerits() {
  const [query, setQuery] = useState('');
  const filtered = karachi.filter(row => (row.title + ' ' + row.code).includes(query.trim().toUpperCase()));
  return <>
    <header className="rounded-3xl bg-emerald-950 p-6 text-white sm:p-10">
      <p className="text-xs font-bold uppercase tracking-widest text-emerald-200">University of Karachi · 2027 intake</p>
      <h1 className="mt-3 text-3xl font-bold text-white sm:text-4xl">Test-based closing percentages</h1>
      <p className="mt-3 max-w-2xl text-sm leading-6">Morning programs unless marked evening. The academic percentage and minimum entrance test score are separate requirements. The same program may have multiple published test thresholds.</p>
      <div className="mt-5 flex flex-wrap gap-5 text-sm font-semibold underline">
        <a target="_blank" rel="noreferrer" href="https://uokadmission.edu.pk/uploads/links/closing-percentages-test-based-and-pharm-d-admissions-2027-20261019144818.pdf">Morning &amp; Pharm-D sheet ↗</a>
        <a target="_blank" rel="noreferrer" href="https://uokadmission.edu.pk/uploads/links/ep-bs-1st-year-closing-2027-20261208161847.pdf">Evening BS sheet ↗</a>
      </div>
    </header>
    <input type="search" className="w-full rounded-xl border border-slate-300 p-3" aria-label="Search Karachi programs" placeholder="Search by program or code, e.g. BSCS" value={query} onChange={e => setQuery(e.target.value)} />
    <p aria-live="polite" className="text-sm text-slate-600">{filtered.length} entries · Use only the sheet for your intake and program.</p>
    <table className="w-full table-fixed text-left text-xs sm:text-sm">
      <thead className="bg-emerald-50 text-emerald-950"><tr><th className="w-[46%] p-3">Program</th><th className="text-center">Min. test score</th><th className="py-3 text-center">Academic closing %</th></tr></thead>
      <tbody className="divide-y divide-slate-100">{filtered.map(row =>
        <tr key={row.title + row.test}><th scope="row" className="break-words p-3 font-medium sm:p-4">{row.title}<span className="block text-slate-500">{row.code}</span></th>
          <td className="text-center">{row.test}</td><td className="text-center font-bold tabular-nums">{row.closing}%</td></tr>)}</tbody>
    </table>
    {!filtered.length && <button className="text-emerald-800 underline" onClick={() => setQuery('')}>No matches. Clear search</button>}
  </>;
}

export default function MeritsPage() {
  const [params, setParams] = useSearchParams();
  const ku = params.get('university') === 'karachi';
  return <div className="mx-auto max-w-5xl space-y-5">
    <div className="grid grid-cols-2 gap-2 rounded-2xl bg-slate-100 p-1.5 text-sm font-semibold">
      <button aria-pressed={!ku} className="rounded-xl p-3 aria-pressed:bg-emerald-800 aria-pressed:text-white" onClick={() => setParams({})}>Punjab University · 2025</button>
      <button aria-pressed={ku} className="rounded-xl p-3 aria-pressed:bg-emerald-800 aria-pressed:text-white" onClick={() => setParams({university:'karachi'})}>University of Karachi · 2027</button>
    </div>
    {ku ? <KarachiMerits /> : <PunjabMerits />}
  </div>;
}

function PunjabMerits() {
  const [degree, setDegree] = useState('');
  const [city, setCity] = useState('');
  const matches = rows.filter(([title, campus]) => (!degree || degree === title) && campus.startsWith(city));
  return <div className="mx-auto max-w-5xl space-y-6">
    <header className="rounded-3xl bg-emerald-950 p-6 text-emerald-50 sm:p-10">
      <p className="text-xs font-bold uppercase tracking-widest text-emerald-200">University of the Punjab · 2025</p>
      <h1 className="mt-3 text-3xl font-bold text-white sm:text-4xl">Past admission merits</h1>
      <p className="mt-3 max-w-2xl text-sm leading-6">Selected first-semester undergraduate programs. These historical percentages use Punjab University’s own merit rules. Your FSc percentage alone cannot be compared directly with them.</p>
      <a className="mt-5 inline-flex items-center gap-1 font-semibold underline" href="https://pu.edu.pk/downloads/Merit-of-Last-Year-2025.pdf" target="_blank" rel="noreferrer">Official merit sheet · pages 5–6 <ArrowUpRight size={17}/></a>
    </header>
    <div className="grid gap-3 sm:grid-cols-2">
      <label className="text-sm font-semibold">Program<select className="mt-2 block w-full rounded-xl border border-slate-300 bg-white p-3" value={degree} onChange={e => setDegree(e.target.value)}>
        <option value="">All programs</option>{[...new Set(rows.map(r => r[0]))].map(d => <option key={d}>{d}</option>)}</select></label>
      <label className="text-sm font-semibold">City<select className="mt-2 block w-full rounded-xl border border-slate-300 bg-white p-3" value={city} onChange={e => setCity(e.target.value)}>
        <option value="">All cities</option>{['Lahore','Gujranwala','Jhelum'].map(c => <option key={c}>{c}</option>)}</select></label>
    </div>
    <p className="text-sm text-slate-600" aria-live="polite">{matches.length} results · The second column of scores includes evening, replica or self-support seats as grouped by PU. A dash means no separate figure is shown.</p>
    <div className="overflow-hidden rounded-2xl border border-slate-200 bg-white">
      <table className="w-full table-fixed text-left text-xs sm:text-sm">
        <caption className="sr-only">Punjab University 2025 first semester merits</caption>
        <thead className="bg-emerald-50 text-emerald-950"><tr><th className="w-[46%] p-3">Program &amp; campus</th><th className="text-center">Morning</th><th className="py-3 text-center">Evening /<br/>self-support</th></tr></thead>
        <tbody className="divide-y divide-slate-100">{matches.map(([name,campus,am,pm]) =>
          <tr key={name+campus}><th scope="row" className="break-words p-3 sm:p-4">{name}<span className="mt-1 block font-normal text-slate-600">{campus}</span></th>
            <td className="text-center font-semibold tabular-nums">{format(am)}</td><td className="text-center tabular-nums">{format(pm)}</td></tr>)}</tbody>
      </table>
      {!matches.length && <button onClick={() => {setCity(''); setDegree('');}} className="w-full p-5 text-emerald-800 underline">No published figure here. Clear filters</button>}
    </div>
    <p className="text-sm text-slate-600">Merits change each year. Check <Link className="font-semibold text-emerald-800 underline" to="/admissions">admissions</Link> for the intake you plan to join.</p>
  </div>;
}

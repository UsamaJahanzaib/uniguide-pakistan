import { useState } from 'react';
import { Link } from 'react-router-dom';
import { ArrowUpRight, Search } from 'lucide-react';
import universities from '@/constants/the2026.json';

const scopes = ['world', 'asia'] as const;
const sources = {
  world: 'https://www.timeshighereducation.com/world-university-rankings/2026/world-ranking',
  asia: 'https://www.timeshighereducation.com/world-university-rankings/2026/regional-ranking',
};
const normalize = (text: string) => text.toLowerCase().replace(/[^a-z0-9]/g, '');
const start = (rank: string) => parseInt(rank.replace(/[=,]/g, ''), 10);

export default function RankingsPage() {
  const [sort, setSort] = useState<typeof scopes[number]>('world');
  const [query, setQuery] = useState('');
  const rows = universities.filter(({name}) => normalize(name).includes(normalize(query)))
    .sort((a, b) => start(a[sort]) - start(b[sort]) || a.name.localeCompare(b.name));

  return <div className="mx-auto max-w-5xl space-y-6 text-slate-900">
    <header className="rounded-2xl bg-gradient-to-br from-emerald-950 to-teal-800 p-6 text-white sm:p-10">
      <p className="text-xs font-semibold uppercase tracking-widest text-emerald-200">Times Higher Education · 2026</p>
      <h1 className="mt-3 text-3xl font-bold tracking-tight text-white sm:text-4xl">University rankings in Pakistan</h1>
      <p className="mt-3 max-w-xl text-sm leading-6 text-emerald-50">Compare {universities.length} Pakistani universities across the World and Asia tables. For a shortlist based on your marks and preferences, use the <Link className="font-semibold underline" to="/career-guide">Career Guide</Link>.</p>
      <div className="mt-5 flex flex-wrap gap-5">{scopes.map(scope =>
        <a key={scope} href={sources[scope]} className="inline-flex items-center gap-1 text-sm font-semibold hover:underline">
          {scope === 'world' ? 'World' : 'Asia'} source <ArrowUpRight size={16} />
        </a>)}</div>
    </header>
    <div className="flex flex-wrap items-center justify-between gap-3">
      <label className="flex w-full items-center gap-2 rounded-xl border border-slate-300 bg-white px-4 py-3 focus-within:ring-2 focus-within:ring-emerald-700 sm:w-80">
        <Search size={18}/><input type="search" aria-label="Search university names" placeholder="Search university names" className="min-w-0 flex-1 text-sm outline-none" value={query} onChange={e => setQuery(e.target.value)} />
      </label>
      <div className="flex items-center gap-1 rounded-xl bg-slate-100 p-1 text-sm">
        <span className="px-2 text-slate-600">Sort by</span>
        {scopes.map(scope => <button key={scope} aria-pressed={sort === scope} onClick={() => setSort(scope)}
          className="rounded-lg px-4 py-2 font-semibold capitalize aria-pressed:bg-emerald-800 aria-pressed:text-white">{scope}</button>)}
      </div>
    </div>
    <p className="text-sm text-slate-600" aria-live="polite">{rows.length} results · = means tied. Universities in the same rank band appear alphabetically. Reporter-only entries are excluded.</p>
    <div className="overflow-hidden rounded-xl border border-slate-200 bg-white">
      <table className="w-full table-fixed text-left text-xs sm:text-sm">
        <caption className="sr-only">Times Higher Education 2026 rankings for Pakistan</caption>
        <thead className="bg-slate-100 text-slate-600"><tr>
          <th scope="col" className="p-3 sm:px-6">University</th>
          {scopes.map(s => <th key={s} scope="col" aria-sort={s === sort ? 'ascending' : 'none'} className="w-[25%] text-center capitalize sm:w-40">{s} {s === sort && '↑'}</th>)}
        </tr></thead>
        <tbody className="divide-y divide-slate-100">{rows.map(row => <tr key={row.id} className="hover:bg-slate-50">
          <th scope="row" className="break-words p-3 font-medium sm:px-6 sm:py-4">{row.name}</th>
          {scopes.map(s => <td key={s} className={`text-center tabular-nums ${sort === s ? 'bg-emerald-50 font-bold text-emerald-900' : ''}`}>{row[s]}</td>)}
        </tr>)}</tbody>
      </table>
      {!rows.length && <button className="w-full p-6 text-emerald-800 underline" onClick={() => setQuery('')}>No matches. Clear search</button>}
    </div>
  </div>;
}

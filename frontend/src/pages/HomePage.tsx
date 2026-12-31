import { useState, type FormEvent } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { ArrowRight, Award, Banknote, Building2, CalendarClock, ChartNoAxesColumn, GitCompare, GraduationCap, History } from 'lucide-react';
import hero from '@/assets/faisal-mosque-hero.jpg';
import { SearchField } from '@/components/ui/SearchField';

const tools = [
  [Building2, 'Universities', 'Find campuses by city and sector.', '/universities'],
  [GraduationCap, 'Degree programs', 'See where your subject is offered.', '/programs'],
  [CalendarClock, 'Admissions', 'Check dates and application windows.', '/admissions'],
  [History, 'Past merits', 'View Punjab and Karachi merit sheets.', '/merits'],
  [ChartNoAxesColumn, 'Rankings', 'Compare THE World and Asia tables.', '/rankings'],
  [GitCompare, 'Compare', 'Review three universities side by side.', '/compare'],
  [Banknote, 'Tuition & Fees', 'Check tuition and billing periods.', '/fees'],
  [Award, 'Scholarships', 'Explore financial aid options.', '/scholarships'],
] as const;

export function HomePage() {
  const [query, setQuery] = useState('');
  const navigate = useNavigate();
  function search(event: FormEvent) {
    event.preventDefault();
    navigate(query.trim() ? '/universities?q=' + encodeURIComponent(query.trim()) : '/universities');
  }
  return <div className="space-y-10">
    <section className="relative isolate overflow-hidden rounded-3xl bg-[#053c35] text-white">
      <img src={hero} alt="" className="absolute inset-y-0 right-0 -z-20 h-full w-full object-cover object-center md:w-2/3" />
      <div className="absolute inset-0 -z-10 bg-gradient-to-r from-[#033931] via-[#033931]/95 to-[#033931]/55 md:via-[#033931]/75 md:to-transparent" />
      <div className="max-w-xl px-6 py-10 sm:p-12 lg:py-16">
        <p className="mb-5 text-xs font-bold uppercase tracking-[.18em] text-emerald-200">Pakistan · University guide</p>
        <h1 className="text-4xl font-bold leading-[1.08] tracking-tight text-white sm:text-5xl lg:text-6xl">Find your next <span className="block text-[#c7f79d]">campus.</span></h1>
        <p className="mt-5 max-w-md leading-relaxed text-emerald-50">Explore degrees across Pakistan or use your marks, city and budget to build a shortlist.</p>
        <form onSubmit={search} className="mt-7 flex items-center gap-1 rounded-xl bg-white p-1.5 shadow-lg">
          <SearchField value={query} className="min-w-0 flex-1 [&_input]:border-0" onClear={() => setQuery('')} placeholder="Name or city" aria-label="University or city" />
          <button className="rounded-lg bg-emerald-800 px-4 py-2.5 text-sm font-semibold hover:bg-emerald-900">Search</button>
        </form>
        <Link to="/career-guide" className="mt-6 inline-flex items-center gap-2 font-semibold text-white hover:underline">Find my university matches <ArrowRight size={18}/></Link>
      </div>
    </section>
    <section aria-label="Explore UniGuide">
      <h2 className="mb-5 text-2xl font-bold tracking-tight text-emerald-950">Plan your application</h2>
      <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">{tools.map(([Icon,title,copy,url]) =>
        <Link key={url} to={url} className="group rounded-2xl border border-slate-200 bg-white p-5 transition hover:border-emerald-500 hover:shadow-md">
          <div className="flex items-center justify-between"><Icon className="rounded-xl bg-emerald-50 p-2 text-emerald-800" size={40}/><ArrowRight className="text-slate-400 group-hover:text-emerald-800" size={18}/></div>
          <h3 className="mt-4 font-bold">{title}</h3><p className="mt-1 text-sm text-slate-600">{copy}</p>
        </Link>)}</div>
    </section>
    <div className="flex flex-wrap items-center justify-between gap-4 rounded-2xl bg-emerald-50 p-6">
      <div><h2 className="font-bold text-emerald-950">Applying for BS Computer Science?</h2><p className="mt-1 text-sm text-slate-700">Check published formulas for FAST, NUST, CUST and GIKI.</p></div>
      <Link className="rounded-xl bg-emerald-900 px-5 py-3 text-sm font-semibold text-white" to="/career-guide">Start Career Guide</Link>
    </div>
    <Link to="/methodology" className="block text-sm font-semibold text-emerald-800 underline">How we check university information</Link>
  </div>;
}

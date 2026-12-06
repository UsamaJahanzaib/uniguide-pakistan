import { useState, type FormEvent } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import {
  ArrowRight,
  Award,
  Banknote,
  Building2,
  CalendarClock,
  Compass,
  GitCompare,
  GraduationCap,
} from 'lucide-react';
import heroMosqueUrl from '@/assets/faisal-mosque-hero.jpg';
import { Button } from '@/components/ui/Button';
import { Card } from '@/components/ui/Card';
import { SearchField } from '@/components/ui/SearchField';

const PORTAL_PILLARS = [
  {
    id: 'explore-universities',
    title: 'Explore Universities',
    description:
      'Discover chartered public and private Pakistani universities by province, city, sector, and verified campus status.',
    to: '/universities',
    cta: 'Browse Universities Directory',
    icon: Building2,
    highlights: ['Provincial & city filtering', 'Main & sub-campus HEC recognition', 'Charter & provenance details'],
  },
  {
    id: 'explore-programs',
    title: 'Explore Degree Programs',
    description:
      'Inspect undergraduate, postgraduate, and professional degree programs with campus-level offerings and regulator status.',
    to: '/programs',
    cta: 'Browse Degree Programs',
    icon: GraduationCap,
    highlights: ['Degree level & study mode', 'PEC, NCEAC, PMDC & council checks', 'Campus resolution transparency'],
  },
  {
    id: 'compare-universities',
    title: 'Compare Universities',
    description:
      'Evaluate up to three universities side by side in a structured horizontal matrix without artificial rankings or scores.',
    to: '/compare',
    cta: 'Open 3-University Comparison',
    icon: GitCompare,
    highlights: ['Up to 3 parallel columns', 'Highlight differences only', 'Expandable comparison sections'],
  },
  {
    id: 'admissions-eligibility',
    title: 'Admissions and Eligibility',
    description:
      'Distinguish currently open admission intakes from upcoming, closed, or stale cycles alongside published minimum eligibility.',
    to: '/admissions',
    cta: 'Check Admissions & Deadlines',
    icon: CalendarClock,
    highlights: ['Current vs. historical separation', 'Minimum marks & entry test rules', 'Merit vs. eligibility clarity'],
  },
  {
    id: 'fees-scholarships',
    title: 'Tuition & Fees and Scholarships',
    description:
      'Review itemized PKR and USD fee schedules by academic session and explore institutional financial aid opportunities.',
    to: '/fees',
    cta: 'Explore Fee Schedules',
    secondaryTo: '/scholarships',
    secondaryCta: 'View Scholarships',
    icon: Banknote,
    highlights: ['Itemized fee components', 'Current vs. historical/undated', 'Need-based & merit aid'],
  },
] as const;

export function HomePage() {
  const [query, setQuery] = useState('');
  const navigate = useNavigate();

  function handleSearchSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const trimmed = query.trim();
    navigate(trimmed ? `/universities?q=${encodeURIComponent(trimmed)}` : '/universities');
  }

  return (
    <div className="space-y-14">
      {/* 1. Hero Section — Faisal Mosque & Margalla Hills */}
      <section aria-label="Introduction" className="space-y-5">
        <div className="relative overflow-hidden rounded-xl border border-[#E5E7EB] bg-white sm:bg-[#F8FAF9]">
          <img
            src={heroMosqueUrl}
            alt="Faisal Mosque in Islamabad with the Margalla Hills in the background"
            className="h-[220px] w-full object-cover object-center sm:h-[420px] lg:h-[460px]"
          />
          <div
            aria-hidden="true"
            className="hidden sm:block sm:absolute sm:inset-0 sm:bg-gradient-to-r sm:from-white/95 sm:via-white/78 sm:to-transparent"
          />

          <div className="sm:absolute sm:inset-0 sm:flex sm:items-center">
            <div className="max-w-2xl space-y-4 px-5 py-6 sm:space-y-5 sm:px-10 sm:py-8 lg:px-12">
              <p className="text-xs font-semibold uppercase tracking-wider text-[#14532D]">
                Academic Discovery, Comparison &amp; Career Guidance
              </p>
              <h1 className="text-3xl font-bold tracking-tight text-[#111827] sm:text-4xl lg:text-[42px] lg:leading-[1.12]">
                Your Future Starts With the Right University.
              </h1>
              <p className="max-w-xl text-sm leading-relaxed text-[#374151] sm:text-base">
                Explore universities, compare degree programs, understand admission requirements, and discover the right academic path for your future.
              </p>
              <div className="flex flex-wrap items-center gap-3 pt-1">
                <Link
                  to="/career-guide"
                  className="inline-flex h-11 items-center justify-center gap-2 rounded-md bg-[#14532D] px-5 text-sm font-medium text-white transition-colors hover:bg-[#166534]"
                >
                  Find My Best-Fit Universities
                  <ArrowRight className="h-4 w-4" aria-hidden="true" />
                </Link>
                <Link
                  to="/universities"
                  className="inline-flex h-11 items-center justify-center gap-2 rounded-md border border-[#D1D5DB] bg-white px-5 text-sm font-medium text-[#111827] transition-colors hover:bg-[#F8FAF9]"
                >
                  Explore Universities
                </Link>
              </div>
            </div>
          </div>
        </div>

        {/* Quick Lookup Strip */}
        <form
          onSubmit={handleSearchSubmit}
          className="flex flex-col gap-3 rounded-lg border border-[#E5E7EB] bg-[#F8FAF9] p-4 sm:flex-row sm:items-center"
        >
          <SearchField
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            onClear={() => setQuery('')}
            placeholder="Quick lookup by university name or city (e.g., QAU, COMSATS, Lahore)..."
            aria-label="Quick university search"
            className="flex-1"
          />
          <Button type="submit" variant="primary" size="md" className="shrink-0">
            Search Directory
          </Button>
        </form>
      </section>

      {/* 2–6. Core Portal Sections */}
      <section aria-labelledby="portal-sections-heading" className="space-y-6">
        <div className="flex flex-col justify-between gap-2 sm:flex-row sm:items-end">
          <div>
            <h2 id="portal-sections-heading" className="text-2xl font-semibold text-[#111827]">
              Everything You Need to Research Higher Education in Pakistan
            </h2>
            <p className="mt-1 text-sm text-[#4B5563]">
              Built around verified institutional, campus, program, admission, fee, and scholarship records.
            </p>
          </div>
          <Link
            to="/methodology"
            className="inline-flex items-center gap-1 text-sm font-medium text-[#14532D] hover:underline"
          >
            Verification methodology
            <ArrowRight className="h-4 w-4" aria-hidden="true" />
          </Link>
        </div>

        <div className="grid gap-5 md:grid-cols-2 lg:grid-cols-3">
          {PORTAL_PILLARS.map((item) => {
            const Icon = item.icon;
            return (
              <Card key={item.id} className="flex flex-col justify-between gap-5 transition-colors hover:border-[#D1D5DB]">
                <div className="space-y-3">
                  <div className="inline-flex h-9 w-9 items-center justify-center rounded-md border border-[#E5E7EB] bg-[#F8FAF9] text-[#14532D]">
                    <Icon className="h-4 w-4" aria-hidden="true" />
                  </div>
                  <div>
                    <h3 className="text-base font-semibold text-[#111827]">{item.title}</h3>
                    <p className="mt-1.5 text-sm leading-relaxed text-[#4B5563]">{item.description}</p>
                  </div>
                  <ul className="space-y-1 border-t border-[#E5E7EB] pt-3 text-xs text-[#4B5563]">
                    {item.highlights.map((h) => (
                      <li key={h}>· {h}</li>
                    ))}
                  </ul>
                </div>

                <div className="flex flex-wrap items-center gap-4 pt-1">
                  <Link
                    to={item.to}
                    className="inline-flex items-center gap-1.5 text-sm font-medium text-[#14532D] hover:underline"
                  >
                    {item.cta}
                    <ArrowRight className="h-3.5 w-3.5" aria-hidden="true" />
                  </Link>
                  {'secondaryTo' in item && item.secondaryTo && (
                    <Link
                      to={item.secondaryTo}
                      className="inline-flex items-center gap-1 text-sm font-medium text-[#4B5563] hover:text-[#111827] hover:underline"
                    >
                      <Award className="h-3.5 w-3.5 text-[#14532D]" aria-hidden="true" />
                      {item.secondaryCta}
                    </Link>
                  )}
                </div>
              </Card>
            );
          })}

          {/* 7. Career Guidance / Find Your Best-Fit University */}
          <Card className="flex flex-col justify-between gap-5 border-[#E5E7EB] bg-[#F8FAF9]">
            <div className="space-y-3">
              <div className="inline-flex h-9 w-9 items-center justify-center rounded-md border border-[#E5E7EB] bg-white text-[#14532D]">
                <Compass className="h-4 w-4" aria-hidden="true" />
              </div>
              <div>
                <h3 className="text-base font-semibold text-[#111827]">
                  Career Guidance &amp; Best-Fit Discovery
                </h3>
                <p className="mt-1.5 text-sm leading-relaxed text-[#4B5563]">
                  Match your academic background (FSc, ICS, FA, ICom, A-Level), marks, and preferred degree with transparent eligibility guidance.
                </p>
              </div>
              <ul className="space-y-1 border-t border-[#E5E7EB] pt-3 text-xs text-[#4B5563]">
                <li>· Step-by-step qualification &amp; subject matching</li>
                <li>· Clear distinction between eligibility &amp; merit</li>
                <li>· Source-backed caveats on unverified criteria</li>
              </ul>
            </div>

            <Link
              to="/career-guide"
              className="inline-flex items-center gap-1.5 text-sm font-semibold text-[#14532D] hover:underline"
            >
              Find Your Best-Fit University
              <ArrowRight className="h-3.5 w-3.5" aria-hidden="true" />
            </Link>
          </Card>
        </div>
      </section>
    </div>
  );
}

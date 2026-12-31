import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  ArrowRight,
  Compass,
  GraduationCap,
  ShieldAlert,
  Sparkles,
} from 'lucide-react';
import { CareerGuidanceResults } from '@/components/career/CareerGuidanceResults';
import { CareerGuidanceWizard } from '@/components/career/CareerGuidanceWizard';
import { Breadcrumbs } from '@/components/ui/Breadcrumbs';
import { Button } from '@/components/ui/Button';
import { Card } from '@/components/ui/Card';
import { ENV } from '@/constants/env';
import { useCareerRecommendationsMutation } from '@/hooks/usePublicQueries';
import type { GuidanceRecommendationResponse, StudentGuidanceProfile } from '@/types/api';

const GUIDANCE_HIGHLIGHTS = [
  {title: '01 · Your academic record', body: 'Have your Matric and Intermediate marks ready. Select your subjects so we can check program requirements.'},
  {title: '02 · Where you want to study', body: 'Choose cities, campus type and a semester budget. You can include other cities if you are willing to move.'},
  {title: '03 · Entry tests and merit', body: 'For BS Computer Science, enter your NU Test, NET-Engineering, CUST or GIKI admission test percentage to check the matching formula.'},
  {title: '04 · Your shortlist', body: 'See which requirements you meet, what still needs confirmation and which campuses to compare.'},
] as const;

const SESSION_PROFILE_KEY = 'uniguide-career-guidance-profile';
const SESSION_RESULT_KEY = 'uniguide-career-guidance-result';

function readSession<T>(key: string): T | null {
  try {
    const raw = sessionStorage.getItem(key);
    if (!raw) return null;
    return JSON.parse(raw) as T;
  } catch {
    return null;
  }
}

export function CareerGuidePage() {
  const [mode, setMode] = useState<'landing' | 'wizard' | 'results'>('landing');
  const [savedProfile, setSavedProfile] = useState<StudentGuidanceProfile | null>(null);
  const [result, setResult] = useState<GuidanceRecommendationResponse | null>(null);
  const [startExplore, setStartExplore] = useState(false);
  const recMutation = useCareerRecommendationsMutation();

  // Restore a previous session so a refresh does not lose the profile or results.
  useEffect(() => {
    const profile = readSession<StudentGuidanceProfile>(SESSION_PROFILE_KEY);
    const storedResult = readSession<GuidanceRecommendationResponse>(SESSION_RESULT_KEY);
    if (profile && storedResult) {
      setSavedProfile(profile);
      setResult(storedResult);
      setMode('results');
    } else if (profile) {
      setSavedProfile(profile);
    }
  }, []);

  const handleSubmitProfile = async (profile: StudentGuidanceProfile): Promise<GuidanceRecommendationResponse> => {
    setSavedProfile(profile);
    try {
      sessionStorage.removeItem(SESSION_RESULT_KEY);
      sessionStorage.setItem(SESSION_PROFILE_KEY, JSON.stringify(profile));
    } catch {
      // Session storage unavailable — results still work for this page view.
    }
    const res = await recMutation.mutateAsync(profile);
    setResult(res);
    try {
      sessionStorage.setItem(SESSION_RESULT_KEY, JSON.stringify(res));
    } catch {
      // Session storage unavailable — results still work for this page view.
    }
    setMode('results');
    return res;
  };

  const handlePickSuggestedDegree = (degreeTitle: string) => {
    // Suggestions only appear after a profile was submitted, so savedProfile is
    // present in practice. Without one, open the wizard fresh instead of
    // fabricating a profile with empty marks.
    if (!savedProfile) {
      setStartExplore(false);
      setMode('wizard');
      return;
    }
    setSavedProfile({
      ...savedProfile,
      preferred_degree_query: degreeTitle,
    });
    setStartExplore(false);
    setMode('wizard');
  };

  const handleReset = () => {
    setSavedProfile(null);
    setResult(null);
    setStartExplore(false);
    recMutation.reset();
    try {
      sessionStorage.removeItem(SESSION_PROFILE_KEY);
      sessionStorage.removeItem(SESSION_RESULT_KEY);
    } catch {
      // Ignore storage errors on reset.
    }
    setMode('landing');
  };

  const openWizard = (explore: boolean) => {
    setStartExplore(explore);
    setMode('wizard');
  };

  return (
    <div className="space-y-6 pb-24">
      <Breadcrumbs items={[{ label: 'Home', to: '/' }, { label: 'Career Guidance' }]} />

      <header className="flex flex-wrap items-center justify-between gap-5 rounded-3xl bg-gradient-to-br from-emerald-950 to-teal-800 p-6 sm:p-9">
        <div className="max-w-xl">
          <p className="mb-3 text-xs font-bold uppercase tracking-widest text-emerald-200">Career Guide</p>
          <h1 className="text-3xl font-bold tracking-tight text-white sm:text-4xl">
            {mode === 'results' ? 'Your university options' : 'Which universities fit your plans?'}
          </h1>
          <p className="mt-3 text-sm leading-relaxed text-emerald-50">Check your marks against published requirements and narrow your options by degree, location and budget.</p>
        </div>
        {mode === 'landing' && (
          <button className="inline-flex items-center rounded-xl bg-[#c7f79d] px-5 py-3 font-bold text-emerald-950" type="button" onClick={() => openWizard(false)}>
            <Sparkles className="mr-2 h-4 w-4" aria-hidden="true" />Find My Universities
          </button>
        )}
      </header>

      {/* Preview Mode Notice */}
      {ENV.ENABLE_PREVIEW_MODE && (
        <div className="flex items-start gap-2 rounded-lg border border-[#F3DCAB] bg-[#FEF6E6] px-4 py-3 text-xs text-[#8A5A00]">
          <ShieldAlert className="mt-0.5 h-4 w-4 shrink-0" aria-hidden="true" />
          <span>
            <strong>Development Preview Mode Active:</strong> Career guidance queries evaluate isolated{' '}
            <code>preview_*</code> records. Unverified institutional criteria remain labelled{' '}
            <code>INSUFFICIENT_INFORMATION</code> and are not treated as published admissions guarantees.
          </span>
        </div>
      )}

      {/* Governance & Non-Guarantee Disclaimer */}
      <div className="flex items-start gap-2 rounded-lg border border-[#C5DEC9] bg-[#F7FBF8] px-4 py-3 text-xs text-[var(--color-primary)]">
        <ShieldAlert className="mt-0.5 h-4 w-4 shrink-0 text-[var(--color-accent-action)]" aria-hidden="true" />
        <span>
          <strong>Eligibility vs. Admission Guarantee:</strong> Recommendations reflect deterministic eligibility and
          preference matching only. Meeting baseline criteria does not guarantee admission; final merit cut-offs and
          official university prospectuses govern admission. Student inputs are not stored server-side.
        </span>
      </div>

      {mode === 'landing' && (
        <>
          <div className="grid gap-4 md:grid-cols-2">
            {GUIDANCE_HIGHLIGHTS.map((item) => (
              <Card key={item.title} className="space-y-2">
                <h2 className="inline-flex items-center gap-2 text-base font-semibold text-[var(--color-primary)]">
                  <Compass className="h-4 w-4 text-[var(--color-accent-action)]" aria-hidden="true" />
                  {item.title}
                </h2>
                <p className="text-sm leading-relaxed text-[var(--color-text-secondary)]">{item.body}</p>
              </Card>
            ))}
          </div>

          <Card className="flex flex-wrap items-center justify-between gap-4">
            <div className="space-y-1">
              <h2 className="inline-flex items-center gap-2 text-base font-semibold text-[var(--color-primary)]">
                <GraduationCap className="h-5 w-5 text-[var(--color-accent-action)]" aria-hidden="true" />
                Start your assessment
              </h2>
              <p className="text-sm text-[var(--color-text-secondary)]">
                No account needed. Your profile stays in this browser tab. Not sure what to study? Explore
                fields first — no degree choice needed to start.
              </p>
            </div>
            <div className="flex flex-wrap items-center gap-3">
              <Button type="button" variant="secondary" onClick={() => openWizard(true)}>
                <Compass className="mr-1.5 h-4 w-4" aria-hidden="true" />
                I&apos;m not sure — explore fields
              </Button>
              <Link
                to="/compare"
                className="inline-flex h-10 items-center gap-1.5 rounded-lg border border-[var(--color-border)] bg-white px-4 text-sm font-medium text-[var(--color-primary)] hover:bg-[#F7FAF8]"
              >
                Open Compare Tool
                <ArrowRight className="h-4 w-4" aria-hidden="true" />
              </Link>
              <Button type="button" onClick={() => openWizard(false)}>
                Find My Universities
                <ArrowRight className="ml-1.5 h-4 w-4" aria-hidden="true" />
              </Button>
            </div>
          </Card>
        </>
      )}

      {mode === 'wizard' && (
        <CareerGuidanceWizard
          initialProfile={savedProfile}
          initialExplore={startExplore}
          isSubmitting={recMutation.isPending}
          submitError={recMutation.error}
          onSubmitProfile={handleSubmitProfile}
          onCancel={() => setMode('landing')}
        />
      )}

      {mode === 'results' && result && (
        <CareerGuidanceResults
          result={result}
          submittedProfile={savedProfile}
          onEditProfile={() => setMode('wizard')}
          onReset={handleReset}
          onPickSuggestedDegree={handlePickSuggestedDegree}
        />
      )}
    </div>
  );
}

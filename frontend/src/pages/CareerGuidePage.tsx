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
  {
    title: '1. Qualification & Subject Alignment',
    body: 'Evaluates your FSc, ICS, FA, I.Com, A-Level, or DAE background, marks, and subjects against institutional eligibility rules.',
  },
  {
    title: '2. Transparent Preferences & Location',
    body: 'Groups recommendations into strong matches, other suitable options, needs-more-information, alternative pathways, and ineligible-with-reasons, based on your desired degree, public/private preference, province, cities, and relocation choice.',
  },
  {
    title: '3. Honest Unknown & Evidence Disclosure',
    body: 'Never guesses unverified eligibility rules. Missing or unstructured criteria remain visibly marked as UNKNOWN / INSUFFICIENT INFORMATION. Verified fees and scholarships are shown only where the data exists.',
  },
  {
    title: '4. Side-by-Side Comparison Ready',
    body: 'Shortlist recommended universities directly into the 3-university comparison matrix to review campuses, programs, and admissions, and save options to revisit later.',
  },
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

      {/* Header */}
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div className="space-y-2">
          <h1 className="text-3xl font-bold text-[var(--color-primary)]">
            Career Guidance &amp; University Recommendations
          </h1>
          <p className="max-w-3xl text-sm text-[var(--color-text-secondary)]">
            Discover suitable degree programs and university matches tailored to your academic qualifications,
            subjects, marks, and location preferences — grouped into strong matches, suitable options, options that
            need more information, alternative pathways, and ineligible options with reasons.
          </p>
        </div>
        {mode === 'landing' && (
          <Button type="button" onClick={() => openWizard(false)}>
            <Sparkles className="mr-2 h-4 w-4" aria-hidden="true" />
            Find My Universities
          </Button>
        )}
      </div>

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
                Start Your Personalized 5-Step Assessment
              </h2>
              <p className="text-sm text-[var(--color-text-secondary)]">
                Takes under 2 minutes. No account required and no personal data saved. Not sure what to study? Explore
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

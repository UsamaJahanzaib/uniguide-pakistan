import { useState } from 'react';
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
    body: 'Filters and ranks up to three distinct universities based on your desired degree, public/private preference, province, city, and relocation choice.',
  },
  {
    title: '3. Honest Unknown & Evidence Disclosure',
    body: 'Never guesses unverified eligibility rules. Missing or unstructured criteria remain visibly marked as UNKNOWN / INSUFFICIENT INFORMATION.',
  },
  {
    title: '4. Side-by-Side Comparison Ready',
    body: 'Shortlist recommended universities directly into the 3-university comparison matrix to review campuses, programs, and admissions.',
  },
] as const;

export function CareerGuidePage() {
  const [mode, setMode] = useState<'landing' | 'wizard' | 'results'>('landing');
  const [savedProfile, setSavedProfile] = useState<StudentGuidanceProfile | null>(null);
  const [result, setResult] = useState<GuidanceRecommendationResponse | null>(null);
  const recMutation = useCareerRecommendationsMutation();

  const handleSubmitProfile = async (profile: StudentGuidanceProfile): Promise<GuidanceRecommendationResponse> => {
    setSavedProfile(profile);
    const res = await recMutation.mutateAsync(profile);
    setResult(res);
    setMode('results');
    return res;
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
            Discover suitable undergraduate degree programs and up to three university matches tailored to your
            academic qualifications, subjects, marks, and location preferences.
          </p>
        </div>
        {mode === 'landing' && (
          <Button type="button" onClick={() => setMode('wizard')}>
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
                Start Your Personalized 6-Step Assessment
              </h2>
              <p className="text-sm text-[var(--color-text-secondary)]">
                Takes under 2 minutes. No account required and no personal data saved.
              </p>
            </div>
            <div className="flex flex-wrap items-center gap-3">
              <Link
                to="/compare"
                className="inline-flex h-10 items-center gap-1.5 rounded-lg border border-[var(--color-border)] bg-white px-4 text-sm font-medium text-[var(--color-primary)] hover:bg-[#F7FAF8]"
              >
                Open Compare Tool
                <ArrowRight className="h-4 w-4" aria-hidden="true" />
              </Link>
              <Button type="button" onClick={() => setMode('wizard')}>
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
          onReset={() => {
            setSavedProfile(null);
            setResult(null);
            recMutation.reset();
            setMode('landing');
          }}
        />
      )}
    </div>
  );
}

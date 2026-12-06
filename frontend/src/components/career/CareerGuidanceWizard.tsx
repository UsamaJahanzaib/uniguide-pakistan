import { useMemo, useState } from 'react';
import {
  AlertTriangle,
  ArrowLeft,
  ArrowRight,
  CheckCircle2,
  ClipboardCheck,
  Search,
  Sparkles,
} from 'lucide-react';
import { Button } from '@/components/ui/Button';
import { Card } from '@/components/ui/Card';
import { Input } from '@/components/ui/Input';
import { Select } from '@/components/ui/Select';
import { ErrorState, LoadingState } from '@/components/ui/States';
import { normalizeApiError } from '@/api/errors';
import {
  useCareerDegreesQuery,
  useCareerQualificationsQuery,
  useValidateCareerProfileMutation,
} from '@/hooks/usePublicQueries';
import type {
  GuidanceRecommendationResponse,
  StudentGuidanceProfile,
} from '@/types/api';

const COMMON_SUBJECTS = [
  'Mathematics',
  'Physics',
  'Chemistry',
  'Biology',
  'Computer Science',
  'Statistics',
  'Economics',
  'Accounting',
];

const WIZARD_STEPS = [
  { id: 1, title: 'Qualification' },
  { id: 2, title: 'Subjects & Marks' },
  { id: 3, title: 'Desired Degree' },
  { id: 4, title: 'Preferences' },
  { id: 5, title: 'Entry Test' },
  { id: 6, title: 'Review & Submit' },
] as const;

interface CareerGuidanceWizardProps {
  initialProfile?: StudentGuidanceProfile | null;
  isSubmitting: boolean;
  submitError: unknown;
  onSubmitProfile: (profile: StudentGuidanceProfile) => Promise<GuidanceRecommendationResponse>;
  onCancel: () => void;
}

function defaultSubjectGroupForQualification(qualCode: string): string {
  switch (qualCode) {
    case 'fsc_pre_eng':
      return 'pre_engineering';
    case 'fsc_pre_med':
      return 'pre_medical';
    case 'ics':
      return 'ics_math_physics';
    case 'icom':
      return 'commerce';
    case 'fa':
      return 'humanities';
    case 'a_level':
      return 'a_level_stem';
    case 'dae':
      return 'dae_tech';
    default:
      return 'other';
  }
}

export function CareerGuidanceWizard({
  initialProfile,
  isSubmitting,
  submitError,
  onSubmitProfile,
  onCancel,
}: CareerGuidanceWizardProps) {
  const getApiErrorMessage = (err: unknown) => normalizeApiError(err).message;
  const qualsQuery = useCareerQualificationsQuery();
  const validateMut = useValidateCareerProfileMutation();

  const [step, setStep] = useState<number>(1);
  const [stepError, setStepError] = useState<string | null>(null);
  const [serverWarnings, setServerWarnings] = useState<string[]>([]);

  // Form state (restored from initialProfile on Edit Profile)
  const [qualification, setQualification] = useState(initialProfile?.qualification ?? 'fsc_pre_eng');
  const [resultStatus, setResultStatus] = useState<'completed' | 'awaiting_results' | 'expected_marks'>(
    initialProfile?.result_status ?? 'completed',
  );
  const [subjectGroup, setSubjectGroup] = useState(initialProfile?.subject_group ?? 'pre_engineering');
  const [subjects, setSubjects] = useState<string[]>(
    initialProfile?.subjects ?? ['Mathematics', 'Physics', 'Chemistry'],
  );
  const [obtainedMarks, setObtainedMarks] = useState(
    initialProfile ? String(initialProfile.obtained_marks) : '850',
  );
  const [totalMarks, setTotalMarks] = useState(
    initialProfile ? String(initialProfile.total_marks) : '1100',
  );
  const [includeSsc, setIncludeSsc] = useState(
    initialProfile ? initialProfile.ssc_obtained_marks != null : true,
  );
  const [sscObtained, setSscObtained] = useState(
    initialProfile?.ssc_obtained_marks != null ? String(initialProfile.ssc_obtained_marks) : '900',
  );
  const [sscTotal, setSscTotal] = useState(
    initialProfile?.ssc_total_marks != null ? String(initialProfile.ssc_total_marks) : '1100',
  );
  const [ibccEquivalence, setIbccEquivalence] = useState<'yes' | 'no' | 'pending'>(
    initialProfile?.ibcc_equivalence_available === true
      ? 'yes'
      : initialProfile?.ibcc_equivalence_available === false
        ? 'no'
        : 'pending',
  );

  const [degreeSearch, setDegreeSearch] = useState(initialProfile?.preferred_degree_query ?? 'Computer Science');
  const [preferredDegree, setPreferredDegree] = useState(
    initialProfile?.preferred_degree_query ?? 'BS Computer Science',
  );

  const [preferredSector, setPreferredSector] = useState<'both' | 'public' | 'private'>(
    initialProfile?.preferred_sector ?? 'both',
  );
  const [preferredProvince, setPreferredProvince] = useState<string>(initialProfile?.preferred_province ?? '');
  const [preferredCity, setPreferredCity] = useState(initialProfile?.preferred_city ?? '');
  const [willingToRelocate, setWillingToRelocate] = useState(initialProfile?.willing_to_relocate ?? false);

  const [entryTestStatus, setEntryTestStatus] = useState<'taken' | 'not_taken_or_unknown'>(
    initialProfile?.entry_test_taken ? 'taken' : 'not_taken_or_unknown',
  );
  const [entryTestName, setEntryTestName] = useState(initialProfile?.entry_test_name ?? '');
  const [entryTestScore, setEntryTestScore] = useState(
    initialProfile?.entry_test_score_percent != null ? String(initialProfile.entry_test_score_percent) : '',
  );

  const degreesQuery = useCareerDegreesQuery(degreeSearch, 'undergraduate', 30);

  const hsscPct = useMemo(() => {
    const o = Number(obtainedMarks);
    const t = Number(totalMarks);
    if (!Number.isFinite(o) || !Number.isFinite(t) || t <= 0 || o < 0 || o > t) return null;
    return Math.round((o / t) * 10000) / 100;
  }, [obtainedMarks, totalMarks]);

  const sscPct = useMemo(() => {
    if (!includeSsc) return null;
    const o = Number(sscObtained);
    const t = Number(sscTotal);
    if (!Number.isFinite(o) || !Number.isFinite(t) || t <= 0 || o < 0 || o > t) return null;
    return Math.round((o / t) * 10000) / 100;
  }, [includeSsc, sscObtained, sscTotal]);

  const buildPayload = (): StudentGuidanceProfile => {
    const ob = Number(obtainedMarks);
    const tot = Number(totalMarks);
    const sscOb = includeSsc && sscObtained.trim() !== '' ? Number(sscObtained) : null;
    const sscTot = includeSsc && sscTotal.trim() !== '' ? Number(sscTotal) : null;
    const testTaken = entryTestStatus === 'taken';
    const testScoreNum = testTaken && entryTestScore.trim() !== '' ? Number(entryTestScore) : null;

    return {
      qualification,
      subject_group: subjectGroup,
      subjects,
      obtained_marks: ob,
      total_marks: tot,
      ssc_obtained_marks: sscOb,
      ssc_total_marks: sscTot,
      result_status: resultStatus,
      ibcc_equivalence_available:
        qualification === 'a_level'
          ? ibccEquivalence === 'yes'
            ? true
            : ibccEquivalence === 'no'
              ? false
              : null
          : null,
      preferred_degree_query: preferredDegree.trim(),
      preferred_sector: preferredSector,
      preferred_province: preferredProvince || null,
      preferred_city: preferredCity.trim() || null,
      willing_to_relocate: willingToRelocate,
      entry_test_taken: testTaken,
      entry_test_name: testTaken && entryTestName.trim() ? entryTestName.trim() : null,
      entry_test_score_percent: testScoreNum,
    };
  };

  const validateCurrentStep = async (): Promise<boolean> => {
    setStepError(null);
    if (step === 1) {
      if (!qualification) {
        setStepError('Please select your qualification.');
        return false;
      }
      return true;
    }

    if (step === 2) {
      const ob = Number(obtainedMarks);
      const tot = Number(totalMarks);
      if (obtainedMarks.trim() === '' || totalMarks.trim() === '' || !Number.isFinite(ob) || !Number.isFinite(tot)) {
        setStepError('Please enter valid numeric obtained and total marks.');
        return false;
      }
      if (tot <= 0 || ob < 0) {
        setStepError('Total marks must be greater than 0 and obtained marks cannot be negative.');
        return false;
      }
      if (ob > tot) {
        setStepError('Obtained marks cannot exceed total marks.');
        return false;
      }
      if (includeSsc) {
        const sOb = Number(sscObtained);
        const sTot = Number(sscTotal);
        if (sscObtained.trim() === '' || sscTotal.trim() === '' || !Number.isFinite(sOb) || !Number.isFinite(sTot)) {
          setStepError('Please enter both SSC obtained and total marks, or uncheck SSC marks.');
          return false;
        }
        if (sTot <= 0 || sOb < 0 || sOb > sTot) {
          setStepError('SSC marks must be valid (0 <= obtained <= total, total > 0).');
          return false;
        }
      }
      return true;
    }

    if (step === 3) {
      if (preferredDegree.trim().length < 2) {
        setStepError('Please select or enter an intended degree (at least 2 characters).');
        return false;
      }
      return true;
    }

    if (step === 5) {
      if (entryTestStatus === 'taken' && entryTestScore.trim() !== '') {
        const sc = Number(entryTestScore);
        if (!Number.isFinite(sc) || sc < 0 || sc > 100) {
          setStepError('Entry test percentage score must be between 0 and 100.');
          return false;
        }
      }
      // Run server-side profile validation before Step 6 Review
      try {
        const res = await validateMut.mutateAsync(buildPayload());
        setServerWarnings(res.warnings);
      } catch (err) {
        setStepError(getApiErrorMessage(err));
        return false;
      }
      return true;
    }

    return true;
  };

  const handleNext = async () => {
    const ok = await validateCurrentStep();
    if (!ok) return;
    setStep((s) => Math.min(6, s + 1));
  };

  const handleBack = () => {
    setStepError(null);
    setStep((s) => Math.max(1, s - 1));
  };

  const handleSubmit = async () => {
    if (isSubmitting) return;
    setStepError(null);
    try {
      await onSubmitProfile(buildPayload());
    } catch (err) {
      setStepError(getApiErrorMessage(err));
    }
  };

  const toggleSubject = (subj: string) => {
    setSubjects((prev) => (prev.includes(subj) ? prev.filter((s) => s !== subj) : [...prev, subj]));
  };

  if (qualsQuery.isLoading) {
    return <LoadingState message="Loading supported qualifications and subject groups..." />;
  }
  if (qualsQuery.isError || !qualsQuery.data) {
    return (
      <ErrorState
        message={`Unable to load career guidance metadata: ${getApiErrorMessage(qualsQuery.error)}`}
        onRetry={() => qualsQuery.refetch()}
      />
    );
  }

  const { qualifications, subject_groups: subjectGroups, provinces } = qualsQuery.data;

  return (
    <Card className="space-y-6">
      {/* Stepper Header */}
      <div className="space-y-3 border-b border-[var(--color-border)] pb-4">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h2 className="text-lg font-semibold text-[var(--color-primary)]">
            Career Guidance Profile Wizard
          </h2>
          <span className="text-xs font-medium text-[var(--color-text-secondary)]">
            Step {step} of {WIZARD_STEPS.length}: {WIZARD_STEPS[step - 1].title}
          </span>
        </div>

        <nav aria-label="Wizard progress" className="grid grid-cols-3 gap-2 sm:grid-cols-6">
          {WIZARD_STEPS.map((item) => {
            const active = item.id === step;
            const completed = item.id < step;
            return (
              <button
                key={item.id}
                type="button"
                onClick={() => item.id < step && setStep(item.id)}
                disabled={item.id > step}
                className={`rounded-lg border px-2.5 py-2 text-left text-xs transition ${
                  active
                    ? 'border-[var(--color-primary)] bg-[#EEF5F0] font-semibold text-[var(--color-primary)]'
                    : completed
                      ? 'border-[#C5DEC9] bg-white text-[var(--color-primary)] hover:bg-[#F7FAF8]'
                      : 'cursor-not-allowed border-[var(--color-border)] bg-[#F9FAFB] text-[var(--color-text-secondary)]'
                }`}
              >
                <div className="flex items-center gap-1.5">
                  {completed ? (
                    <CheckCircle2 className="h-3.5 w-3.5 shrink-0 text-[var(--color-accent-action)]" aria-hidden="true" />
                  ) : (
                    <span className="inline-flex h-4 w-4 shrink-0 items-center justify-center rounded-full border border-current text-[10px]">
                      {item.id}
                    </span>
                  )}
                  <span className="truncate">{item.title}</span>
                </div>
              </button>
            );
          })}
        </nav>
      </div>

      {/* Step 1: Qualification */}
      {step === 1 && (
        <div className="space-y-5">
          <div className="space-y-2">
            <label className="block text-sm font-semibold text-[var(--color-primary)]">
              1. Select Your Highest / Current Qualification
            </label>
            <div className="grid gap-2.5 sm:grid-cols-2">
              {qualifications.map((q) => {
                const selected = qualification === q.code;
                return (
                  <button
                    key={q.code}
                    type="button"
                    onClick={() => {
                      setQualification(q.code);
                      setSubjectGroup(defaultSubjectGroupForQualification(q.code));
                    }}
                    className={`rounded-lg border p-3 text-left transition ${
                      selected
                        ? 'border-[var(--color-primary)] bg-[#EEF5F0] ring-1 ring-[var(--color-primary)]'
                        : 'border-[var(--color-border)] bg-white hover:border-[#A8C6B3]'
                    }`}
                  >
                    <div className="text-sm font-semibold text-[var(--color-primary)]">{q.label}</div>
                    <div className="text-xs text-[var(--color-text-secondary)]">{q.education_level}</div>
                  </button>
                );
              })}
            </div>
          </div>

          <div className="max-w-sm space-y-1.5">
            <Select
              id="cg-result-status"
              label="Result Status"
              value={resultStatus}
              onChange={(e) => setResultStatus(e.target.value as 'completed' | 'awaiting_results' | 'expected_marks')}
              options={[
                { value: 'completed', label: 'Final Result Declared (Completed)' },
                { value: 'awaiting_results', label: 'Awaiting Final Part-II Results' },
                { value: 'expected_marks', label: 'Expected / Part-I Marks Only' },
              ]}
            />
          </div>
        </div>
      )}

      {/* Step 2: Subjects & Marks */}
      {step === 2 && (
        <div className="space-y-5">
          <div className="grid gap-4 sm:grid-cols-2">
            <Select
              id="cg-subject-group"
              label="Subject Group"
              value={subjectGroup}
              onChange={(e) => setSubjectGroup(e.target.value)}
              options={subjectGroups.map((sg) => ({ value: sg.code, label: sg.label }))}
            />

            {qualification === 'a_level' && (
              <Select
                id="cg-ibcc"
                label="IBCC Equivalence Certificate"
                value={ibccEquivalence}
                onChange={(e) => setIbccEquivalence(e.target.value as 'yes' | 'no' | 'pending')}
                options={[
                  { value: 'yes', label: 'Yes — IBCC Equivalence Available' },
                  { value: 'pending', label: 'Pending / Will Apply for IBCC Equivalence' },
                  { value: 'no', label: 'No IBCC Equivalence' },
                ]}
              />
            )}
          </div>

          <div className="space-y-2">
            <span className="block text-sm font-medium text-[var(--color-primary)]">
              Core Subjects Studied (Optional — improves subject-prerequisite precision)
            </span>
            <div className="flex flex-wrap gap-2">
              {COMMON_SUBJECTS.map((subj) => {
                const active = subjects.includes(subj);
                return (
                  <button
                    key={subj}
                    type="button"
                    onClick={() => toggleSubject(subj)}
                    className={`rounded-full border px-3 py-1 text-xs font-medium transition ${
                      active
                        ? 'border-[var(--color-primary)] bg-[var(--color-primary)] text-white'
                        : 'border-[var(--color-border)] bg-white text-[var(--color-text-secondary)] hover:border-[var(--color-primary)]'
                    }`}
                  >
                    {subj}
                  </button>
                );
              })}
            </div>
          </div>

          <div className="grid gap-4 rounded-lg border border-[var(--color-border)] bg-[#FAFAFA] p-4 sm:grid-cols-3">
            <div className="space-y-1">
              <label htmlFor="cg-obtained" className="block text-xs font-semibold text-[var(--color-primary)]">
                Obtained Marks (HSSC / Equiv.)
              </label>
              <Input
                id="cg-obtained"
                type="number"
                min={0}
                step="0.01"
                value={obtainedMarks}
                onChange={(e) => setObtainedMarks(e.target.value)}
              />
            </div>
            <div className="space-y-1">
              <label htmlFor="cg-total" className="block text-xs font-semibold text-[var(--color-primary)]">
                Total Marks
              </label>
              <Input
                id="cg-total"
                type="number"
                min={1}
                step="0.01"
                value={totalMarks}
                onChange={(e) => setTotalMarks(e.target.value)}
              />
            </div>
            <div className="flex flex-col justify-center rounded-md border border-[var(--color-border)] bg-white px-3 py-2">
              <span className="text-[11px] font-medium text-[var(--color-text-secondary)]">Calculated Percentage</span>
              <span className="text-lg font-bold text-[var(--color-primary)]">
                {hsscPct !== null ? `${hsscPct.toFixed(2)}%` : 'Invalid'}
              </span>
            </div>
          </div>

          <div className="space-y-3 rounded-lg border border-[var(--color-border)] p-4">
            <label className="inline-flex items-center gap-2 text-sm font-medium text-[var(--color-primary)]">
              <input
                type="checkbox"
                checked={includeSsc}
                onChange={(e) => setIncludeSsc(e.target.checked)}
                className="h-4 w-4 accent-[var(--color-primary)]"
              />
              Include Matric / SSC / O-Level Marks (recommended for universities with SSC floors)
            </label>
            {includeSsc && (
              <div className="grid gap-4 sm:grid-cols-3">
                <div className="space-y-1">
                  <label htmlFor="cg-ssc-ob" className="block text-xs font-medium text-[var(--color-text-secondary)]">
                    SSC Obtained Marks
                  </label>
                  <Input
                    id="cg-ssc-ob"
                    type="number"
                    min={0}
                    step="0.01"
                    value={sscObtained}
                    onChange={(e) => setSscObtained(e.target.value)}
                  />
                </div>
                <div className="space-y-1">
                  <label htmlFor="cg-ssc-tot" className="block text-xs font-medium text-[var(--color-text-secondary)]">
                    SSC Total Marks
                  </label>
                  <Input
                    id="cg-ssc-tot"
                    type="number"
                    min={1}
                    step="0.01"
                    value={sscTotal}
                    onChange={(e) => setSscTotal(e.target.value)}
                  />
                </div>
                <div className="flex flex-col justify-center rounded-md border border-[var(--color-border)] bg-[#FAFAFA] px-3 py-2">
                  <span className="text-[11px] font-medium text-[var(--color-text-secondary)]">SSC Percentage</span>
                  <span className="text-base font-semibold text-[var(--color-primary)]">
                    {sscPct !== null ? `${sscPct.toFixed(2)}%` : 'Invalid'}
                  </span>
                </div>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Step 3: Desired Degree */}
      {step === 3 && (
        <div className="space-y-4">
          <div className="grid gap-4 sm:grid-cols-2">
            <div className="space-y-1.5">
              <label htmlFor="cg-degree-search" className="block text-sm font-medium text-[var(--color-primary)]">
                Search Available Degrees in Catalog
              </label>
              <div className="relative">
                <Search className="pointer-events-none absolute left-3 top-2.5 h-4 w-4 text-[var(--color-text-secondary)]" />
                <Input
                  id="cg-degree-search"
                  value={degreeSearch}
                  onChange={(e) => setDegreeSearch(e.target.value)}
                  placeholder="e.g., Computer Science, Software Engineering, BBA"
                  className="pl-9"
                />
              </div>
            </div>
            <div className="space-y-1.5">
              <label htmlFor="cg-degree-selected" className="block text-sm font-medium text-[var(--color-primary)]">
                Selected Degree / Field Query
              </label>
              <Input
                id="cg-degree-selected"
                value={preferredDegree}
                onChange={(e) => setPreferredDegree(e.target.value)}
                placeholder="Enter intended degree title"
              />
            </div>
          </div>

          {degreesQuery.isLoading ? (
            <LoadingState message="Loading matching degree options from backend..." />
          ) : degreesQuery.isError ? (
            <ErrorState message={getApiErrorMessage(degreesQuery.error)} onRetry={() => degreesQuery.refetch()} />
          ) : degreesQuery.data && degreesQuery.data.items.length > 0 ? (
            <div className="space-y-2">
              <p className="text-xs text-[var(--color-text-secondary)]">
                Click a catalog degree below ({degreesQuery.data.total} matching titles in{' '}
                {degreesQuery.data.data_visibility_scope} scope):
              </p>
              <div className="grid max-h-64 gap-2 overflow-y-auto pr-1 sm:grid-cols-2">
                {degreesQuery.data.items.map((deg) => {
                  const selected = preferredDegree.toLowerCase() === deg.program_title.toLowerCase();
                  return (
                    <button
                      key={`${deg.normalized_title}-${deg.level}`}
                      type="button"
                      onClick={() => setPreferredDegree(deg.program_title)}
                      className={`flex items-center justify-between rounded-lg border px-3 py-2 text-left text-xs transition ${
                        selected
                          ? 'border-[var(--color-primary)] bg-[#EEF5F0] font-semibold text-[var(--color-primary)]'
                          : 'border-[var(--color-border)] bg-white hover:border-[#A8C6B3]'
                      }`}
                    >
                      <div>
                        <div className="font-medium text-[var(--color-primary)]">{deg.program_title}</div>
                        <div className="text-[11px] text-[var(--color-text-secondary)]">
                          {deg.discipline_broad ?? 'General'}
                        </div>
                      </div>
                      <span className="shrink-0 rounded bg-[#F3F4F6] px-2 py-0.5 text-[11px] text-[var(--color-text-secondary)]">
                        {deg.offering_count} offerings
                      </span>
                    </button>
                  );
                })}
              </div>
            </div>
          ) : (
            <div className="rounded-lg border border-[#F3DCAB] bg-[#FEF6E6] p-3 text-xs text-[#8A5A00]">
              No catalog degree titles matched &ldquo;{degreeSearch}&rdquo; in the current{' '}
              {degreesQuery.data?.data_visibility_scope ?? 'active'} dataset. You can still submit your query or adjust
              your search term.
            </div>
          )}
        </div>
      )}

      {/* Step 4: Preferences */}
      {step === 4 && (
        <div className="grid gap-4 sm:grid-cols-2">
          <Select
            id="cg-sector"
            label="Preferred University Sector"
            value={preferredSector}
            onChange={(e) => setPreferredSector(e.target.value as 'both' | 'public' | 'private')}
            options={[
              { value: 'both', label: 'Both Public & Private' },
              { value: 'public', label: 'Public Universities Only' },
              { value: 'private', label: 'Private Universities Only' },
            ]}
          />

          <Select
            id="cg-province"
            label="Preferred Province / Territory (Optional)"
            value={preferredProvince}
            onChange={(e) => setPreferredProvince(e.target.value)}
            options={[
              { value: '', label: 'Any Province / Territory' },
              ...provinces.map((prov) => ({ value: prov, label: prov.replace(/_/g, ' ') })),
            ]}
          />

          <div className="space-y-1.5">
            <label htmlFor="cg-city" className="block text-sm font-medium text-[var(--color-primary)]">
              Preferred City (Optional)
            </label>
            <Input
              id="cg-city"
              value={preferredCity}
              onChange={(e) => setPreferredCity(e.target.value)}
              placeholder="e.g., Islamabad, Lahore, Faisalabad"
            />
          </div>

          <div className="flex items-center pt-5">
            <label className="inline-flex items-center gap-2 text-sm font-medium text-[var(--color-primary)]">
              <input
                type="checkbox"
                checked={willingToRelocate}
                onChange={(e) => setWillingToRelocate(e.target.checked)}
                className="h-4 w-4 accent-[var(--color-primary)]"
              />
              Willing to relocate to another province if needed
            </label>
          </div>
        </div>
      )}

      {/* Step 5: Entry Test */}
      {step === 5 && (
        <div className="space-y-4">
          <div className="space-y-2">
            <label className="block text-sm font-semibold text-[var(--color-primary)]">
              Have you taken an entry test (NTS NAT, NU Test, ECAT, USAT, etc.)?
            </label>
            <div className="grid gap-3 sm:grid-cols-2">
              <button
                type="button"
                onClick={() => setEntryTestStatus('not_taken_or_unknown')}
                className={`rounded-lg border p-3 text-left text-sm transition ${
                  entryTestStatus === 'not_taken_or_unknown'
                    ? 'border-[var(--color-primary)] bg-[#EEF5F0] font-semibold text-[var(--color-primary)]'
                    : 'border-[var(--color-border)] bg-white'
                }`}
              >
                Not Taken Yet / Score Unknown
                <p className="mt-1 text-xs font-normal text-[var(--color-text-secondary)]">
                  Treated as pending/conditional where an entry test is required — never treated as a pass.
                </p>
              </button>
              <button
                type="button"
                onClick={() => setEntryTestStatus('taken')}
                className={`rounded-lg border p-3 text-left text-sm transition ${
                  entryTestStatus === 'taken'
                    ? 'border-[var(--color-primary)] bg-[#EEF5F0] font-semibold text-[var(--color-primary)]'
                    : 'border-[var(--color-border)] bg-white'
                }`}
              >
                Yes — I Have an Entry Test Score
                <p className="mt-1 text-xs font-normal text-[var(--color-text-secondary)]">
                  Provide test name and percentage score (0–100%).
                </p>
              </button>
            </div>
          </div>

          {entryTestStatus === 'taken' && (
            <div className="grid gap-4 sm:grid-cols-2">
              <div className="space-y-1.5">
                <label htmlFor="cg-test-name" className="block text-sm font-medium text-[var(--color-primary)]">
                  Entry Test Name
                </label>
                <Input
                  id="cg-test-name"
                  value={entryTestName}
                  onChange={(e) => setEntryTestName(e.target.value)}
                  placeholder="e.g., NTS NAT-IE, NU Test, UAF Entry Test"
                />
              </div>
              <div className="space-y-1.5">
                <label htmlFor="cg-test-score" className="block text-sm font-medium text-[var(--color-primary)]">
                  Score Percentage (0–100)
                </label>
                <Input
                  id="cg-test-score"
                  type="number"
                  min={0}
                  max={100}
                  step="0.1"
                  value={entryTestScore}
                  onChange={(e) => setEntryTestScore(e.target.value)}
                  placeholder="e.g., 72"
                />
              </div>
            </div>
          )}
        </div>
      )}

      {/* Step 6: Review & Submit */}
      {step === 6 && (
        <div className="space-y-4">
          <div className="flex items-center gap-2 text-sm font-semibold text-[var(--color-primary)]">
            <ClipboardCheck className="h-4 w-4 text-[var(--color-accent-action)]" aria-hidden="true" />
            Review Your Profile Before Evaluation
          </div>

          <div className="grid gap-3 sm:grid-cols-2">
            <div className="rounded-lg border border-[var(--color-border)] p-3 text-xs">
              <div className="flex items-center justify-between font-semibold text-[var(--color-primary)]">
                <span>Qualification & Result</span>
                <button type="button" onClick={() => setStep(1)} className="text-[var(--color-accent-action)] hover:underline">
                  Edit
                </button>
              </div>
              <p className="mt-1 text-[var(--color-text-secondary)]">
                {qualifications.find((q) => q.code === qualification)?.label ?? qualification} ({resultStatus.replace(/_/g, ' ')})
              </p>
            </div>

            <div className="rounded-lg border border-[var(--color-border)] p-3 text-xs">
              <div className="flex items-center justify-between font-semibold text-[var(--color-primary)]">
                <span>Marks & Subjects</span>
                <button type="button" onClick={() => setStep(2)} className="text-[var(--color-accent-action)] hover:underline">
                  Edit
                </button>
              </div>
              <p className="mt-1 text-[var(--color-text-secondary)]">
                {obtainedMarks}/{totalMarks} ({hsscPct !== null ? `${hsscPct.toFixed(2)}%` : '—'})
                {includeSsc && sscPct !== null ? ` · SSC: ${sscPct.toFixed(2)}%` : ''}
              </p>
              <p className="text-[var(--color-text-secondary)]">
                Group: {subjectGroup.replace(/_/g, ' ')} {subjects.length > 0 ? `(${subjects.join(', ')})` : ''}
              </p>
            </div>

            <div className="rounded-lg border border-[var(--color-border)] p-3 text-xs">
              <div className="flex items-center justify-between font-semibold text-[var(--color-primary)]">
                <span>Intended Degree & Preferences</span>
                <button type="button" onClick={() => setStep(3)} className="text-[var(--color-accent-action)] hover:underline">
                  Edit
                </button>
              </div>
              <p className="mt-1 text-[var(--color-text-secondary)]">Degree: {preferredDegree}</p>
              <p className="text-[var(--color-text-secondary)]">
                Sector: {preferredSector} · Province: {preferredProvince ? preferredProvince.replace(/_/g, ' ') : 'Any'}
                {preferredCity ? ` · City: ${preferredCity}` : ''} · Relocate: {willingToRelocate ? 'Yes' : 'No'}
              </p>
            </div>

            <div className="rounded-lg border border-[var(--color-border)] p-3 text-xs">
              <div className="flex items-center justify-between font-semibold text-[var(--color-primary)]">
                <span>Entry Test</span>
                <button type="button" onClick={() => setStep(5)} className="text-[var(--color-accent-action)] hover:underline">
                  Edit
                </button>
              </div>
              <p className="mt-1 text-[var(--color-text-secondary)]">
                {entryTestStatus === 'taken'
                  ? `${entryTestName || 'Specified test'} — ${entryTestScore ? `${entryTestScore}%` : 'score not entered'}`
                  : 'Not taken yet / unknown'}
              </p>
            </div>
          </div>

          {serverWarnings.length > 0 && (
            <div className="space-y-1 rounded-lg border border-[#F3DCAB] bg-[#FEF6E6] p-3 text-xs text-[#8A5A00]">
              <div className="flex items-center gap-1.5 font-semibold">
                <AlertTriangle className="h-4 w-4 shrink-0" aria-hidden="true" />
                Profile Notes
              </div>
              <ul className="list-disc space-y-0.5 pl-5">
                {serverWarnings.map((w) => (
                  <li key={w}>{w}</li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}

      {(stepError || Boolean(submitError)) && (
        <div
          role="alert"
          className="rounded-lg border border-[#F1B5B5] bg-[#FEF2F2] px-4 py-3 text-xs text-[#991B1B]"
        >
          {stepError ?? getApiErrorMessage(submitError)}
        </div>
      )}

      {/* Navigation Footer */}
      <div className="flex flex-wrap items-center justify-between gap-3 border-t border-[var(--color-border)] pt-4">
        <div className="flex items-center gap-2">
          <Button type="button" variant="ghost" onClick={onCancel} disabled={isSubmitting}>
            Cancel
          </Button>
          {step > 1 && (
            <Button type="button" variant="secondary" onClick={handleBack} disabled={isSubmitting}>
              <ArrowLeft className="mr-1.5 h-4 w-4" aria-hidden="true" />
              Back
            </Button>
          )}
        </div>

        {step < 6 ? (
          <Button type="button" onClick={handleNext} disabled={validateMut.isPending}>
            {validateMut.isPending ? 'Validating...' : 'Next'}
            <ArrowRight className="ml-1.5 h-4 w-4" aria-hidden="true" />
          </Button>
        ) : (
          <Button type="button" onClick={handleSubmit} disabled={isSubmitting}>
            <Sparkles className="mr-1.5 h-4 w-4" aria-hidden="true" />
            {isSubmitting ? 'Evaluating Universities...' : 'Get My Recommendations'}
          </Button>
        )}
      </div>
    </Card>
  );
}

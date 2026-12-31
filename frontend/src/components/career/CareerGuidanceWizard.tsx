import { useEffect, useMemo, useRef, useState } from 'react';
import {
  AlertTriangle,
  ArrowLeft,
  ArrowRight,
  CheckCircle2,
  ClipboardCheck,
  Compass,
  Search,
  Sparkles,
  X,
} from 'lucide-react';
import { Button } from '@/components/ui/Button';
import { Card } from '@/components/ui/Card';
import { Input } from '@/components/ui/Input';
import { Select } from '@/components/ui/Select';
import { ErrorState, LoadingState } from '@/components/ui/States';
import { normalizeApiError } from '@/api/errors';
import {
  useCareerDegreeCategoriesQuery,
  useCareerDegreesQuery,
  useCareerQualificationsQuery,
  useExploreCareerFieldsQuery,
  useValidateCareerProfileMutation,
} from '@/hooks/usePublicQueries';
import type {
  EntryTestStatus,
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

const DEGREE_LEVELS = [
  { value: 'all', label: 'All levels' },
  { value: 'undergraduate', label: 'Undergraduate (BS / BSc / BA)' },
  { value: 'professional', label: 'Professional (MBBS / DVM / Pharm-D / DPT / LLB / B.Arch)' },
  { value: 'postgraduate', label: 'Postgraduate (MS / MPhil / MBA)' },
  { value: 'doctoral', label: 'Doctoral (PhD)' },
  { value: 'diploma', label: 'Diploma' },
  { value: 'certificate', label: 'Certificate' },
];

const STUDY_MODES = [
  { value: '', label: 'No preference' },
  { value: 'on_campus', label: 'On campus' },
  { value: 'online', label: 'Online / distance' },
  { value: 'hybrid', label: 'Hybrid' },
];

const WIZARD_STEPS = [
  { id: 1, title: 'Qualification' },
  { id: 2, title: 'Subjects & Marks' },
  { id: 3, title: 'Desired Degree' },
  { id: 4, title: 'Preferences' },
  { id: 5, title: 'Entry Test & Summary' },
] as const;

interface CareerGuidanceWizardProps {
  initialProfile?: StudentGuidanceProfile | null;
  initialExplore?: boolean;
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

/** Derive a short abbreviation from a degree title for display, e.g. "BS Computer Science" -> "BSCS". */
function deriveAbbreviation(title: string): string | null {
  const paren = title.match(/\(([A-Za-z]{2,6})\)/);
  if (paren) return paren[1].toUpperCase();
  const stop = new Set(['in', 'of', 'and', 'for', 'the', '&', '-', '–']);
  const words = title
    .replace(/[(),.]/g, ' ')
    .split(/\s+/)
    .filter((w) => w && !stop.has(w.toLowerCase()));
  if (words.length < 2) return null;
  const abbr = words
    .slice(0, 4)
    .map((w) => w[0])
    .join('')
    .toUpperCase();
  return abbr.length >= 2 ? abbr : null;
}

export function CareerGuidanceWizard({
  initialProfile,
  initialExplore = false,
  isSubmitting,
  submitError,
  onSubmitProfile,
  onCancel,
}: CareerGuidanceWizardProps) {
  const getApiErrorMessage = (err: unknown) => normalizeApiError(err).message;
  const qualsQuery = useCareerQualificationsQuery();
  const categoriesQuery = useCareerDegreeCategoriesQuery();
  const validateMut = useValidateCareerProfileMutation();

  const [step, setStep] = useState<number>(1);
  const [stepError, setStepError] = useState<string | null>(null);
  const [serverWarnings, setServerWarnings] = useState<string[]>([]);
  const [validatedSignature, setValidatedSignature] = useState<string | null>(null);

  // ---- Step 1: Qualification (empty initial state — nothing pre-filled) ----
  const [qualification, setQualification] = useState(initialProfile?.qualification ?? '');
  const [resultStatus, setResultStatus] = useState<'completed' | 'awaiting_results' | 'expected_marks' | ''>(
    initialProfile?.result_status ?? '',
  );
  const [completionYear, setCompletionYear] = useState(
    initialProfile?.completion_year != null ? String(initialProfile.completion_year) : '',
  );
  const [boardOrUniversity, setBoardOrUniversity] = useState(initialProfile?.board_or_university ?? '');
  const [ibccEquivalence, setIbccEquivalence] = useState<'yes' | 'no' | 'pending' | ''>(
    initialProfile?.ibcc_equivalence_available === true
      ? 'yes'
      : initialProfile?.ibcc_equivalence_available === false
        ? 'no'
        : initialProfile?.qualification === 'a_level'
          ? 'pending'
          : '',
  );

  // ---- Step 2: Subjects & Marks ----
  const [subjectGroup, setSubjectGroup] = useState(initialProfile?.subject_group ?? '');
  const [subjects, setSubjects] = useState<string[]>(initialProfile?.subjects ?? []);
  const [obtainedMarks, setObtainedMarks] = useState(
    initialProfile ? String(initialProfile.obtained_marks) : '',
  );
  const [totalMarks, setTotalMarks] = useState(initialProfile ? String(initialProfile.total_marks) : '');
  const [cgpa, setCgpa] = useState(
    initialProfile?.cgpa != null ? String(initialProfile.cgpa) : '',
  );
  const [mathPercent, setMathPercent] = useState(String(initialProfile?.math_percent ?? ''));
  const [physicsPercent, setPhysicsPercent] = useState(String(initialProfile?.physics_percent ?? ''));
  const [includeSsc, setIncludeSsc] = useState(initialProfile?.ssc_obtained_marks != null);
  const [sscObtained, setSscObtained] = useState(
    initialProfile?.ssc_obtained_marks != null ? String(initialProfile.ssc_obtained_marks) : '',
  );
  const [sscTotal, setSscTotal] = useState(
    initialProfile?.ssc_total_marks != null ? String(initialProfile.ssc_total_marks) : '',
  );

  // ---- Step 3: Desired Degree ----
  const [degreeSearch, setDegreeSearch] = useState(initialProfile?.preferred_degree_query ?? '');
  const [debouncedDegreeSearch, setDebouncedDegreeSearch] = useState(degreeSearch);
  const debounceRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const [degreeLevel, setDegreeLevel] = useState('all');
  const [selectedCategory, setSelectedCategory] = useState('');
  const [primaryDegree, setPrimaryDegree] = useState(initialProfile?.preferred_degree_query ?? '');
  const [alternativeDegrees, setAlternativeDegrees] = useState<string[]>(
    initialProfile?.alternative_degree_queries ?? [],
  );
  const [undecided, setUndecided] = useState(
    initialExplore || (initialProfile != null && (initialProfile.preferred_degree_query ?? null) === null),
  );
  const [exploreSubjects, setExploreSubjects] = useState<string[]>(initialProfile?.subjects ?? []);
  const [exploreInterests, setExploreInterests] = useState('');
  const [exploreRequested, setExploreRequested] = useState(false);

  // ---- Step 4: Preferences ----
  const [preferredSector, setPreferredSector] = useState<'both' | 'public' | 'private'>(
    initialProfile?.preferred_sector ?? 'both',
  );
  const [preferredProvince, setPreferredProvince] = useState<string>(initialProfile?.preferred_province ?? '');
  const [preferredCities, setPreferredCities] = useState<string[]>(
    initialProfile?.preferred_cities ?? (initialProfile?.preferred_city ? [initialProfile.preferred_city] : []),
  );
  const [cityDraft, setCityDraft] = useState('');
  const [willingToRelocate, setWillingToRelocate] = useState(initialProfile?.willing_to_relocate ?? false);
  const [preferredMode, setPreferredMode] = useState(initialProfile?.preferred_mode ?? '');
  const [budget, setBudget] = useState(
    initialProfile?.budget_pkr_per_semester != null ? String(initialProfile.budget_pkr_per_semester) : '',
  );
  const [hostelRequired, setHostelRequired] = useState(initialProfile?.hostel_required ?? false);
  const [scholarshipRequired, setScholarshipRequired] = useState(initialProfile?.scholarship_required ?? false);

  // ---- Step 5: Entry Test ----
  const [entryTestStatus, setEntryTestStatus] = useState<EntryTestStatus | ''>(
    initialProfile?.entry_test_status ??
      (initialProfile ? (initialProfile.entry_test_taken ? 'taken' : 'not_taken') : ''),
  );
  const [entryTestName, setEntryTestName] = useState(initialProfile?.entry_test_name ?? '');
  const [entryTestScore, setEntryTestScore] = useState(
    initialProfile?.entry_test_score_percent != null ? String(initialProfile.entry_test_score_percent) : '',
  );
  const [entryTestDate, setEntryTestDate] = useState(initialProfile?.entry_test_date ?? '');

  useEffect(() => {
    return () => {
      if (debounceRef.current) clearTimeout(debounceRef.current);
    };
  }, []);

  const handleDegreeSearchChange = (val: string) => {
    setDegreeSearch(val);
    if (debounceRef.current) clearTimeout(debounceRef.current);
    debounceRef.current = setTimeout(() => setDebouncedDegreeSearch(val), 300);
  };

  const degreesQuery = useCareerDegreesQuery(debouncedDegreeSearch, degreeLevel, 30, {
    category: selectedCategory,
  });
  const exploreQuery = useExploreCareerFieldsQuery(
    exploreSubjects.join(', '),
    exploreInterests,
    exploreRequested,
  );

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

  /** The degree query actually submitted: selected primary, else typed search, else null (undecided). */
  const effectiveDegreeQuery = (): string | null => {
    const typed = degreeSearch.trim();
    if (primaryDegree.trim()) return primaryDegree.trim();
    if (!undecided && typed.length >= 2) return typed;
    return null;
  };

  const buildPayload = (): StudentGuidanceProfile => {
    const ob = Number(obtainedMarks);
    const tot = Number(totalMarks);
    const sscOb = includeSsc && sscObtained.trim() !== '' ? Number(sscObtained) : null;
    const sscTot = includeSsc && sscTotal.trim() !== '' ? Number(sscTotal) : null;
    const status: EntryTestStatus = entryTestStatus === '' ? 'unknown' : entryTestStatus;
    const testTaken = status === 'taken';
    const testScoreNum = testTaken && entryTestScore.trim() !== '' ? Number(entryTestScore) : null;
    const yearNum = completionYear.trim() !== '' ? Number(completionYear) : null;
    const cgpaNum = cgpa.trim() !== '' ? Number(cgpa) : null;
    const budgetNum = budget.trim() !== '' ? Number(budget) : null;

    return {
      qualification,
      subject_group: subjectGroup,
      subjects,
      obtained_marks: ob,
      total_marks: tot,
      math_percent: subjects.includes('Mathematics') && mathPercent ? Number(mathPercent) : null,
      physics_percent: subjects.includes('Physics') && physicsPercent ? Number(physicsPercent) : null,
      ssc_obtained_marks: sscOb,
      ssc_total_marks: sscTot,
      result_status: resultStatus === '' ? 'completed' : resultStatus,
      ibcc_equivalence_available:
        qualification === 'a_level'
          ? ibccEquivalence === 'yes'
            ? true
            : ibccEquivalence === 'no'
              ? false
              : null
          : null,
      completion_year: yearNum,
      board_or_university: boardOrUniversity.trim() || null,
      cgpa: cgpaNum,
      preferred_degree_query: effectiveDegreeQuery(),
      alternative_degree_queries: alternativeDegrees.slice(0, 3),
      level: degreeLevel,
      preferred_sector: preferredSector,
      preferred_province: preferredProvince || null,
      preferred_city: preferredCities[0] ?? null,
      preferred_cities: preferredCities,
      willing_to_relocate: willingToRelocate,
      preferred_mode: preferredMode || null,
      budget_pkr_per_semester: budgetNum,
      hostel_required: hostelRequired,
      scholarship_required: scholarshipRequired,
      entry_test_taken: testTaken,
      entry_test_status: status,
      entry_test_name:
        (status === 'taken' || status === 'planned') && entryTestName.trim() ? entryTestName.trim() : null,
      entry_test_score_percent: testScoreNum,
      entry_test_date:
        (status === 'taken' || status === 'planned') && entryTestDate.trim() ? entryTestDate.trim() : null,
    };
  };

  const payloadSignature = (p: StudentGuidanceProfile): string => JSON.stringify(p);

  /** Run server-side profile validation; returns true when the profile validates. */
  const runServerValidation = async (): Promise<boolean> => {
    try {
      const res = await validateMut.mutateAsync(buildPayload());
      setServerWarnings(res.warnings);
      setValidatedSignature(payloadSignature(buildPayload()));
      return true;
    } catch (err) {
      setStepError(getApiErrorMessage(err));
      return false;
    }
  };

  // Validate (and surface server warnings) when the student reaches the summary step.
  useEffect(() => {
    if (step !== 5) return;
    const sig = payloadSignature(buildPayload());
    if (validatedSignature === sig) return;
    void runServerValidation();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [step]);

  const validateCurrentStep = (): boolean => {
    setStepError(null);
    if (step === 1) {
      if (!qualification) {
        setStepError('Please select your qualification.');
        return false;
      }
      if (!resultStatus) {
        setStepError('Please select your result status.');
        return false;
      }
      if (completionYear.trim() !== '') {
        const y = Number(completionYear);
        if (!Number.isInteger(y) || y < 1990 || y > 2100) {
          setStepError('Completion year must be a valid year (1990–2100).');
          return false;
        }
      }
      if (qualification === 'a_level' && !ibccEquivalence) {
        setStepError('Please tell us about your IBCC equivalence certificate (A-Level students).');
        return false;
      }
      return true;
    }

    if (step === 2) {
      if ([mathPercent, physicsPercent].some(x => x && !(Number(x) >= 0 && Number(x) <= 100))) {
        setStepError('Subject percentages must be between 0 and 100.');
        return false;
      }
      if (!subjectGroup) {
        setStepError('Please select your subject group.');
        return false;
      }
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
      if (cgpa.trim() !== '') {
        const g = Number(cgpa);
        if (!Number.isFinite(g) || g < 0 || g > 4) {
          setStepError('CGPA must be between 0 and 4.00.');
          return false;
        }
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
      if (!undecided && effectiveDegreeQuery() === null) {
        setStepError(
          'Please search and select a degree, type your intended degree (at least 2 characters), or choose "I\'m not sure what to study".',
        );
        return false;
      }
      return true;
    }

    if (step === 4) {
      if (budget.trim() !== '') {
        const b = Number(budget);
        if (!Number.isFinite(b) || b <= 0) {
          setStepError('Budget per semester must be a positive amount in PKR.');
          return false;
        }
      }
      return true;
    }

    if (step === 5) {
      if (!entryTestStatus) {
        setStepError('Please select your entry test status.');
        return false;
      }
      if (entryTestStatus === 'taken' && entryTestScore.trim() !== '') {
        const sc = Number(entryTestScore);
        if (!Number.isFinite(sc) || sc < 0 || sc > 100) {
          setStepError('Entry test percentage score must be between 0 and 100.');
          return false;
        }
      }
      return true;
    }

    return true;
  };

  const handleNext = () => {
    if (!validateCurrentStep()) return;
    setStep((s) => Math.min(5, s + 1));
  };

  const handleBack = () => {
    setStepError(null);
    setStep((s) => Math.max(1, s - 1));
  };

  const handleSubmit = async () => {
    if (isSubmitting || validateMut.isPending) return;
    if (!validateCurrentStep()) return;
    setStepError(null);
    const ok = await runServerValidation();
    if (!ok) return;
    try {
      await onSubmitProfile(buildPayload());
    } catch (err) {
      setStepError(getApiErrorMessage(err));
    }
  };

  const toggleSubject = (subj: string) => {
    setSubjects((prev) => (prev.includes(subj) ? prev.filter((s) => s !== subj) : [...prev, subj]));
  };

  const toggleExploreSubject = (subj: string) => {
    setExploreSubjects((prev) => (prev.includes(subj) ? prev.filter((s) => s !== subj) : [...prev, subj]));
  };

  const toggleDegreeSelection = (title: string) => {
    setStepError(null);
    if (primaryDegree === title) {
      setPrimaryDegree(alternativeDegrees[0] ?? '');
      setAlternativeDegrees((prev) => prev.filter((d) => d !== title).slice(1));
      return;
    }
    if (alternativeDegrees.includes(title)) {
      setAlternativeDegrees((prev) => prev.filter((d) => d !== title));
      return;
    }
    if (!primaryDegree) {
      setPrimaryDegree(title);
      return;
    }
    if (alternativeDegrees.length >= 3) {
      setStepError('You can add up to 3 alternative degrees. Remove one first to add another.');
      return;
    }
    setAlternativeDegrees((prev) => [...prev, title]);
  };

  const makePrimary = (title: string) => {
    setAlternativeDegrees((prev) => [primaryDegree, ...prev.filter((d) => d !== title)].filter(Boolean));
    setPrimaryDegree(title);
  };

  const addCity = () => {
    const city = cityDraft.trim();
    if (!city) return;
    if (preferredCities.some((c) => c.toLowerCase() === city.toLowerCase())) {
      setCityDraft('');
      return;
    }
    if (preferredCities.length >= 5) {
      setStepError('You can add up to 5 preferred cities.');
      return;
    }
    setPreferredCities((prev) => [...prev, city]);
    setCityDraft('');
  };

  const pickExploreDegree = (title: string) => {
    setPrimaryDegree(title);
    setDegreeSearch(title);
    setDebouncedDegreeSearch(title);
    setUndecided(false);
    setStepError(null);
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
  const effectiveQuery = effectiveDegreeQuery();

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

        <nav aria-label="Wizard progress" className="grid grid-cols-2 gap-2 sm:grid-cols-5">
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

          <div className="grid gap-4 sm:grid-cols-2">
            <div className="max-w-sm space-y-1.5">
              <Select
                id="cg-result-status"
                label="Result Status"
                value={resultStatus}
                onChange={(e) => setResultStatus(e.target.value as 'completed' | 'awaiting_results' | 'expected_marks')}
                options={[
                  { value: '', label: 'Select result status' },
                  { value: 'completed', label: 'Final Result Declared (Completed)' },
                  { value: 'awaiting_results', label: 'Awaiting Final Part-II Results' },
                  { value: 'expected_marks', label: 'Expected / Part-I Marks Only' },
                ]}
              />
            </div>
            <div className="max-w-sm space-y-1.5">
              <label htmlFor="cg-completion-year" className="block text-sm font-medium text-[var(--color-primary)]">
                Completion Year (Optional)
              </label>
              <Input
                id="cg-completion-year"
                type="number"
                min={1990}
                max={2100}
                value={completionYear}
                onChange={(e) => setCompletionYear(e.target.value)}
                placeholder="e.g., 2025"
              />
            </div>
            <div className="max-w-sm space-y-1.5">
              <label htmlFor="cg-board" className="block text-sm font-medium text-[var(--color-primary)]">
                Board / University (Optional)
              </label>
              <Input
                id="cg-board"
                value={boardOrUniversity}
                onChange={(e) => setBoardOrUniversity(e.target.value)}
                placeholder="e.g., BISE Lahore, Cambridge, FBISE"
              />
            </div>
            {qualification === 'a_level' && (
              <div className="max-w-sm space-y-1.5">
                <Select
                  id="cg-ibcc"
                  label="IBCC Equivalence Certificate"
                  value={ibccEquivalence}
                  onChange={(e) => setIbccEquivalence(e.target.value as 'yes' | 'no' | 'pending')}
                  options={[
                    { value: '', label: 'Select IBCC status' },
                    { value: 'yes', label: 'Yes — IBCC Equivalence Available' },
                    { value: 'pending', label: 'Pending / Will Apply for IBCC Equivalence' },
                    { value: 'no', label: 'No IBCC Equivalence' },
                  ]}
                />
              </div>
            )}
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
              options={[
                { value: '', label: 'Select subject group' },
                ...subjectGroups.map((sg) => ({ value: sg.code, label: sg.label })),
              ]}
            />
            <div className="space-y-1.5">
              <label htmlFor="cg-cgpa" className="block text-sm font-medium text-[var(--color-primary)]">
                CGPA (Optional, 0–4.00)
              </label>
              <Input
                id="cg-cgpa"
                type="number"
                min={0}
                max={4}
                step="0.01"
                value={cgpa}
                onChange={(e) => setCgpa(e.target.value)}
                placeholder="e.g., 3.5"
              />
            </div>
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
                placeholder="e.g., 935"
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
                placeholder="e.g., 1100"
              />
            </div>
            <div className="flex flex-col justify-center rounded-md border border-[var(--color-border)] bg-white px-3 py-2">
              <span className="text-[11px] font-medium text-[var(--color-text-secondary)]">Calculated Percentage</span>
              <span className="text-lg font-bold text-[var(--color-primary)]">
                {hsscPct !== null ? `${hsscPct.toFixed(2)}%` : 'Enter marks to calculate'}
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
                    placeholder="e.g., 900"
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
                    placeholder="e.g., 1100"
                  />
                </div>
                <div className="flex flex-col justify-center rounded-md border border-[var(--color-border)] bg-[#FAFAFA] px-3 py-2">
                  <span className="text-[11px] font-medium text-[var(--color-text-secondary)]">SSC Percentage</span>
                  <span className="text-base font-semibold text-[var(--color-primary)]">
                    {sscPct !== null ? `${sscPct.toFixed(2)}%` : 'Enter marks to calculate'}
                  </span>
                </div>
              </div>
            )}
            {(subjects.includes('Mathematics') || subjects.includes('Physics')) && (
              <fieldset className="mt-4 grid gap-3 rounded-xl border border-slate-200 p-4 sm:grid-cols-2">
                <legend className="px-1 text-sm font-semibold">GIKI BSCS subject marks · optional</legend>
                {subjects.includes('Mathematics') && <label className="text-sm">HSSC Mathematics (%)
                  <Input type="number" min="0" max="100" step="any" value={mathPercent} onChange={e => setMathPercent(e.target.value)} />
                </label>}
                {subjects.includes('Physics') && <label className="text-sm">HSSC Physics (%)
                  <Input type="number" min="0" max="100" step="any" value={physicsPercent} onChange={e => setPhysicsPercent(e.target.value)} />
                </label>}
              </fieldset>
            )}
          </div>
        </div>
      )}

      {/* Step 3: Desired Degree — search-first, single input */}
      {step === 3 && (
        <div className="space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <label htmlFor="cg-degree-search" className="block text-sm font-semibold text-[var(--color-primary)]">
              What would you like to study?
            </label>
            <button
              type="button"
              onClick={() => {
                setUndecided((prev) => !prev);
                if (!undecided) setExploreRequested(false);
              }}
              className={`inline-flex items-center gap-1.5 rounded-full border px-3 py-1.5 text-xs font-medium transition ${
                undecided
                  ? 'border-[var(--color-primary)] bg-[var(--color-primary)] text-white'
                  : 'border-[var(--color-border)] bg-white text-[var(--color-primary)] hover:border-[var(--color-primary)]'
              }`}
            >
              <Compass className="h-3.5 w-3.5" aria-hidden="true" />
              I&apos;m not sure what to study
            </button>
          </div>

          <div className="relative">
            <Search className="pointer-events-none absolute left-3 top-2.5 h-4 w-4 text-[var(--color-text-secondary)]" />
            <Input
              id="cg-degree-search"
              value={degreeSearch}
              onChange={(e) => handleDegreeSearchChange(e.target.value)}
              placeholder="Search any degree, program, subject or field..."
              className="pl-9"
            />
          </div>
          <p className="text-xs text-[var(--color-text-secondary)]">
            Try a full name or an abbreviation — e.g. &ldquo;Computer Science&rdquo;, &ldquo;BSCS&rdquo;, &ldquo;MBBS&rdquo;,
            &ldquo;Psychology&rdquo;, &ldquo;Law&rdquo;. Or browse by field below.
          </p>

          {/* Category browsing */}
          {categoriesQuery.data && categoriesQuery.data.length > 0 && (
            <div className="space-y-2">
              <span className="block text-xs font-semibold text-[var(--color-primary)]">Browse by field</span>
              <div className="flex flex-wrap gap-2">
                <button
                  type="button"
                  onClick={() => setSelectedCategory('')}
                  className={`rounded-full border px-3 py-1 text-xs font-medium transition ${
                    selectedCategory === ''
                      ? 'border-[var(--color-primary)] bg-[var(--color-primary)] text-white'
                      : 'border-[var(--color-border)] bg-white text-[var(--color-text-secondary)] hover:border-[var(--color-primary)]'
                  }`}
                >
                  All fields
                </button>
                {categoriesQuery.data.map((cat) => {
                  const active = selectedCategory === cat.key;
                  return (
                    <button
                      key={cat.key}
                      type="button"
                      onClick={() => setSelectedCategory(active ? '' : cat.key)}
                      className={`rounded-full border px-3 py-1 text-xs font-medium transition ${
                        active
                          ? 'border-[var(--color-primary)] bg-[var(--color-primary)] text-white'
                          : 'border-[var(--color-border)] bg-white text-[var(--color-text-secondary)] hover:border-[var(--color-primary)]'
                      }`}
                    >
                      {cat.label} ({cat.count})
                    </button>
                  );
                })}
              </div>
            </div>
          )}

          <div className="max-w-xs">
            <Select
              id="cg-degree-level"
              label="Degree level"
              value={degreeLevel}
              onChange={(e) => setDegreeLevel(e.target.value)}
              options={DEGREE_LEVELS.map((l) => ({ value: l.value, label: l.label }))}
            />
          </div>

          {/* Selected degrees: one primary + up to 3 alternatives */}
          {(primaryDegree || alternativeDegrees.length > 0) && (
            <div className="space-y-2 rounded-lg border border-[var(--color-border)] bg-[#F7FBF8] p-3">
              <span className="block text-xs font-semibold text-[var(--color-primary)]">Your selected degrees</span>
              {primaryDegree && (
                <div className="flex flex-wrap items-center justify-between gap-2 rounded-md border border-[#C5DEC9] bg-white px-3 py-2 text-xs">
                  <span>
                    <span className="mr-2 rounded bg-[var(--color-primary)] px-1.5 py-0.5 text-[10px] font-bold text-white">PRIMARY</span>
                    <span className="font-semibold text-[var(--color-primary)]">{primaryDegree}</span>
                  </span>
                  <button
                    type="button"
                    onClick={() => toggleDegreeSelection(primaryDegree)}
                    className="inline-flex items-center gap-1 font-medium text-[#991B1B] hover:underline"
                    aria-label={`Remove primary degree ${primaryDegree}`}
                  >
                    <X className="h-3.5 w-3.5" aria-hidden="true" /> Remove
                  </button>
                </div>
              )}
              {alternativeDegrees.map((alt) => (
                <div
                  key={alt}
                  className="flex flex-wrap items-center justify-between gap-2 rounded-md border border-[var(--color-border)] bg-white px-3 py-2 text-xs"
                >
                  <span className="font-medium text-[var(--color-primary)]">{alt}</span>
                  <span className="flex items-center gap-3">
                    <button type="button" onClick={() => makePrimary(alt)} className="font-medium text-[var(--color-accent-action)] hover:underline">
                      Make primary
                    </button>
                    <button
                      type="button"
                      onClick={() => toggleDegreeSelection(alt)}
                      className="inline-flex items-center gap-1 font-medium text-[#991B1B] hover:underline"
                      aria-label={`Remove alternative degree ${alt}`}
                    >
                      <X className="h-3.5 w-3.5" aria-hidden="true" /> Remove
                    </button>
                  </span>
                </div>
              ))}
              <p className="text-[11px] text-[var(--color-text-secondary)]">
                Click a degree below to select it as your primary choice, or as an alternative (up to 3).
              </p>
            </div>
          )}

          {/* Degree search results */}
          {degreesQuery.isLoading ? (
            <LoadingState message="Loading matching degree options from backend..." />
          ) : degreesQuery.isError ? (
            <ErrorState message={getApiErrorMessage(degreesQuery.error)} onRetry={() => degreesQuery.refetch()} />
          ) : degreesQuery.data && degreesQuery.data.items.length > 0 ? (
            <div className="space-y-2">
              <p className="text-xs text-[var(--color-text-secondary)]">
                {degreesQuery.data.total} matching degree{degreesQuery.data.total === 1 ? '' : 's'} in the{' '}
                {degreesQuery.data.data_visibility_scope} catalog — click one to select it.
              </p>
              <div className="grid max-h-80 gap-2 overflow-y-auto pr-1 sm:grid-cols-2">
                {degreesQuery.data.items.map((deg) => {
                  const isPrimary = primaryDegree === deg.program_title;
                  const isAlt = alternativeDegrees.includes(deg.program_title);
                  const selected = isPrimary || isAlt;
                  const abbr = deriveAbbreviation(deg.program_title);
                  return (
                    <button
                      key={`${deg.normalized_title}-${deg.level}`}
                      type="button"
                      onClick={() => toggleDegreeSelection(deg.program_title)}
                      className={`flex items-start justify-between gap-2 rounded-lg border px-3 py-2 text-left text-xs transition ${
                        selected
                          ? 'border-[var(--color-primary)] bg-[#EEF5F0] font-semibold text-[var(--color-primary)]'
                          : 'border-[var(--color-border)] bg-white hover:border-[#A8C6B3]'
                      }`}
                    >
                      <div className="min-w-0">
                        <div className="flex flex-wrap items-center gap-1.5 font-medium text-[var(--color-primary)]">
                          <span className="break-words">{deg.program_title}</span>
                          {abbr && (
                            <span className="shrink-0 rounded bg-[#F3F4F6] px-1.5 py-0.5 text-[10px] font-bold text-[var(--color-text-secondary)]">
                              {abbr}
                            </span>
                          )}
                        </div>
                        <div className="mt-0.5 text-[11px] text-[var(--color-text-secondary)]">
                          {deg.discipline_broad ?? 'General'} · {deg.level}
                          {deg.variant_count != null && deg.variant_count > 1 ? ` · ${deg.variant_count} variants` : ''}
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
              No catalog degree titles matched &ldquo;{debouncedDegreeSearch}&rdquo;
              {selectedCategory ? ` in ${selectedCategory}` : ''} in the current{' '}
              {degreesQuery.data?.data_visibility_scope ?? 'active'} dataset. Try a broader term, a different field,
              or type your intended degree and continue — it will be used as your degree query.
            </div>
          )}

          {/* Explore path for undecided students */}
          {undecided && (
            <div className="space-y-3 rounded-lg border border-[var(--color-border)] bg-[#FAFAFA] p-4">
              <div className="flex items-center gap-2 text-sm font-semibold text-[var(--color-primary)]">
                <Compass className="h-4 w-4 text-[var(--color-accent-action)]" aria-hidden="true" />
                Explore fields that fit you
              </div>
              <p className="text-xs text-[var(--color-text-secondary)]">
                Pick the subjects you enjoy and tell us your interests. We will suggest fields of study — you can
                then pick one as your degree, or continue without a degree and receive field suggestions with your
                results.
              </p>
              <div className="space-y-2">
                <span className="block text-xs font-medium text-[var(--color-primary)]">Subjects you enjoy</span>
                <div className="flex flex-wrap gap-2">
                  {COMMON_SUBJECTS.map((subj) => {
                    const active = exploreSubjects.includes(subj);
                    return (
                      <button
                        key={subj}
                        type="button"
                        onClick={() => toggleExploreSubject(subj)}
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
              <div className="space-y-1.5">
                <label htmlFor="cg-interests" className="block text-xs font-medium text-[var(--color-primary)]">
                  Your interests (optional)
                </label>
                <Input
                  id="cg-interests"
                  value={exploreInterests}
                  onChange={(e) => setExploreInterests(e.target.value)}
                  placeholder="e.g., helping people, building things, business, writing"
                />
              </div>
              <Button
                type="button"
                variant="secondary"
                onClick={() => setExploreRequested(true)}
                disabled={exploreQuery.isFetching}
              >
                <Compass className="mr-1.5 h-4 w-4" aria-hidden="true" />
                {exploreQuery.isFetching ? 'Finding fields...' : 'Suggest fields for me'}
              </Button>
              {exploreQuery.isError && (
                <p className="text-xs text-[#991B1B]">{getApiErrorMessage(exploreQuery.error)}</p>
              )}
              {exploreQuery.data && exploreQuery.data.suggestions.length > 0 && (
                <div className="space-y-2">
                  {exploreQuery.data.suggestions.map((s) => (
                    <div key={s.category_key} className="rounded-lg border border-[var(--color-border)] bg-white p-3 text-xs">
                      <div className="font-semibold text-[var(--color-primary)]">{s.category_label}</div>
                      <p className="mt-0.5 text-[var(--color-text-secondary)]">{s.why}</p>
                      <div className="mt-2 flex flex-wrap gap-1.5">
                        {s.degree_examples.map((ex) => (
                          <button
                            key={ex}
                            type="button"
                            onClick={() => pickExploreDegree(ex)}
                            className="rounded-full border border-[var(--color-primary)] bg-[#EEF5F0] px-2.5 py-1 text-[11px] font-medium text-[var(--color-primary)] hover:bg-[#E2EFE6]"
                          >
                            {ex}
                          </button>
                        ))}
                      </div>
                    </div>
                  ))}
                </div>
              )}
              {exploreRequested && exploreQuery.data && exploreQuery.data.suggestions.length === 0 && (
                <p className="text-xs text-[var(--color-text-secondary)]">
                  No field suggestions came back for those subjects and interests. Try different subjects or continue
                  without a degree.
                </p>
              )}
            </div>
          )}
        </div>
      )}

      {/* Step 4: Preferences */}
      {step === 4 && (
        <div className="space-y-5">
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
              <label htmlFor="cg-city-draft" className="block text-sm font-medium text-[var(--color-primary)]">
                Preferred Cities (Optional, up to 5)
              </label>
              <div className="flex gap-2">
                <Input
                  id="cg-city-draft"
                  value={cityDraft}
                  onChange={(e) => setCityDraft(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter') {
                      e.preventDefault();
                      addCity();
                    }
                  }}
                  placeholder="e.g., Islamabad"
                />
                <Button type="button" variant="secondary" onClick={addCity}>
                  Add
                </Button>
              </div>
              {preferredCities.length > 0 && (
                <div className="flex flex-wrap gap-1.5 pt-1">
                  {preferredCities.map((city) => (
                    <span
                      key={city}
                      className="inline-flex items-center gap-1 rounded-full border border-[var(--color-primary)] bg-[#EEF5F0] px-2.5 py-1 text-xs font-medium text-[var(--color-primary)]"
                    >
                      {city}
                      <button
                        type="button"
                        onClick={() => setPreferredCities((prev) => prev.filter((c) => c !== city))}
                        aria-label={`Remove city ${city}`}
                        className="hover:text-[#991B1B]"
                      >
                        <X className="h-3 w-3" aria-hidden="true" />
                      </button>
                    </span>
                  ))}
                </div>
              )}
            </div>

            <Select
              id="cg-mode"
              label="Preferred Study Mode (Optional)"
              value={preferredMode}
              onChange={(e) => setPreferredMode(e.target.value)}
              options={STUDY_MODES.map((m) => ({ value: m.value, label: m.label }))}
            />

            <div className="space-y-1.5">
              <label htmlFor="cg-budget" className="block text-sm font-medium text-[var(--color-primary)]">
                Maximum Budget per Semester — PKR (Optional)
              </label>
              <Input
                id="cg-budget"
                type="number"
                min={1}
                step="1"
                value={budget}
                onChange={(e) => setBudget(e.target.value)}
                placeholder="e.g., 150000"
              />
              <p className="text-[11px] text-[var(--color-text-secondary)]">
                Programs with a published semester fee above your limit are excluded. Confirm missing fees with the university.
              </p>
            </div>

            <div className="space-y-2 pt-1">
              <label className="flex items-start gap-2 text-sm font-medium text-[var(--color-primary)]">
                <input
                  type="checkbox"
                  checked={willingToRelocate}
                  onChange={(e) => setWillingToRelocate(e.target.checked)}
                  className="mt-0.5 h-4 w-4 accent-[var(--color-primary)]"
                />
                Willing to relocate to another province if needed
              </label>
              <label className="flex items-start gap-2 text-sm font-medium text-[var(--color-primary)]">
                <input
                  type="checkbox"
                  checked={hostelRequired}
                  onChange={(e) => setHostelRequired(e.target.checked)}
                  className="mt-0.5 h-4 w-4 accent-[var(--color-primary)]"
                />
                I need hostel accommodation
              </label>
              <label className="flex items-start gap-2 text-sm font-medium text-[var(--color-primary)]">
                <input
                  type="checkbox"
                  checked={scholarshipRequired}
                  onChange={(e) => setScholarshipRequired(e.target.checked)}
                  className="mt-0.5 h-4 w-4 accent-[var(--color-primary)]"
                />
                I need a scholarship / financial aid
              </label>
            </div>
          </div>
        </div>
      )}

      {/* Step 5: Entry Test + Summary */}
      {step === 5 && (
        <div className="space-y-5">
          <div className="space-y-2">
            <label className="block text-sm font-semibold text-[var(--color-primary)]">
              Have you taken an entry test (NTS NAT, NU Test, ECAT, USAT, MDCAT, etc.)?
            </label>
            <div className="grid gap-3 sm:grid-cols-2">
              {(
                [
                  { value: 'taken', title: 'Yes — I have taken it', desc: 'Provide test name and percentage score (0–100%).' },
                  { value: 'planned', title: 'Planned — I will take it', desc: 'Provide the test name and its scheduled date, if known.' },
                  { value: 'not_taken', title: 'Not taken yet', desc: 'Treated as pending/conditional where an entry test is required — never treated as a pass.' },
                  { value: 'unknown', title: 'Not sure / Unknown', desc: 'You do not know whether an entry test applies to your chosen programs.' },
                ] as const
              ).map((opt) => {
                const selected = entryTestStatus === opt.value;
                return (
                  <button
                    key={opt.value}
                    type="button"
                    onClick={() => setEntryTestStatus(opt.value)}
                    className={`rounded-lg border p-3 text-left text-sm transition ${
                      selected
                        ? 'border-[var(--color-primary)] bg-[#EEF5F0] font-semibold text-[var(--color-primary)]'
                        : 'border-[var(--color-border)] bg-white'
                    }`}
                  >
                    {opt.title}
                    <p className="mt-1 text-xs font-normal text-[var(--color-text-secondary)]">{opt.desc}</p>
                  </button>
                );
              })}
            </div>
          </div>

          {(entryTestStatus === 'taken' || entryTestStatus === 'planned') && (
            <div className="grid gap-4 sm:grid-cols-3">
              <div className="space-y-1.5">
                <label htmlFor="cg-test-name" className="block text-sm font-medium text-[var(--color-primary)]">
                  Entry Test Name
                </label>
                <Input
                  id="cg-test-name"
                  value={entryTestName}
                  onChange={(e) => setEntryTestName(e.target.value)}
                  list="test-names"
                  placeholder="e.g., NET-Engineering or NU Test"
                />
                <datalist id="test-names">
                  {['NET-Engineering', 'NU Test', 'GIKI Admission Test', 'CUST Admission Test', 'NTS NAT-IE', 'NTS NAT-ICS', 'ECAT', 'MDCAT'].map(name => <option key={name} value={name} />)}
                </datalist>
              </div>
              {entryTestStatus === 'taken' ? (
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
              ) : (
                <div className="space-y-1.5">
                  <label htmlFor="cg-test-date" className="block text-sm font-medium text-[var(--color-primary)]">
                    Test Date (if known)
                  </label>
                  <Input
                    id="cg-test-date"
                    type="date"
                    value={entryTestDate}
                    onChange={(e) => setEntryTestDate(e.target.value)}
                  />
                </div>
              )}
              {entryTestStatus === 'taken' && (
                <div className="space-y-1.5">
                  <label htmlFor="cg-test-date-taken" className="block text-sm font-medium text-[var(--color-primary)]">
                    Test Date (Optional)
                  </label>
                  <Input
                    id="cg-test-date-taken"
                    type="date"
                    value={entryTestDate}
                    onChange={(e) => setEntryTestDate(e.target.value)}
                  />
                </div>
              )}
            </div>
          )}

          {/* Folded-in summary */}
          <div className="space-y-4 border-t border-[var(--color-border)] pt-4">
            <div className="flex items-center gap-2 text-sm font-semibold text-[var(--color-primary)]">
              <ClipboardCheck className="h-4 w-4 text-[var(--color-accent-action)]" aria-hidden="true" />
              Review Your Profile Before Evaluation
            </div>

            <div className="grid gap-3 sm:grid-cols-2">
              <div className="rounded-lg border border-[var(--color-border)] p-3 text-xs">
                <div className="flex items-center justify-between font-semibold text-[var(--color-primary)]">
                  <span>Qualification &amp; Result</span>
                  <button type="button" onClick={() => setStep(1)} className="text-[var(--color-accent-action)] hover:underline">
                    Edit
                  </button>
                </div>
                <p className="mt-1 text-[var(--color-text-secondary)]">
                  {qualifications.find((q) => q.code === qualification)?.label ?? qualification}
                  {resultStatus ? ` (${resultStatus.replace(/_/g, ' ')})` : ''}
                  {completionYear ? ` · ${completionYear}` : ''}
                  {boardOrUniversity ? ` · ${boardOrUniversity}` : ''}
                  {qualification === 'a_level' && ibccEquivalence ? ` · IBCC: ${ibccEquivalence}` : ''}
                </p>
              </div>

              <div className="rounded-lg border border-[var(--color-border)] p-3 text-xs">
                <div className="flex items-center justify-between font-semibold text-[var(--color-primary)]">
                  <span>Marks &amp; Subjects</span>
                  <button type="button" onClick={() => setStep(2)} className="text-[var(--color-accent-action)] hover:underline">
                    Edit
                  </button>
                </div>
                <p className="mt-1 text-[var(--color-text-secondary)]">
                  {obtainedMarks}/{totalMarks} ({hsscPct !== null ? `${hsscPct.toFixed(2)}%` : '—'})
                  {includeSsc && sscPct !== null ? ` · SSC: ${sscPct.toFixed(2)}%` : ''}
                  {cgpa ? ` · CGPA: ${cgpa}` : ''}
                </p>
                <p className="text-[var(--color-text-secondary)]">
                  Group: {subjectGroup.replace(/_/g, ' ')} {subjects.length > 0 ? `(${subjects.join(', ')})` : ''}
                </p>
              </div>

              <div className="rounded-lg border border-[var(--color-border)] p-3 text-xs">
                <div className="flex items-center justify-between font-semibold text-[var(--color-primary)]">
                  <span>Intended Degree &amp; Preferences</span>
                  <button type="button" onClick={() => setStep(3)} className="text-[var(--color-accent-action)] hover:underline">
                    Edit
                  </button>
                </div>
                <p className="mt-1 text-[var(--color-text-secondary)]">
                  Degree: {effectiveQuery ?? 'Undecided — field suggestions requested'}
                  {alternativeDegrees.length > 0 ? ` · Alternatives: ${alternativeDegrees.join(', ')}` : ''}
                </p>
                <p className="text-[var(--color-text-secondary)]">
                  Sector: {preferredSector} · Province: {preferredProvince ? preferredProvince.replace(/_/g, ' ') : 'Any'}
                  {preferredCities.length > 0 ? ` · Cities: ${preferredCities.join(', ')}` : ''} · Relocate:{' '}
                  {willingToRelocate ? 'Yes' : 'No'}
                  {preferredMode ? ` · Mode: ${preferredMode.replace(/_/g, ' ')}` : ''}
                  {budget ? ` · Budget: PKR ${Number(budget).toLocaleString('en-PK')} / semester` : ''}
                  {hostelRequired ? ' · Hostel needed' : ''}
                  {scholarshipRequired ? ' · Scholarship needed' : ''}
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
                    ? `${entryTestName || 'Specified test'} — ${entryTestScore ? `${entryTestScore}%` : 'score not entered'}${entryTestDate ? ` · ${entryTestDate}` : ''}`
                    : entryTestStatus === 'planned'
                      ? `Planned${entryTestName ? `: ${entryTestName}` : ''}${entryTestDate ? ` · ${entryTestDate}` : ''}`
                      : entryTestStatus === 'not_taken'
                        ? 'Not taken yet'
                        : entryTestStatus === 'unknown'
                          ? 'Unknown'
                          : 'Not selected'}
                </p>
              </div>
            </div>

            {validateMut.isPending && (
              <p className="text-xs text-[var(--color-text-secondary)]">Validating your profile with the server...</p>
            )}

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

        {step < 5 ? (
          <Button type="button" onClick={handleNext} disabled={validateMut.isPending}>
            Next
            <ArrowRight className="ml-1.5 h-4 w-4" aria-hidden="true" />
          </Button>
        ) : (
          <Button type="button" onClick={handleSubmit} disabled={isSubmitting || validateMut.isPending}>
            <Sparkles className="mr-1.5 h-4 w-4" aria-hidden="true" />
            {isSubmitting ? 'Evaluating Universities...' : 'Find My Best Options'}
          </Button>
        )}
      </div>
    </Card>
  );
}

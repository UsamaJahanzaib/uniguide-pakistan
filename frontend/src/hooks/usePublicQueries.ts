import { useMutation, useQuery } from '@tanstack/react-query';
import type {
  AdmissionSearchParams,
  FeeSearchParams,
  ProgramSearchParams,
  ScholarshipSearchParams,
  UniversitySearchParams,
} from '@/schemas/search';
import { publicApi } from '@/services/publicApi';
import type { CompareRequest, StudentGuidanceProfile } from '@/types/api';

export const publicQueryKeys = {
  universities: (params: Partial<UniversitySearchParams>) => ['public', 'universities', params] as const,
  allUniversities: ['public', 'universities', 'all'] as const,
  universityDetail: (slug: string) => ['public', 'university', slug] as const,
  campuses: (slug: string, recognizedOnly: boolean) => ['public', 'campuses', slug, recognizedOnly] as const,
  programs: (params: Partial<ProgramSearchParams>) => ['public', 'programs', params] as const,
  programDetail: (programId: string) => ['public', 'program', programId] as const,
  eligibility: (programId: string) => ['public', 'eligibility', programId] as const,
  admissions: (params: Record<string, unknown>) => ['public', 'admissions', params] as const,
  fees: (params: Record<string, unknown>) => ['public', 'fees', params] as const,
  scholarships: (params: Record<string, unknown>) => ['public', 'scholarships', params] as const,
  accreditations: (params: Record<string, unknown>) => ['public', 'accreditations', params] as const,
  compare: (institutionIds: string[]) => ['public', 'compare', institutionIds] as const,
};

export function useUniversitiesQuery(params: Partial<UniversitySearchParams> = {}) {
  return useQuery({
    queryKey: publicQueryKeys.universities(params),
    queryFn: () => publicApi.listUniversities(params),
  });
}

export function useAllPublishedUniversitiesQuery() {
  return useQuery({
    queryKey: publicQueryKeys.allUniversities,
    queryFn: () => publicApi.listAllPublishedUniversities(),
    staleTime: 5 * 60_000,
  });
}

export function useUniversityDetailQuery(slug: string) {
  return useQuery({
    queryKey: publicQueryKeys.universityDetail(slug),
    queryFn: () => publicApi.getUniversityBySlug(slug),
    enabled: Boolean(slug),
  });
}

export function useProgramsQuery(params: Partial<ProgramSearchParams> = {}, enabled = true) {
  return useQuery({
    queryKey: publicQueryKeys.programs(params),
    queryFn: () => publicApi.listPrograms(params),
    enabled,
  });
}

export function useProgramDetailQuery(programId: string) {
  return useQuery({
    queryKey: publicQueryKeys.programDetail(programId),
    queryFn: () => publicApi.getProgramDetail(programId),
    enabled: Boolean(programId),
  });
}

export function useProgramEligibilityQuery(programId: string) {
  return useQuery({
    queryKey: publicQueryKeys.eligibility(programId),
    queryFn: () => publicApi.getProgramEligibility(programId),
    enabled: Boolean(programId),
  });
}

export function useInstitutionAccreditationsQuery(institutionId: string) {
  const params = { institution_id: institutionId, page_size: 50 };
  return useQuery({
    queryKey: publicQueryKeys.accreditations(params),
    queryFn: () => publicApi.listAccreditations(params),
    enabled: Boolean(institutionId),
  });
}

export function useInstitutionAdmissionsQuery(institutionId: string) {
  const params = { institution_id: institutionId, scope: 'all' as const, page_size: 50 };
  return useQuery({
    queryKey: publicQueryKeys.admissions(params),
    queryFn: () => publicApi.listAdmissions(params),
    enabled: Boolean(institutionId),
  });
}

export function useAdmissionsQuery(params: Partial<AdmissionSearchParams> = {}) {
  return useQuery({
    queryKey: publicQueryKeys.admissions(params),
    queryFn: () => publicApi.listAdmissions(params),
  });
}

export function useInstitutionFeesQuery(institutionId: string) {
  const params = { institution_id: institutionId, scope: 'all' as const, page_size: 50 };
  return useQuery({
    queryKey: publicQueryKeys.fees(params),
    queryFn: () => publicApi.listFees(params),
    enabled: Boolean(institutionId),
  });
}

export function useFeesQuery(params: Partial<FeeSearchParams> = {}) {
  return useQuery({
    queryKey: publicQueryKeys.fees(params),
    queryFn: () => publicApi.listFees(params),
  });
}

export function useInstitutionScholarshipsQuery(institutionId: string) {
  const params = { institution_id: institutionId, page_size: 50 };
  return useQuery({
    queryKey: publicQueryKeys.scholarships(params),
    queryFn: () => publicApi.listScholarships(params),
    enabled: Boolean(institutionId),
  });
}

export function useScholarshipsQuery(params: Partial<ScholarshipSearchParams> = {}) {
  return useQuery({
    queryKey: publicQueryKeys.scholarships(params),
    queryFn: () => publicApi.listScholarships(params),
  });
}

export function useCompareQuery(institutionIds: string[]) {
  const normalized = [...institutionIds];
  return useQuery({
    queryKey: publicQueryKeys.compare(normalized),
    queryFn: () => publicApi.compare({ institution_ids: normalized, program_ids: [] }),
    enabled: normalized.length >= 2 && normalized.length <= 4,
    retry: false,
  });
}

export function useCompareMutation() {
  return useMutation({
    mutationFn: (payload: CompareRequest) => publicApi.compare(payload),
  });
}

export function useCareerQualificationsQuery() {
  return useQuery({
    queryKey: ['public', 'career-guidance', 'qualifications'] as const,
    queryFn: () => publicApi.getCareerQualifications(),
    staleTime: 10 * 60_000,
  });
}

export function useCareerDegreesQuery(
  q: string,
  level = 'undergraduate',
  limit = 40,
  opts: { category?: string; offset?: number } = {},
) {
  return useQuery({
    queryKey: ['public', 'career-guidance', 'degrees', q, level, limit, opts.category ?? '', opts.offset ?? 0] as const,
    queryFn: () =>
      publicApi.listCareerDegrees({ q: q || undefined, level, limit, category: opts.category || undefined, offset: opts.offset }),
    staleTime: 60_000,
  });
}

export function useCareerDegreeCategoriesQuery() {
  return useQuery({
    queryKey: ['public', 'career-guidance', 'degrees', 'categories'] as const,
    queryFn: () => publicApi.listCareerDegreeCategories(),
    staleTime: 10 * 60_000,
  });
}

export function useExploreCareerFieldsQuery(subjects: string, interests: string, enabled = false) {
  return useQuery({
    queryKey: ['public', 'career-guidance', 'explore', subjects, interests] as const,
    queryFn: () => publicApi.exploreCareerFields({ subjects: subjects || undefined, interests: interests || undefined }),
    enabled,
    staleTime: 60_000,
  });
}

export function useCareerEvaluationMutation() {
  return useMutation({
    mutationFn: (profile: StudentGuidanceProfile) => publicApi.evaluateCareerProfile(profile),
  });
}

export function useValidateCareerProfileMutation() {
  return useMutation({
    mutationFn: (profile: StudentGuidanceProfile) => publicApi.validateCareerProfile(profile),
  });
}

export function useCareerRecommendationsMutation() {
  return useMutation({
    mutationFn: (profile: StudentGuidanceProfile) => publicApi.getCareerRecommendations(profile),
  });
}

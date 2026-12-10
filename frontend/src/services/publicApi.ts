import { apiClient } from '@/api/client';
import { ENV } from '@/constants/env';
import type { ProgramSearchParams, UniversitySearchParams } from '@/schemas/search';
import type {
  CompareRequest,
  CompareResponse,
  DegreeCategoryItem,
  DegreeCategoriesResponse,
  DegreesMetadataResponse,
  ExploreResponse,
  GuidanceEvaluateResponse,
  GuidanceRecommendationResponse,
  HealthResponse,
  PaginatedResponse,
  ProfileValidationResponse,
  PublicAccreditationOut,
  PublicAdmissionOut,
  PublicCampusOut,
  PublicEligibilityResponse,
  PublicFeeScheduleOut,
  PublicOfferingOut,
  PublicProgramDetail,
  PublicProgramSummary,
  PublicScholarshipOut,
  PublicUniversityDetail,
  PublicUniversitySummary,
  QualificationsMetadataResponse,
  ReadinessResponse,
  StudentGuidanceProfile,
} from '@/types/api';

const API_SCOPE_PREFIX = ENV.ENABLE_PREVIEW_MODE ? '/preview' : '/public';

export const publicApi = {
  async getHealth(): Promise<HealthResponse> {
    const { data } = await apiClient.get<HealthResponse>('/health');
    return data;
  },
  async getReady(): Promise<ReadinessResponse> {
    const { data } = await apiClient.get<ReadinessResponse>('/ready');
    return data;
  },
  async listUniversities(params: Partial<UniversitySearchParams> = {}): Promise<PaginatedResponse<PublicUniversitySummary>> {
    const { data } = await apiClient.get<PaginatedResponse<PublicUniversitySummary>>(`${API_SCOPE_PREFIX}/universities`, { params });
    return data;
  },
  async listAllPublishedUniversities(): Promise<PaginatedResponse<PublicUniversitySummary>> {
    const first = await publicApi.listUniversities({ page: 1, page_size: 100, sort: 'canonical_name' });
    if (first.total_pages <= 1) {
      return first;
    }
    const maxPages = Math.min(first.total_pages, 20);
    const restPages = Array.from({ length: maxPages - 1 }, (_, idx) => idx + 2);
    const restResponses = await Promise.all(
      restPages.map((page) => publicApi.listUniversities({ page, page_size: 100, sort: 'canonical_name' })),
    );
    const items = [...first.items, ...restResponses.flatMap((r) => r.items)];
    return {
      ...first,
      items,
      page_size: items.length || first.page_size,
    };
  },
  async getUniversityBySlug(slug: string): Promise<PublicUniversityDetail> {
    const { data } = await apiClient.get<PublicUniversityDetail>(`${API_SCOPE_PREFIX}/universities/${encodeURIComponent(slug)}`);
    return data;
  },
  async listUniversityCampuses(slug: string, recognizedOnly = false): Promise<PublicCampusOut[]> {
    const { data } = await apiClient.get<PublicCampusOut[]>(`${API_SCOPE_PREFIX}/universities/${encodeURIComponent(slug)}/campuses`, {
      params: { recognized_only: recognizedOnly },
    });
    return data;
  },
  async getCampus(campusId: string): Promise<PublicCampusOut> {
    const { data } = await apiClient.get<PublicCampusOut>(`${API_SCOPE_PREFIX}/campuses/${campusId}`);
    return data;
  },
  async listPrograms(params: Partial<ProgramSearchParams> = {}): Promise<PaginatedResponse<PublicProgramSummary>> {
    const { data } = await apiClient.get<PaginatedResponse<PublicProgramSummary>>(`${API_SCOPE_PREFIX}/programs`, { params });
    return data;
  },
  async getProgramDetail(programId: string): Promise<PublicProgramDetail> {
    const { data } = await apiClient.get<PublicProgramDetail>(`${API_SCOPE_PREFIX}/programs/${programId}`);
    return data;
  },
  async getProgramEligibility(programId: string): Promise<PublicEligibilityResponse> {
    const { data } = await apiClient.get<PublicEligibilityResponse>(`${API_SCOPE_PREFIX}/programs/${programId}/eligibility`);
    return data;
  },
  async listOfferings(params: { program_id?: string; institution_id?: string; campus_id?: string; page?: number; page_size?: number } = {}): Promise<PaginatedResponse<PublicOfferingOut>> {
    const { data } = await apiClient.get<PaginatedResponse<PublicOfferingOut>>(`${API_SCOPE_PREFIX}/offerings`, { params });
    return data;
  },
  async listAdmissions(params: { scope?: 'current' | 'historical' | 'all'; institution_id?: string; page?: number; page_size?: number } = {}): Promise<PaginatedResponse<PublicAdmissionOut>> {
    const { data } = await apiClient.get<PaginatedResponse<PublicAdmissionOut>>(`${API_SCOPE_PREFIX}/admissions`, { params });
    return data;
  },
  async listFees(params: { scope?: 'current' | 'historical' | 'all'; institution_id?: string; offering_id?: string; currency?: 'PKR' | 'USD'; page?: number; page_size?: number } = {}): Promise<PaginatedResponse<PublicFeeScheduleOut>> {
    const { data } = await apiClient.get<PaginatedResponse<PublicFeeScheduleOut>>(`${API_SCOPE_PREFIX}/fees`, { params });
    return data;
  },
  async listScholarships(params: { institution_id?: string; scholarship_type?: string; page?: number; page_size?: number } = {}): Promise<PaginatedResponse<PublicScholarshipOut>> {
    const { data } = await apiClient.get<PaginatedResponse<PublicScholarshipOut>>(`${API_SCOPE_PREFIX}/scholarships`, { params });
    return data;
  },
  async listAccreditations(params: { institution_id?: string; authority_acronym?: string; tier?: string; page?: number; page_size?: number } = {}): Promise<PaginatedResponse<PublicAccreditationOut>> {
    const { data } = await apiClient.get<PaginatedResponse<PublicAccreditationOut>>(`${API_SCOPE_PREFIX}/accreditations`, { params });
    return data;
  },
  async compare(body: CompareRequest): Promise<CompareResponse> {
    const { data } = await apiClient.post<CompareResponse>(`${API_SCOPE_PREFIX}/compare`, body);
    return data;
  },
  async getCareerQualifications(): Promise<QualificationsMetadataResponse> {
    const { data } = await apiClient.get<QualificationsMetadataResponse>(`${API_SCOPE_PREFIX}/career-guidance/qualifications`);
    return data;
  },
  async listCareerDegrees(params: { q?: string; level?: string; category?: string; limit?: number; offset?: number } = {}): Promise<DegreesMetadataResponse> {
    const { data } = await apiClient.get<DegreesMetadataResponse>(`${API_SCOPE_PREFIX}/career-guidance/degrees`, { params });
    return data;
  },
  async listCareerDegreeCategories(): Promise<DegreeCategoryItem[]> {
    const { data } = await apiClient.get<DegreeCategoriesResponse>(`${API_SCOPE_PREFIX}/career-guidance/degrees/categories`);
    return data.categories;
  },
  async exploreCareerFields(params: { subjects?: string; interests?: string } = {}): Promise<ExploreResponse> {
    const { data } = await apiClient.get<ExploreResponse>(`${API_SCOPE_PREFIX}/career-guidance/explore`, { params });
    return data;
  },
  async validateCareerProfile(profile: StudentGuidanceProfile): Promise<ProfileValidationResponse> {
    const { data } = await apiClient.post<ProfileValidationResponse>(`${API_SCOPE_PREFIX}/career-guidance/profile/validate`, profile);
    return data;
  },
  async evaluateCareerProfile(profile: StudentGuidanceProfile): Promise<GuidanceEvaluateResponse> {
    const { data } = await apiClient.post<GuidanceEvaluateResponse>(`${API_SCOPE_PREFIX}/career-guidance/evaluate`, profile);
    return data;
  },
  async getCareerRecommendations(profile: StudentGuidanceProfile): Promise<GuidanceRecommendationResponse> {
    const { data } = await apiClient.post<GuidanceRecommendationResponse>(`${API_SCOPE_PREFIX}/career-guidance/recommendations`, profile);
    return data;
  },
};

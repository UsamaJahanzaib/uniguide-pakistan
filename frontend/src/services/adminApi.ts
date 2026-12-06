import { apiClient } from '@/api/client';
import type { RevisionResponse, WorkflowTransitionResponse } from '@/types/api';

export interface ReviewQueueSummary {
  institutions_total: number;
  institutions_draft: number;
  institutions_published: number;
  institutions_flagged: number;
  campuses_total: number;
  campuses_unverified_main: number;
  offerings_unresolved_campus: number;
  programs_db_total: number;
  eligibility_rules_total: number;
  eligibility_null_structured: number;
  admissions_total: number;
  fee_schedules_total: number;
  scholarships_total: number;
  unresolved_followup_total: number;
  reconciled_stage19_programs: number;
  potential_duplicate_groups: number;
  proposals_by_state: Record<string, number>;
}

export interface ReviewQueuePage {
  items: Array<Record<string, unknown>>;
  total: number;
  page: number;
  page_size: number;
}

export interface ReviewProposal {
  proposal_id: string;
  queue_type: string;
  entity_type: string;
  entity_id?: string | null;
  institution_id?: string | null;
  institution_name: string;
  title: string;
  previous_value?: Record<string, unknown> | null;
  proposed_value: Record<string, unknown>;
  source_url: string;
  academic_session?: string | null;
  evidence_status: string;
  proposal_state: string;
  submitted_by: string;
  reviewed_by?: string | null;
  approved_by?: string | null;
  submitted_at: string;
  reviewed_at?: string | null;
  approved_at?: string | null;
  review_notes?: string | null;
  rejection_reason?: string | null;
}

export interface AuditHistoryResponse {
  items: Array<{
    event_id: string;
    actor_id: string | null;
    actor_role: string | null;
    action: string;
    entity_type: string | null;
    entity_id: string | null;
    metadata: Record<string, unknown> | null;
    created_at: string;
  }>;
  total: number;
}

export interface GovernanceStatusResponse {
  email: string;
  role: string;
  is_active: boolean;
  mfa_enabled: boolean;
  governance_policy: 'TWO_PERSON' | 'SINGLE_OWNER';
  permissions: {
    can_submit: boolean;
    can_review: boolean;
    can_manage_queues: boolean;
    can_self_approve: boolean;
  };
  active_approver_accounts: number;
  separate_approver_required: boolean;
  pending_review_count: number;
  my_submissions_count: number;
  my_correction_requests_count: number;
}

export const adminApi = {
  async transitionWorkflow(
    entityType: string,
    entityId: string,
    action: 'submit' | 'approve' | 'publish' | 'reject' | 'archive',
    reason: string,
  ): Promise<WorkflowTransitionResponse> {
    const { data } = await apiClient.post<WorkflowTransitionResponse>(
      `/admin/workflow/${encodeURIComponent(entityType)}/${entityId}/${action}`,
      { reason },
    );
    return data;
  },
  async transitionRevision(
    revisionId: string,
    action: 'approve' | 'publish' | 'reject',
    reason: string,
  ): Promise<RevisionResponse> {
    const { data } = await apiClient.post<RevisionResponse>(
      `/admin/revisions/${revisionId}/${action}`,
      { reason },
    );
    return data;
  },
  async listJobs(): Promise<{ jobs: Array<Record<string, string>> }> {
    const { data } = await apiClient.get<{ jobs: Array<Record<string, string>> }>('/admin/jobs');
    return data;
  },
  async getReviewSummary(): Promise<ReviewQueueSummary> {
    const { data } = await apiClient.get<ReviewQueueSummary>('/admin/review/summary');
    return data;
  },
  async listQueue(
    endpoint: 'institutions' | 'campuses' | 'programs' | 'eligibility' | 'admissions-fees' | 'unresolved',
    params: Record<string, string | number | undefined>,
  ): Promise<ReviewQueuePage> {
    const { data } = await apiClient.get<ReviewQueuePage>(`/admin/review/${endpoint}`, { params });
    return data;
  },
  async listProposals(params: { queue_type?: string; state?: string; q?: string } = {}): Promise<ReviewProposal[]> {
    const { data } = await apiClient.get<ReviewProposal[]>('/admin/review/proposals', { params });
    return data;
  },
  async createProposal(payload: {
    queue_type: string;
    entity_type: string;
    entity_id?: string | null;
    institution_id?: string | null;
    institution_name: string;
    title: string;
    previous_value?: Record<string, unknown> | null;
    proposed_value: Record<string, unknown>;
    source_url: string;
    academic_session?: string | null;
    evidence_status: string;
  }): Promise<ReviewProposal> {
    const { data } = await apiClient.post<ReviewProposal>('/admin/review/proposals', payload);
    return data;
  },
  async reviewProposal(
    proposalId: string,
    payload: { action: 'accept' | 'reject' | 'request_correction'; reason: string; corrected_value?: Record<string, unknown> | null },
  ): Promise<ReviewProposal> {
    const { data } = await apiClient.post<ReviewProposal>(`/admin/review/proposals/${proposalId}/review`, payload);
    return data;
  },
  async resubmitProposal(
    proposalId: string,
    payload: { proposed_value: Record<string, unknown>; source_url: string; reason: string },
  ): Promise<ReviewProposal> {
    const { data } = await apiClient.post<ReviewProposal>(`/admin/review/proposals/${proposalId}/resubmit`, payload);
    return data;
  },
  async approveProposal(proposalId: string, reason: string): Promise<ReviewProposal> {
    const { data } = await apiClient.post<ReviewProposal>(`/admin/review/proposals/${proposalId}/approve`, { reason });
    return data;
  },
  async getAuditHistory(limit = 50): Promise<AuditHistoryResponse> {
    const { data } = await apiClient.get<AuditHistoryResponse>('/admin/review/audit-history', { params: { limit } });
    return data;
  },
  async getGovernanceStatus(): Promise<GovernanceStatusResponse> {
    const { data } = await apiClient.get<GovernanceStatusResponse>('/admin/review/governance-status');
    return data;
  },
};

import { useCallback, useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  AlertTriangle,
  Building2,
  CheckCircle2,
  ClipboardList,
  ExternalLink,
  FileCheck2,
  GraduationCap,
  History,
  LogOut,
  MapPin,
  Search,
  ShieldAlert,
  Wallet,
} from 'lucide-react';
import { normalizeApiError } from '@/api/errors';
import {
  adminApi,
  type AuditHistoryResponse,
  type GovernanceStatusResponse,
  type ReviewProposal,
  type ReviewQueuePage,
  type ReviewQueueSummary,
} from '@/services/adminApi';
import { authApi } from '@/services/authApi';
import type { UserSummary } from '@/types/api';

type TabKey =
  | 'proposals'
  | 'institutions'
  | 'campuses'
  | 'programs'
  | 'eligibility'
  | 'admissions_fees'
  | 'unresolved'
  | 'audit';

const TABS: Array<{ key: TabKey; label: string }> = [
  { key: 'proposals', label: 'Proposals Queue' },
  { key: 'institutions', label: 'Institution Identity' },
  { key: 'campuses', label: 'Campus Review' },
  { key: 'programs', label: 'Programs & Duplicates' },
  { key: 'eligibility', label: 'Eligibility Criteria' },
  { key: 'admissions_fees', label: 'Admissions, Fees & Aid' },
  { key: 'unresolved', label: 'Unresolved Follow-Up' },
  { key: 'audit', label: 'Approval History' },
];

export function AdminReviewPage() {
  const navigate = useNavigate();
  const [user, setUser] = useState<UserSummary | null>(null);
  const [govStatus, setGovStatus] = useState<GovernanceStatusResponse | null>(null);
  const [mfaEnrollData, setMfaEnrollData] = useState<{ secret: string; provisioning_uri: string } | null>(null);
  const [mfaCodeInput, setMfaCodeInput] = useState('');
  const [summary, setSummary] = useState<ReviewQueueSummary | null>(null);
  const [activeTab, setActiveTab] = useState<TabKey>('proposals');
  const [search, setSearch] = useState('');
  const [filterVal, setFilterVal] = useState('');
  const [admCategory, setAdmCategory] = useState<'admissions' | 'fees' | 'scholarships'>('admissions');
  const [queuePage, setQueuePage] = useState<ReviewQueuePage | null>(null);
  const [proposals, setProposals] = useState<ReviewProposal[]>([]);
  const [auditHistory, setAuditHistory] = useState<AuditHistoryResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [actionMsg, setActionMsg] = useState<string | null>(null);
  const [selectedProposal, setSelectedProposal] = useState<ReviewProposal | null>(null);
  const [decisionReason, setDecisionReason] = useState('');
  const [resubmitJson, setResubmitJson] = useState('');

  // New proposal modal/panel state
  const [showNewForm, setShowNewForm] = useState(false);
  const [newQueue, setNewQueue] = useState('institution_identity');
  const [newInstName, setNewInstName] = useState('');
  const [newTitle, setNewTitle] = useState('');
  const [newPrevJson, setNewPrevJson] = useState('{"status":"unverified"}');
  const [newPropJson, setNewPropJson] = useState('{"status":"verified_official"}');
  const [newSourceUrl, setNewSourceUrl] = useState('https://');
  const [newSession, setNewSession] = useState('2026-27');

  const loadHeader = useCallback(async () => {
    try {
      const [me, sum, gov] = await Promise.all([
        authApi.me(),
        adminApi.getReviewSummary(),
        adminApi.getGovernanceStatus(),
      ]);
      setUser(me);
      setSummary(sum);
      setGovStatus(gov);
    } catch (err) {
      const norm = normalizeApiError(err);
      if (norm.status === 401) {
        navigate('/admin/login');
        return;
      }
      setError(norm.message);
    }
  }, [navigate]);

  const loadTabData = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      if (activeTab === 'proposals') {
        const rows = await adminApi.listProposals({
          state: filterVal || undefined,
          q: search.trim() || undefined,
        });
        setProposals(rows);
      } else if (activeTab === 'audit') {
        const hist = await adminApi.getAuditHistory(50);
        setAuditHistory(hist);
      } else if (activeTab === 'admissions_fees') {
        const page = await adminApi.listQueue('admissions-fees', {
          category: admCategory,
          q: search.trim() || undefined,
          page: 1,
          page_size: 20,
        });
        setQueuePage(page);
      } else {
        const params: Record<string, string | number | undefined> = {
          q: search.trim() || undefined,
          page: 1,
          page_size: 20,
        };
        if (activeTab === 'programs' && filterVal) params.level = filterVal;
        else if (activeTab === 'eligibility' && filterVal) params.structured = filterVal;
        else if (filterVal) params.status = filterVal;

        const page = await adminApi.listQueue(activeTab, params);
        setQueuePage(page);
      }
    } catch (err) {
      setQueuePage(null);
      setError(normalizeApiError(err).message);
    } finally {
      setLoading(false);
    }
  }, [activeTab, admCategory, filterVal, search]);

  useEffect(() => {
    void loadHeader();
  }, [loadHeader]);

  useEffect(() => {
    if (user) {
      void loadTabData();
    }
  }, [user, loadTabData]);

  async function handleProposalSubmit() {
    setError(null);
    setActionMsg(null);
    try {
      const prevObj = newPrevJson.trim() ? JSON.parse(newPrevJson) : null;
      const propObj = JSON.parse(newPropJson);
      await adminApi.createProposal({
        queue_type: newQueue,
        entity_type: newQueue,
        institution_name: newInstName.trim(),
        title: newTitle.trim(),
        previous_value: prevObj,
        proposed_value: propObj,
        source_url: newSourceUrl.trim(),
        academic_session: newSession.trim() || null,
        evidence_status: 'VERIFIED_OFFICIAL',
      });
      setShowNewForm(false);
      setActionMsg('Proposal submitted to human-review queue.');
      await Promise.all([loadHeader(), loadTabData()]);
    } catch (err) {
      setError(err instanceof SyntaxError ? 'Invalid JSON in Previous/Proposed Value.' : normalizeApiError(err).message);
    }
  }

  async function handleReviewDecision(action: 'accept' | 'reject' | 'request_correction') {
    if (!selectedProposal) return;
    setError(null);
    setActionMsg(null);
    try {
      const updated = await adminApi.reviewProposal(selectedProposal.proposal_id, {
        action,
        reason: decisionReason.trim() || `Reviewer action: ${action}`,
      });
      setSelectedProposal(updated);
      setDecisionReason('');
      setActionMsg(`Proposal updated to '${updated.proposal_state}'.`);
      await Promise.all([loadHeader(), loadTabData()]);
    } catch (err) {
      setError(normalizeApiError(err).message);
    }
  }

  async function handleFinalApprove() {
    if (!selectedProposal) return;
    setError(null);
    setActionMsg(null);
    try {
      const updated = await adminApi.approveProposal(
        selectedProposal.proposal_id,
        decisionReason.trim() || 'Two-person final approval granted',
      );
      setSelectedProposal(updated);
      setDecisionReason('');
      setActionMsg('Proposal approved (not auto-published).');
      await Promise.all([loadHeader(), loadTabData()]);
    } catch (err) {
      setError(normalizeApiError(err).message);
    }
  }

  async function handleResubmit() {
    if (!selectedProposal) return;
    setError(null);
    setActionMsg(null);
    try {
      const parsedProposed = resubmitJson.trim()
        ? (JSON.parse(resubmitJson) as Record<string, unknown>)
        : selectedProposal.proposed_value;
      const updated = await adminApi.resubmitProposal(selectedProposal.proposal_id, {
        proposed_value: parsedProposed,
        source_url: selectedProposal.source_url,
        reason: decisionReason.trim() || 'Researcher submitted requested correction',
      });
      setSelectedProposal(updated);
      setDecisionReason('');
      setActionMsg('Corrected proposal resubmitted for review.');
      await Promise.all([loadHeader(), loadTabData()]);
    } catch (err) {
      setError(
        err instanceof SyntaxError
          ? 'Invalid JSON in Corrected Proposed Value.'
          : normalizeApiError(err).message,
      );
    }
  }

  async function handleLogout() {
    await authApi.logout();
    navigate('/admin/login');
  }

  return (
    <div className="mx-auto max-w-7xl px-4 py-6 sm:px-6">
      {/* Header & Governance Banner */}
      <div className="mb-6 flex flex-wrap items-center justify-between gap-4 border-b border-slate-200 pb-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">National Data Reconciliation & Review Console</h1>
          <p className="text-sm text-slate-600">
            Auditable researcher submission, reviewer verification, and two-person approval before national publication.
          </p>
        </div>
        <div className="flex items-center gap-3">
          {user && (
            <span className="rounded-full border border-emerald-200 bg-emerald-50 px-3 py-1 text-xs font-semibold text-emerald-800">
              {user.email} ({user.role})
            </span>
          )}
          <button
            type="button"
            onClick={handleLogout}
            className="inline-flex items-center gap-1.5 rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50"
          >
            <LogOut className="h-3.5 w-3.5" />
            Sign Out
          </button>
        </div>
      </div>

      <div className="mb-4 rounded-xl border border-amber-200 bg-amber-50 px-4 py-3 text-xs text-amber-900">
        <strong>Governance Lock Active:</strong> 0 institutions published. No proposals are auto-imported or auto-published; two distinct actors are required for submission and final approval.
      </div>

      {/* Owner Account, MFA & Separate Approver Status Bar */}
      {govStatus && (
        <div className="mb-6 rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div className="flex flex-wrap items-center gap-2 text-xs">
              <span className="font-bold text-slate-900">Operator Status:</span>
              <span className="rounded-full bg-emerald-100 px-2.5 py-0.5 font-semibold text-emerald-800">
                {govStatus.is_active ? 'Active' : 'Inactive'} ({govStatus.role})
              </span>
              <span
                className={`rounded-full px-2.5 py-0.5 font-semibold ${
                  govStatus.mfa_enabled ? 'bg-emerald-100 text-emerald-800' : 'bg-amber-100 text-amber-900'
                }`}
              >
                {govStatus.mfa_enabled ? 'MFA Enrolled' : 'MFA Not Enrolled'}
              </span>
              <span className="rounded-full bg-slate-100 px-2.5 py-0.5 font-medium text-slate-700">
                Policy: {govStatus.governance_policy} · Permissions: {govStatus.permissions.can_submit ? 'Submit' : ''}{govStatus.permissions.can_review ? ' · Review' : ''}{govStatus.permissions.can_manage_queues ? ' · Manage Queues' : ''} · Self-Approval: {govStatus.permissions.can_self_approve ? 'Allowed (Owner)' : 'Blocked'}
              </span>
            </div>
            <div className="flex flex-wrap items-center gap-3 text-xs text-slate-600">
              <span>Pending: <strong>{govStatus.pending_review_count}</strong></span>
              <span>My Submissions: <strong>{govStatus.my_submissions_count}</strong></span>
              <span>My Corrections: <strong>{govStatus.my_correction_requests_count}</strong></span>
              {!govStatus.mfa_enabled && !mfaEnrollData && (
                <button
                  type="button"
                  onClick={async () => {
                    try {
                      const d = await authApi.enrollMfa();
                      setMfaEnrollData(d);
                    } catch (err) {
                      setError(normalizeApiError(err).message);
                    }
                  }}
                  className="rounded-lg border border-emerald-300 bg-emerald-50 px-2.5 py-1 font-semibold text-emerald-800 hover:bg-emerald-100"
                >
                  Enroll TOTP MFA
                </button>
              )}
            </div>
          </div>
          {mfaEnrollData && (
            <div className="mt-3 flex flex-wrap items-center gap-2 rounded-lg border border-slate-200 bg-slate-50 p-3 text-xs">
              <span className="font-mono text-slate-800">Secret: {mfaEnrollData.secret}</span>
              <input
                type="text"
                maxLength={6}
                value={mfaCodeInput}
                onChange={(e) => setMfaCodeInput(e.target.value)}
                placeholder="Enter 6-digit code"
                className="w-36 rounded border border-slate-300 px-2 py-1 text-xs"
              />
              <button
                type="button"
                onClick={async () => {
                  try {
                    await authApi.verifyMfa(mfaCodeInput.trim());
                    setMfaEnrollData(null);
                    setMfaCodeInput('');
                    setActionMsg('TOTP MFA enabled on your account.');
                    await loadHeader();
                  } catch (err) {
                    setError(normalizeApiError(err).message);
                  }
                }}
                className="rounded bg-emerald-700 px-3 py-1 font-semibold text-white hover:bg-emerald-800"
              >
                Verify & Enable MFA
              </button>
            </div>
          )}
        </div>
      )}

      {/* Summary KPI Cards */}
      {summary && (
        <div className="mb-6 grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-6">
          <div className="rounded-lg border border-slate-200 bg-white p-3">
            <div className="flex items-center gap-1.5 text-xs text-slate-500"><Building2 className="h-3.5 w-3.5" /> Institutions</div>
            <div className="mt-1 text-lg font-bold text-slate-900">{summary.institutions_total}</div>
            <div className="text-[11px] text-amber-700">{summary.institutions_flagged} flagged · {summary.institutions_published} pub</div>
          </div>
          <div className="rounded-lg border border-slate-200 bg-white p-3">
            <div className="flex items-center gap-1.5 text-xs text-slate-500"><MapPin className="h-3.5 w-3.5" /> Campuses</div>
            <div className="mt-1 text-lg font-bold text-slate-900">{summary.campuses_total}</div>
            <div className="text-[11px] text-amber-700">{summary.campuses_unverified_main} unverified main</div>
          </div>
          <div className="rounded-lg border border-slate-200 bg-white p-3">
            <div className="flex items-center gap-1.5 text-xs text-slate-500"><GraduationCap className="h-3.5 w-3.5" /> Programs</div>
            <div className="mt-1 text-lg font-bold text-slate-900">{summary.programs_db_total} DB</div>
            <div className="text-[11px] text-emerald-700">+{summary.reconciled_stage19_programs} Stage 19 · {summary.potential_duplicate_groups} dup grps</div>
          </div>
          <div className="rounded-lg border border-slate-200 bg-white p-3">
            <div className="flex items-center gap-1.5 text-xs text-slate-500"><FileCheck2 className="h-3.5 w-3.5" /> Eligibility</div>
            <div className="mt-1 text-lg font-bold text-slate-900">{summary.eligibility_rules_total}</div>
            <div className="text-[11px] text-red-700">{summary.eligibility_null_structured} NULL structured</div>
          </div>
          <div className="rounded-lg border border-slate-200 bg-white p-3">
            <div className="flex items-center gap-1.5 text-xs text-slate-500"><Wallet className="h-3.5 w-3.5" /> Admissions / Fees</div>
            <div className="mt-1 text-lg font-bold text-slate-900">{summary.admissions_total} / {summary.fee_schedules_total}</div>
            <div className="text-[11px] text-slate-600">{summary.scholarships_total} scholarships</div>
          </div>
          <div className="rounded-lg border border-slate-200 bg-white p-3">
            <div className="flex items-center gap-1.5 text-xs text-slate-500"><ShieldAlert className="h-3.5 w-3.5" /> Unresolved Queue</div>
            <div className="mt-1 text-lg font-bold text-slate-900">{summary.unresolved_followup_total}</div>
            <div className="text-[11px] text-slate-600">{summary.offerings_unresolved_campus} unresolved offerings</div>
          </div>
        </div>
      )}

      {/* Queue Tabs */}
      <div className="mb-4 flex flex-wrap gap-1.5 border-b border-slate-200 pb-2">
        {TABS.map((t) => (
          <button
            key={t.key}
            type="button"
            onClick={() => {
              setActiveTab(t.key);
              setFilterVal('');
              setSelectedProposal(null);
            }}
            className={`rounded-lg px-3 py-1.5 text-xs font-semibold transition ${
              activeTab === t.key
                ? 'bg-emerald-700 text-white'
                : 'bg-slate-100 text-slate-700 hover:bg-slate-200'
            }`}
          >
            {t.label}
          </button>
        ))}
      </div>

      {/* Filter & Search Toolbar */}
      <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
        <div className="flex flex-wrap items-center gap-2">
          <div className="relative">
            <Search className="pointer-events-none absolute left-2.5 top-2.5 h-4 w-4 text-slate-400" />
            <input
              type="search"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search institution or program..."
              className="w-64 rounded-lg border border-slate-300 py-1.5 pl-8 pr-3 text-sm focus:border-emerald-600 focus:outline-none"
            />
          </div>

          {activeTab === 'proposals' && (
            <select
              aria-label="Filter proposals by state"
              value={filterVal}
              onChange={(e) => setFilterVal(e.target.value)}
              className="rounded-lg border border-slate-300 px-2.5 py-1.5 text-sm"
            >
              <option value="">All States</option>
              <option value="submitted">Submitted</option>
              <option value="in_review">Accepted (In Review)</option>
              <option value="correction_requested">Correction Requested</option>
              <option value="approved">Approved</option>
              <option value="rejected">Rejected</option>
            </select>
          )}
          {activeTab === 'institutions' && (
            <select aria-label="Filter institutions" value={filterVal} onChange={(e) => setFilterVal(e.target.value)} className="rounded-lg border border-slate-300 px-2.5 py-1.5 text-sm">
              <option value="">All States</option>
              <option value="flagged">Flagged (Pending / Review / Suspended)</option>
              <option value="draft">Draft</option>
            </select>
          )}
          {activeTab === 'campuses' && (
            <select aria-label="Filter campuses" value={filterVal} onChange={(e) => setFilterVal(e.target.value)} className="rounded-lg border border-slate-300 px-2.5 py-1.5 text-sm">
              <option value="">All Campuses</option>
              <option value="unverified_main">Unverified Main Campuses</option>
              <option value="recognized">HEC Recognized</option>
              <option value="restricted">Restricted</option>
            </select>
          )}
          {activeTab === 'eligibility' && (
            <select aria-label="Filter eligibility" value={filterVal} onChange={(e) => setFilterVal(e.target.value)} className="rounded-lg border border-slate-300 px-2.5 py-1.5 text-sm">
              <option value="">All Rules</option>
              <option value="null">NULL Structured Criteria</option>
              <option value="populated">Populated Structured Criteria</option>
            </select>
          )}
          {activeTab === 'admissions_fees' && (
            <select aria-label="Category" value={admCategory} onChange={(e) => setAdmCategory(e.target.value as 'admissions' | 'fees' | 'scholarships')} className="rounded-lg border border-slate-300 px-2.5 py-1.5 text-sm">
              <option value="admissions">Admission Cycles</option>
              <option value="fees">Fee Schedules</option>
              <option value="scholarships">Scholarships</option>
            </select>
          )}
          {activeTab === 'unresolved' && (
            <select aria-label="Filter unresolved" value={filterVal} onChange={(e) => setFilterVal(e.target.value)} className="rounded-lg border border-slate-300 px-2.5 py-1.5 text-sm">
              <option value="">All Unresolved</option>
              <option value="SOURCE_UNAVAILABLE">SOURCE_UNAVAILABLE</option>
              <option value="NEEDS_MANUAL_VERIFICATION">NEEDS_MANUAL_VERIFICATION</option>
            </select>
          )}
        </div>

        {activeTab === 'proposals' && (
          <button
            type="button"
            onClick={() => setShowNewForm((s) => !s)}
            className="inline-flex items-center gap-1.5 rounded-lg bg-emerald-700 px-3 py-1.5 text-xs font-semibold text-white hover:bg-emerald-800"
          >
            <ClipboardList className="h-3.5 w-3.5" />
            {showNewForm ? 'Close Form' : 'Submit Research Proposal'}
          </button>
        )}
      </div>

      {error && (
        <div role="alert" className="mb-4 rounded-lg border border-red-200 bg-red-50 px-4 py-2.5 text-xs text-red-800">
          {error}
        </div>
      )}
      {actionMsg && (
        <div className="mb-4 rounded-lg border border-emerald-200 bg-emerald-50 px-4 py-2.5 text-xs text-emerald-800">
          {actionMsg}
        </div>
      )}

      {/* New Proposal Submission Form */}
      {showNewForm && activeTab === 'proposals' && (
        <div className="mb-6 rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
          <h2 className="mb-3 text-sm font-bold text-slate-900">Submit Evidence-Backed Proposal</h2>
          <div className="grid gap-3 sm:grid-cols-2">
            <select value={newQueue} onChange={(e) => setNewQueue(e.target.value)} className="rounded-lg border border-slate-300 px-3 py-1.5 text-sm">
              <option value="institution_identity">Institution Identity</option>
              <option value="campus">Campus Review</option>
              <option value="program">Program & Duplicates</option>
              <option value="eligibility">Eligibility Criteria</option>
              <option value="admissions_fees_scholarships">Admissions, Fees & Scholarships</option>
              <option value="unresolved_followup">Unresolved Follow-Up</option>
            </select>
            <input value={newSession} onChange={(e) => setNewSession(e.target.value)} placeholder="Academic Session (e.g. 2026-27)" className="rounded-lg border border-slate-300 px-3 py-1.5 text-sm" />
            <input value={newInstName} onChange={(e) => setNewInstName(e.target.value)} placeholder="Official Institution Name" className="rounded-lg border border-slate-300 px-3 py-1.5 text-sm" />
            <input value={newTitle} onChange={(e) => setNewTitle(e.target.value)} placeholder="Proposal Title" className="rounded-lg border border-slate-300 px-3 py-1.5 text-sm" />
            <input value={newSourceUrl} onChange={(e) => setNewSourceUrl(e.target.value)} placeholder="Official Source URL (https://...)" className="sm:col-span-2 rounded-lg border border-slate-300 px-3 py-1.5 text-sm" />
            <textarea rows={3} value={newPrevJson} onChange={(e) => setNewPrevJson(e.target.value)} placeholder="Previous JSON" className="rounded-lg border border-slate-300 p-2 font-mono text-xs" />
            <textarea rows={3} value={newPropJson} onChange={(e) => setNewPropJson(e.target.value)} placeholder="Proposed JSON" className="rounded-lg border border-slate-300 p-2 font-mono text-xs" />
          </div>
          <div className="mt-3 flex justify-end">
            <button type="button" onClick={handleProposalSubmit} className="rounded-lg bg-emerald-700 px-4 py-1.5 text-xs font-semibold text-white hover:bg-emerald-800">
              Submit Proposal
            </button>
          </div>
        </div>
      )}

      {/* Main Content Area */}
      {loading ? (
        <div className="rounded-xl border border-slate-200 bg-white p-8 text-center text-sm text-slate-500">Loading queue data...</div>
      ) : activeTab === 'proposals' ? (
        <div className="grid gap-4 lg:grid-cols-12">
          <div className="space-y-2 lg:col-span-6">
            {proposals.length === 0 ? (
              <div className="rounded-xl border border-slate-200 bg-white p-6 text-center text-sm text-slate-500">
                No proposals in queue yet. Submit a proposal or review database queues across the tabs above.
              </div>
            ) : (
              proposals.map((p) => (
                <button
                  key={p.proposal_id}
                  type="button"
                  onClick={() => {
                    setSelectedProposal(p);
                    setResubmitJson(JSON.stringify(p.proposed_value, null, 2));
                  }}
                  className={`w-full rounded-xl border p-3.5 text-left transition ${
                    selectedProposal?.proposal_id === p.proposal_id
                      ? 'border-emerald-600 bg-emerald-50/40'
                      : 'border-slate-200 bg-white hover:border-slate-300'
                  }`}
                >
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-xs font-semibold uppercase tracking-wide text-emerald-700">{p.queue_type}</span>
                    <span className="rounded-full bg-slate-100 px-2 py-0.5 text-[11px] font-semibold text-slate-700">{p.proposal_state}</span>
                  </div>
                  <div className="mt-1 font-semibold text-slate-900">{p.title}</div>
                  <div className="text-xs text-slate-600">{p.institution_name} · {p.evidence_status}</div>
                </button>
              ))
            )}
          </div>

          {/* Proposal Detail, Before/After Diff & Two-Person Controls */}
          <div className="lg:col-span-6">
            {selectedProposal ? (
              <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
                <div className="mb-2 flex items-center justify-between">
                  <h3 className="font-bold text-slate-900">{selectedProposal.title}</h3>
                  <span className="rounded-full bg-emerald-100 px-2.5 py-0.5 text-xs font-semibold text-emerald-800">
                    {selectedProposal.proposal_state}
                  </span>
                </div>
                <p className="mb-2 text-xs text-slate-600">
                  {selectedProposal.institution_name} · Session: {selectedProposal.academic_session || 'N/A'}
                </p>
                <a
                  href={selectedProposal.source_url}
                  target="_blank"
                  rel="noreferrer"
                  className="mb-3 inline-flex items-center gap-1 text-xs font-medium text-emerald-700 hover:underline"
                >
                  Official Source Evidence <ExternalLink className="h-3 w-3" />
                </a>

                <div className="mb-4 grid gap-2 sm:grid-cols-2">
                  <div className="rounded-lg border border-slate-200 bg-slate-50 p-2.5">
                    <div className="mb-1 text-[11px] font-semibold text-slate-500">BEFORE (Current)</div>
                    <pre className="overflow-x-auto text-[11px] text-slate-700">
                      {JSON.stringify(selectedProposal.previous_value ?? {}, null, 2)}
                    </pre>
                  </div>
                  <div className="rounded-lg border border-emerald-200 bg-emerald-50/40 p-2.5">
                    <div className="mb-1 text-[11px] font-semibold text-emerald-700">AFTER (Proposed)</div>
                    <pre className="overflow-x-auto text-[11px] text-slate-900">
                      {JSON.stringify(selectedProposal.proposed_value, null, 2)}
                    </pre>
                  </div>
                </div>

                {selectedProposal.proposal_state === 'correction_requested' && (
                  <div className="mb-3">
                    <label className="mb-1 block text-[11px] font-semibold text-amber-900">
                      Corrected Proposed JSON (for Researcher Resubmission)
                    </label>
                    <textarea
                      rows={3}
                      value={resubmitJson}
                      onChange={(e) => setResubmitJson(e.target.value)}
                      className="w-full rounded-lg border border-amber-300 bg-amber-50/40 p-2 font-mono text-xs"
                    />
                  </div>
                )}

                <textarea
                  rows={2}
                  value={decisionReason}
                  onChange={(e) => setDecisionReason(e.target.value)}
                  placeholder="Reviewer / Approver decision reason (required for audit trail)..."
                  className="mb-3 w-full rounded-lg border border-slate-300 p-2 text-xs"
                />

                <div className="flex flex-wrap gap-2">
                  <button type="button" onClick={() => handleReviewDecision('accept')} className="rounded-lg bg-slate-800 px-3 py-1.5 text-xs font-semibold text-white hover:bg-slate-900">
                    Accept for Approval
                  </button>
                  <button type="button" onClick={() => handleReviewDecision('request_correction')} className="rounded-lg border border-amber-300 bg-amber-50 px-3 py-1.5 text-xs font-semibold text-amber-900 hover:bg-amber-100">
                    Request Correction
                  </button>
                  <button type="button" onClick={() => handleReviewDecision('reject')} className="rounded-lg border border-red-300 bg-red-50 px-3 py-1.5 text-xs font-semibold text-red-800 hover:bg-red-100">
                    Reject
                  </button>
                  {selectedProposal.proposal_state === 'in_review' && (
                    user &&
                    !govStatus?.permissions.can_self_approve &&
                    (selectedProposal.submitted_by === user.user_id || selectedProposal.reviewed_by === user.user_id) ? (
                      <span className="inline-flex items-center gap-1 rounded-lg border border-amber-300 bg-amber-50 px-3 py-1.5 text-xs font-semibold text-amber-900">
                        Separate Approver Required (You submitted or reviewed this proposal)
                      </span>
                    ) : (
                      <button type="button" onClick={handleFinalApprove} className="inline-flex items-center gap-1 rounded-lg bg-emerald-700 px-3 py-1.5 text-xs font-semibold text-white hover:bg-emerald-800">
                        <CheckCircle2 className="h-3.5 w-3.5" /> {govStatus?.permissions.can_self_approve ? 'Final Approve (Single-Owner)' : 'Final Approve (2-Person)'}
                      </button>
                    )
                  )}
                  {selectedProposal.proposal_state === 'correction_requested' && (
                    <button type="button" onClick={handleResubmit} className="inline-flex items-center gap-1 rounded-lg bg-amber-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-amber-700">
                      Resubmit Correction
                    </button>
                  )}
                </div>
              </div>
            ) : (
              <div className="rounded-xl border border-dashed border-slate-300 bg-slate-50 p-6 text-center text-xs text-slate-500">
                Select a proposal to inspect source evidence, before/after comparison, and reviewer actions.
              </div>
            )}
          </div>
        </div>
      ) : activeTab === 'audit' ? (
        <div className="overflow-x-auto rounded-xl border border-slate-200 bg-white">
          <table className="min-w-full divide-y divide-slate-200 text-xs">
            <thead className="bg-slate-50 text-left font-semibold text-slate-600">
              <tr>
                <th className="px-3 py-2">Timestamp</th>
                <th className="px-3 py-2">Actor Role</th>
                <th className="px-3 py-2">Action</th>
                <th className="px-3 py-2">Entity</th>
                <th className="px-3 py-2">Details</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {(auditHistory?.items || []).map((ev) => (
                <tr key={ev.event_id}>
                  <td className="whitespace-nowrap px-3 py-2 text-slate-600">{new Date(ev.created_at).toLocaleString()}</td>
                  <td className="px-3 py-2 font-medium text-slate-800">{ev.actor_role || 'system'}</td>
                  <td className="px-3 py-2"><span className="inline-flex items-center gap-1 rounded bg-slate-100 px-2 py-0.5 font-semibold"><History className="h-3 w-3" /> {ev.action}</span></td>
                  <td className="px-3 py-2 text-slate-600">{ev.entity_type}</td>
                  <td className="px-3 py-2 font-mono text-[11px] text-slate-600">{JSON.stringify(ev.metadata || {})}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : (
        <div className="overflow-x-auto rounded-xl border border-slate-200 bg-white">
          <div className="border-b border-slate-200 bg-slate-50 px-4 py-2 text-xs font-medium text-slate-600">
            Showing {(queuePage?.items || []).length} of {queuePage?.total ?? 0} records
          </div>
          <div className="divide-y divide-slate-100">
            {(queuePage?.items || []).map((row, idx) => (
              <div key={String(row.id || row.directory_index || idx)} className="flex flex-wrap items-center justify-between gap-2 px-4 py-3 text-xs">
                <div className="min-w-0 flex-1">
                  <div className="font-semibold text-slate-900">
                    {String(row.canonical_name || row.official_title || row.campus_name || row.institution_name || row.title || 'Record')}
                  </div>
                  <div className="mt-0.5 truncate text-slate-600">
                    {String(
                      row.raw_rule_text ||
                        row.institution_name ||
                        row.notes ||
                        row.configured_url ||
                        row.official_website_url ||
                        row.academic_session ||
                        '',
                    )}
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  {row.status === 'SOURCE_UNAVAILABLE' && (
                    <span className="inline-flex items-center gap-1 rounded-full bg-red-100 px-2 py-0.5 text-[11px] font-semibold text-red-800">
                      <AlertTriangle className="h-3 w-3" /> SOURCE_UNAVAILABLE
                    </span>
                  )}
                  <span className="rounded-full bg-slate-100 px-2.5 py-0.5 text-[11px] font-semibold text-slate-700">
                    {String(row.publication_state || row.hec_recognition_status || row.status || row.level || 'draft')}
                  </span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

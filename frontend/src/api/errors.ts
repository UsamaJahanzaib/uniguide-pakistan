import axios from 'axios';
import type { ApiErrorEnvelope } from '@/types/api';

export class NormalizedApiError extends Error {
  readonly code: string;
  readonly status: number;
  readonly requestId: string | null;
  readonly retryAfterSeconds: number | null;
  readonly details: unknown[];

  constructor(params: {
    code: string;
    message: string;
    status: number;
    requestId?: string | null;
    retryAfterSeconds?: number | null;
    details?: unknown[];
  }) {
    super(params.message);
    this.name = 'NormalizedApiError';
    this.code = params.code;
    this.status = params.status;
    this.requestId = params.requestId ?? null;
    this.retryAfterSeconds = params.retryAfterSeconds ?? null;
    this.details = params.details ?? [];
  }
}

export function normalizeApiError(err: unknown): NormalizedApiError {
  if (err instanceof NormalizedApiError) return err;

  if (axios.isAxiosError(err)) {
    const status = err.response?.status ?? 0;
    const retryHeader = err.response?.headers?.['retry-after'];
    const retryAfter = retryHeader ? Number.parseInt(String(retryHeader), 10) : null;
    const data = err.response?.data as Partial<ApiErrorEnvelope> | undefined;

    if (data?.error) {
      return new NormalizedApiError({
        code: data.error.code || `HTTP_${status}`,
        message: data.error.message || err.message,
        status,
        requestId: data.error.request_id ?? null,
        retryAfterSeconds: Number.isFinite(retryAfter) ? retryAfter : null,
        details: Array.isArray(data.error.details) ? data.error.details : [],
      });
    }

    return new NormalizedApiError({
      code: status ? `HTTP_${status}` : 'NETWORK_ERROR',
      message: status ? `Request failed with status ${status}` : 'Unable to reach UniGuide API.',
      status,
      retryAfterSeconds: Number.isFinite(retryAfter) ? retryAfter : null,
    });
  }

  return new NormalizedApiError({
    code: 'UNKNOWN_ERROR',
    message: err instanceof Error ? err.message : 'An unexpected error occurred.',
    status: 0,
  });
}

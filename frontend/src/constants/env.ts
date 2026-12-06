export interface RawFrontendEnv {
  VITE_API_BASE_URL?: string;
  VITE_APP_ENV?: string;
  VITE_USE_SYNTHETIC_DEV_DATA?: string;
  VITE_ENABLE_PREVIEW_MODE?: string;
  PROD?: boolean;
}

const LOCALHOST_HOSTNAMES = new Set(['localhost', '127.0.0.1', '::1', '[::1]', '0.0.0.0']);
const DEFAULT_DEV_API_BASE_URL = 'http://127.0.0.1:8000/api/v1';

export function resolveEnv(raw: RawFrontendEnv = {}) {
  const appEnv = (raw.VITE_APP_ENV ?? (raw.PROD ? 'production' : 'development')).trim() || 'development';
  const isProduction = appEnv === 'production' || raw.PROD === true;
  const rawBaseUrl = raw.VITE_API_BASE_URL?.trim();
  const useSyntheticDevData = raw.VITE_USE_SYNTHETIC_DEV_DATA === 'true';
  const enablePreviewMode = raw.VITE_ENABLE_PREVIEW_MODE === 'true';

  if (isProduction) {
    if (!rawBaseUrl) {
      throw new Error('Configuration error: VITE_API_BASE_URL must be explicitly set in production.');
    }
    let parsedUrl: URL;
    try {
      parsedUrl = new URL(rawBaseUrl);
    } catch {
      throw new Error(`Configuration error: VITE_API_BASE_URL is not a valid URL (${rawBaseUrl}).`);
    }
    if (LOCALHOST_HOSTNAMES.has(parsedUrl.hostname.toLowerCase())) {
      throw new Error(`Configuration error: VITE_API_BASE_URL cannot target localhost in production (${rawBaseUrl}).`);
    }
    if (useSyntheticDevData) {
      throw new Error('Configuration error: VITE_USE_SYNTHETIC_DEV_DATA cannot be enabled in production.');
    }
    if (enablePreviewMode) {
      throw new Error('Configuration error: VITE_ENABLE_PREVIEW_MODE cannot be enabled in production.');
    }
  }

  const effectiveBaseUrl = rawBaseUrl || DEFAULT_DEV_API_BASE_URL;

  return {
    API_BASE_URL: effectiveBaseUrl.replace(/\/+$/, ''),
    APP_ENV: appEnv,
    USE_SYNTHETIC_DEV_DATA: useSyntheticDevData,
    ENABLE_PREVIEW_MODE: enablePreviewMode,
  } as const;
}

export const ENV = resolveEnv(import.meta.env ?? {});

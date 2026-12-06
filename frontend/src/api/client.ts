import axios, { type AxiosRequestConfig } from 'axios';
import { ENV } from '@/constants/env';
import type { TokenPairResponse } from '@/types/api';
import { normalizeApiError } from './errors';
import { tokenStorage } from './tokenStorage';

export const apiClient = axios.create({
  baseURL: ENV.API_BASE_URL,
  timeout: 15_000,
  headers: {
    'Content-Type': 'application/json',
  },
});

let refreshPromise: Promise<string | null> | null = null;

export function isRefreshExcludedUrl(url?: string): boolean {
  if (!url) return false;
  return url.includes('/auth/refresh') || url.includes('/auth/login');
}

async function performRefresh(): Promise<string | null> {
  const refreshToken = tokenStorage.getRefreshToken();
  if (!refreshToken) return null;

  try {
    const resp = await axios.post<TokenPairResponse>(
      `${ENV.API_BASE_URL}/auth/refresh`,
      { refresh_token: refreshToken },
      { headers: { 'Content-Type': 'application/json' }, timeout: 10_000 },
    );
    tokenStorage.setTokens(resp.data.access_token, resp.data.refresh_token);
    return resp.data.access_token;
  } catch {
    tokenStorage.clear();
    return null;
  }
}

export function refreshAccessToken(): Promise<string | null> {
  if (!refreshPromise) {
    refreshPromise = performRefresh().finally(() => {
      refreshPromise = null;
    });
  }
  return refreshPromise;
}

apiClient.interceptors.request.use((config) => {
  const token = tokenStorage.getAccessToken();
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

apiClient.interceptors.response.use(
  (response) => response,
  async (error) => {
    const original = error.config as (AxiosRequestConfig & { _retried?: boolean }) | undefined;
    if (error.response?.status === 401 && original && !original._retried && !isRefreshExcludedUrl(original.url)) {
      original._retried = true;
      const nextToken = await refreshAccessToken();
      if (nextToken) {
        original.headers = { ...original.headers, Authorization: `Bearer ${nextToken}` };
        if (original.url?.includes('/auth/logout')) {
          const rotatedRefreshToken = tokenStorage.getRefreshToken();
          if (rotatedRefreshToken) {
            original.data = JSON.stringify({ refresh_token: rotatedRefreshToken });
          }
        }
        return apiClient(original);
      }
    }
    return Promise.reject(normalizeApiError(error));
  },
);

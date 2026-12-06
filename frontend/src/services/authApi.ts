import { apiClient, refreshAccessToken } from '@/api/client';
import { normalizeApiError } from '@/api/errors';
import { tokenStorage } from '@/api/tokenStorage';
import type { LoginFormValues } from '@/schemas/auth';
import type { TokenPairResponse, UserSummary } from '@/types/api';

export const authApi = {
  async login(payload: LoginFormValues): Promise<TokenPairResponse> {
    const { data } = await apiClient.post<TokenPairResponse>('/auth/login', payload);
    tokenStorage.setTokens(data.access_token, data.refresh_token);
    return data;
  },
  async me(): Promise<UserSummary> {
    const { data } = await apiClient.get<UserSummary>('/auth/me');
    return data;
  },
  async enrollMfa(): Promise<{ secret: string; provisioning_uri: string }> {
    const { data } = await apiClient.post<{ secret: string; provisioning_uri: string }>('/auth/mfa/enroll');
    return data;
  },
  async verifyMfa(totpCode: string): Promise<{ mfa_enabled: boolean }> {
    const { data } = await apiClient.post<{ mfa_enabled: boolean }>('/auth/mfa/verify', { totp_code: totpCode });
    return data;
  },
  async logout(): Promise<void> {
    try {
      if (!tokenStorage.getAccessToken() && tokenStorage.getRefreshToken()) {
        await refreshAccessToken();
      }
      const currentRefreshToken = tokenStorage.getRefreshToken();
      if (currentRefreshToken && tokenStorage.getAccessToken()) {
        await apiClient.post('/auth/logout', { refresh_token: currentRefreshToken });
      }
    } catch (err) {
      const normalized = normalizeApiError(err);
      if (normalized.status !== 401) {
        throw normalized;
      }
    } finally {
      tokenStorage.clear();
    }
  },
};

const REFRESH_KEY = 'uniguide_refresh_token';

let inMemoryAccessToken: string | null = null;

export const tokenStorage = {
  getAccessToken(): string | null {
    return inMemoryAccessToken;
  },
  setTokens(accessToken: string, refreshToken: string): void {
    inMemoryAccessToken = accessToken;
    try {
      sessionStorage.setItem(REFRESH_KEY, refreshToken);
    } catch {
      // Ignore storage errors in restricted contexts
    }
  },
  getRefreshToken(): string | null {
    try {
      return sessionStorage.getItem(REFRESH_KEY);
    } catch {
      return null;
    }
  },
  clear(): void {
    inMemoryAccessToken = null;
    try {
      sessionStorage.removeItem(REFRESH_KEY);
    } catch {
      // Ignore storage errors
    }
  },
};

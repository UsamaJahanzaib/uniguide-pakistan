import { createContext } from 'react';
import type { LoginFormValues } from '@/schemas/auth';
import type { UserSummary } from '@/types/api';

export interface AuthContextValue {
  user: UserSummary | null;
  isLoading: boolean;
  login: (values: LoginFormValues) => Promise<void>;
  logout: () => Promise<void>;
}

export const AuthContext = createContext<AuthContextValue | null>(null);

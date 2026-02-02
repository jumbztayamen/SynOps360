'use client';

import * as React from 'react';
import { useRouter } from 'next/navigation';
import {
  User,
  getStoredUser,
  getCurrentUser,
  login as loginApi,
  logout as logoutApi,
  quickLogin as quickLoginApi,
  LoginCredentials,
} from '@/lib/auth';

interface AuthContextType {
  user: User | null;
  isLoading: boolean;
  isAuthenticated: boolean;
  login: (credentials: LoginCredentials) => Promise<void>;
  logout: () => Promise<void>;
  quickLogin: (email: string) => Promise<void>;
  refreshUser: () => Promise<void>;
}

const AuthContext = React.createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = React.useState<User | null>(null);
  const [isLoading, setIsLoading] = React.useState(true);
  const router = useRouter();

  // Initialize auth state from storage
  React.useEffect(() => {
    const initAuth = async () => {
      try {
        const storedUser = getStoredUser();
        if (storedUser) {
          // Verify the token is still valid
          const currentUser = await getCurrentUser();
          setUser(currentUser);
        }
      } catch {
        // Token is invalid, clear it
        setUser(null);
      } finally {
        setIsLoading(false);
      }
    };

    initAuth();
  }, []);

  const login = React.useCallback(async (credentials: LoginCredentials) => {
    setIsLoading(true);
    try {
      const response = await loginApi(credentials);
      setUser(response.user);
      router.push('/dashboard');
    } finally {
      setIsLoading(false);
    }
  }, [router]);

  const logout = React.useCallback(async () => {
    setIsLoading(true);
    try {
      await logoutApi();
      setUser(null);
      router.push('/login');
    } finally {
      setIsLoading(false);
    }
  }, [router]);

  const quickLogin = React.useCallback(async (email: string) => {
    setIsLoading(true);
    try {
      const response = await quickLoginApi(email);
      setUser(response.user);
      router.push('/dashboard');
    } finally {
      setIsLoading(false);
    }
  }, [router]);

  const refreshUser = React.useCallback(async () => {
    try {
      const currentUser = await getCurrentUser();
      setUser(currentUser);
    } catch {
      setUser(null);
    }
  }, []);

  const value = React.useMemo(
    () => ({
      user,
      isLoading,
      isAuthenticated: !!user,
      login,
      logout,
      quickLogin,
      refreshUser,
    }),
    [user, isLoading, login, logout, quickLogin, refreshUser]
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = React.useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}

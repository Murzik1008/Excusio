import React, { createContext, useContext, useState } from 'react';

interface AuthState {
  token: string | null;
  role: 'student' | 'head' | null;
  name: string | null;
}

interface AuthContextValue extends AuthState {
  login: (token: string, role: 'student' | 'head', name: string) => void;
  logout: () => void;
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

function decodeJwtPayload(token: string): any {
  try {
    const base64Url = token.split('.')[1];
    const base64 = base64Url.replace(/-/g, '+').replace(/_/g, '/');
    return JSON.parse(decodeURIComponent(escape(window.atob(base64))));
  } catch {
    return null;
  }
}

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [state, setState] = useState<AuthState>(() => {
    const token = localStorage.getItem('token');
    if (!token) return { token: null, role: null, name: null };
    const payload = decodeJwtPayload(token);
    const role = payload?.role === 'student' ? 'student' : 'head';
    return { token, role, name: payload?.name || payload?.sub || null };
  });

  const login = (token: string, role: 'student' | 'head', name: string) => {
    localStorage.setItem('token', token);
    setState({ token, role, name });
  };

  const logout = () => {
    localStorage.removeItem('token');
    setState({ token: null, role: null, name: null });
  };

  return (
    <AuthContext.Provider value={{ ...state, login, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be used within AuthProvider');
  return ctx;
}

import { useState } from "react";
import { login, register } from "../api/auth";
import { tokenStorage, logout as doLogout } from "../utils/tokens";
import type { RegisterPayload } from "../types/auth";

export function useAuth() {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const doLogin = async (username: string, password: string) => {
    setLoading(true);
    setError(null);
    try {
      await login({ username, password });
    } catch (e: any) {
      setError(e?.response?.data?.detail ?? "Login failed");
      throw e;
    } finally {
      setLoading(false);
    }
  };

  const doRegister = async (payload: RegisterPayload) => {
    setLoading(true);
    setError(null);
    try {
      await register(payload);
    } catch (e: any) {
      setError(e?.response?.data?.detail ?? "Register failed");
      throw e;
    } finally {
      setLoading(false);
    }
  };

  const isAuthed = !!tokenStorage.getAccess();

  const logout = () => {
    doLogout();
  };

  return { doLogin, doRegister, logout, isAuthed, loading, error };
}

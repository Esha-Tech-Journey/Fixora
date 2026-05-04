import api from "./client";
import { apiPath } from "./config";
import { tokenStorage } from "../utils/tokens";
import type { AuthTokens, LoginPayload, RegisterPayload } from "../types/auth";

export async function login(payload: LoginPayload) {
  const { data } = await api.post<AuthTokens>(apiPath("/api/accounts/login/"), payload);
  tokenStorage.setAccess(data.access);
  tokenStorage.setRefresh(data.refresh);
  return data;
}

export async function register(payload: RegisterPayload) {
  // Backend register endpoint returns user info (no tokens), so log in afterward
  await api.post(apiPath("/api/accounts/register/"), payload);
  return login({ username: payload.username, password: payload.password });
}

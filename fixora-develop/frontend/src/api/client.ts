import axios from "axios";
import { tokenStorage, logout } from "../utils/tokens";

function getApiBaseUrl(): string {
  const configuredBaseUrl = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";
  const trimmedBaseUrl = configuredBaseUrl.replace(/\/+$/, "");

  return trimmedBaseUrl;
}

const apiBaseUrl = getApiBaseUrl();

const api = axios.create({
  baseURL: apiBaseUrl,
});

api.interceptors.request.use((config) => {
  const token = tokenStorage.getAccess();
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

let isRefreshing = false;
let refreshPromise: Promise<string | null> | null = null;

async function refreshToken(): Promise<string | null> {
  const refresh = tokenStorage.getRefresh();
  if (!refresh) return null;
  const resp = await axios.post(
    `${apiBaseUrl}/accounts/token/refresh/`,
    { refresh }
  );
  const newAccess = resp.data.access as string;
  tokenStorage.setAccess(newAccess);
  return newAccess;
}

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const original = error.config;
    if (error.response?.status === 401 && !original._retry) {
      original._retry = true;
      try {
        if (!isRefreshing) {
          isRefreshing = true;
          refreshPromise = refreshToken();
        }
        const newAccess = await refreshPromise;
        isRefreshing = false;
        refreshPromise = null;
        if (!newAccess) throw error;
        original.headers.Authorization = `Bearer ${newAccess}`;
        return api(original);
      } catch (refreshErr) {
        isRefreshing = false;
        refreshPromise = null;
        logout();
        return Promise.reject(refreshErr);
      }
    }
    return Promise.reject(error);
  }
);

export default api;

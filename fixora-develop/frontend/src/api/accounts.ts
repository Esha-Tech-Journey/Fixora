import api from "./client";
import type { User } from "../types/user";
import type { UserMini } from "../types/user";

export async function getCurrentUser() {
  const { data } = await api.get<User>("/api/accounts/me/");
  return data;
}

export async function getUsers() {
  const { data } = await api.get<UserMini[]>("/api/accounts/users/");
  return data;
}

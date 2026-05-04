import api from "./client";
import type { Issue } from "../types/issue";

export interface PaginatedResponse<T> {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
}

export type IssueListParams = {
  page?: number;
  page_size?: number;
  status?: string;
  priority?: string;
  assignee?: number;
  reporter?: number;
  q?: string;
  ordering?: string;
};

export async function getIssues(params: IssueListParams = {}) {
  const { data } = await api.get<PaginatedResponse<Issue> | Issue[]>(
    "/api/issues/",
    { params }
  );
  if (Array.isArray(data)) {
    return { results: data, count: data.length, next: null, previous: null };
  }
  return data;
}

export async function getIssueById(issueId: number) {
  const { data } = await api.get<Issue>(`/api/issues/${issueId}/`);
  return data;
}

type IssuePayload = {
  title: string;
  description?: string;
  priority: string;
  status: string;
  tags?: string[];
  due_date?: string | null;
  assignee?: number | null;
};

export async function createIssue(payload: IssuePayload) {
  const { data } = await api.post<Issue>("/api/issues/", payload);
  return data;
}

export async function updateIssue(issueId: number, payload: Partial<IssuePayload>) {
  const { data } = await api.patch<Issue>(`/api/issues/${issueId}/`, payload);
  return data;
}

export async function cancelIssue(issueId: number) {
  const { data } = await api.patch<Issue>(`/api/issues/${issueId}/`, {
    status: "CANCELED",
  });
  return data;
}

export async function assignIssue(issueId: number, assigneeId: number | null) {
  const { data } = await api.patch<Issue>(`/api/issues/${issueId}/`, {
    assignee: assigneeId,
  });
  return data;
}

export async function deleteIssue(issueId: number) {
  await api.delete(`/api/issues/${issueId}/`);
}

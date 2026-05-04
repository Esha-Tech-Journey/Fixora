import api from "./client";
import type { Comment } from "../types/comment";

export async function getComments(issueId: number) {
  const { data } = await api.get<Comment[]>("/api/comments/", {
    params: { issue_id: issueId },
  });
  return data;
}

export async function createComment(issueId: number, text: string) {
  const { data } = await api.post<Comment>("/api/comments/", {
    issue_id: issueId,
    text,
  });
  return data;
}

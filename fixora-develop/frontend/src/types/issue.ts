export type Priority = "HIGH" | "MEDIUM" | "LOW";
export type Status = "TO_DO" | "IN_PROGRESS" | "RESOLVED" | "CANCELED";

import type { UserMini } from "./user";

export interface Issue {
  id: number;
  title: string;
  description: string;
  priority: Priority;
  status: Status;
  tags: string[];
  reporter: UserMini | null;
  assignee: UserMini | null;
  due_date?: string | null;
  created_at: string;
  updated_at: string;
  is_deleted?: boolean;
}

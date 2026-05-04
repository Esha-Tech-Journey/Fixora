import type { Status } from "../types/issue";

const STATUS_LABELS: Record<Status, string> = {
  TO_DO: "To Do",
  IN_PROGRESS: "In Progress",
  RESOLVED: "Resolved",
  CANCELED: "Canceled",
};

export default function StatusPill({ status }: { status: Status }) {
  return <span className={`status-pill status-${status?.toLowerCase()}`}>{STATUS_LABELS[status]}</span>;
}

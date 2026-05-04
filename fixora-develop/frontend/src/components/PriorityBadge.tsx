import type { Priority } from "../types/issue";

const PRIORITY_LABELS: Record<Priority, string> = {
  HIGH: "High",
  MEDIUM: "Medium",
  LOW: "Low",
};

export default function PriorityBadge({ priority }: { priority: Priority }) {
  // Handle undefined priority by defaulting to LOW
  const safePriority = priority || PRIORITY_LABELS.MEDIUM;
  
  return (
    <span className={`priority-badge priority-${safePriority.toLowerCase()}`}>
      {PRIORITY_LABELS[safePriority]}
    </span>
  );
}

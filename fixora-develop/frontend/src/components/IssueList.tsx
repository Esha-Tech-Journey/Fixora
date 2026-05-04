import { useEffect, useRef } from "react";
import { Link } from "react-router-dom";
import type { Issue } from "../types/issue";
import PriorityBadge from "./PriorityBadge";
import StatusPill from "./StatusPill";

function formatDate(value: string) {
  const parsed = new Date(value);
  if (Number.isNaN(parsed.getTime())) return value;
  return parsed.toLocaleDateString();
}

function formatRelative(value: string) {
  const parsed = new Date(value);
  const ms = parsed.getTime();
  if (Number.isNaN(ms)) return value;
  const diff = Date.now() - ms;
  if (diff < 60_000) return "just now";
  const minutes = Math.floor(diff / 60_000);
  if (minutes < 60) return `${minutes}m ago`;
  const hours = Math.floor(minutes / 60);
  if (hours < 24) return `${hours}h ago`;
  const days = Math.floor(hours / 24);
  if (days < 7) return `${days}d ago`;
  const weeks = Math.floor(days / 7);
  if (weeks < 5) return `${weeks}w ago`;
  return formatDate(value);
}

export default function IssueList({
  issues,
  selectedIds,
  onToggle,
  onToggleAll,
}: {
  issues: Issue[];
  selectedIds: number[];
  onToggle: (issueId: number) => void;
  onToggleAll: (checked: boolean) => void;
}) {
  const allSelected = issues.length > 0 && issues.every((issue) => selectedIds.includes(issue.id));
  const someSelected = issues.some((issue) => selectedIds.includes(issue.id));
  const selectAllRef = useRef<HTMLInputElement | null>(null);

  useEffect(() => {
    if (selectAllRef.current) {
      selectAllRef.current.indeterminate = !allSelected && someSelected;
    }
  }, [allSelected, someSelected]);

  return (
    <div className="issue-table">
      <div className="issue-table-header">
        <div className="issue-cell issue-select-cell">
          <input
            ref={selectAllRef}
            type="checkbox"
            aria-label="Select all issues"
            checked={allSelected}
            onChange={(event) => onToggleAll(event.target.checked)}
          />
        </div>
        <div className="issue-cell issue-key-cell">Key</div>
        <div className="issue-cell issue-summary-cell">Summary</div>
        <div className="issue-cell issue-tags-cell">Labels</div>
        <div className="issue-cell issue-status-cell">Status</div>
        <div className="issue-cell issue-priority-cell">Priority</div>
        <div className="issue-cell issue-assignee-cell">Assignee</div>
        <div className="issue-cell issue-updated-cell">Updated</div>
        <div className="issue-cell issue-actions-cell">Actions</div>
      </div>
      <div className="issue-table-body">
        {issues.map((issue) => (
          <div className="issue-row" key={issue.id}>
            <div className="issue-cell issue-select-cell">
              <input
                type="checkbox"
                aria-label={`Select issue ${issue.id}`}
                checked={selectedIds.includes(issue.id)}
                onChange={() => onToggle(issue.id)}
              />
            </div>
            <div className="issue-cell issue-key-cell">
              <Link
                className="issue-key-link"
                to={`/issues/${issue.id}${issue.status === "CANCELED" ? "?include_deleted=true" : ""}`}
              >
                FIX-{issue.id}
              </Link>
            </div>
            <div className="issue-cell issue-summary-cell">
              <Link
                className="issue-title-link"
                to={`/issues/${issue.id}${issue.status === "CANCELED" ? "?include_deleted=true" : ""}`}
              >
                {issue.title}
              </Link>
              <div className="issue-summary-meta">
                <span>{issue.assignee ? issue.assignee.username : "Unassigned"}</span>
                <span>Created {formatDate(issue.created_at)}</span>
              </div>
            </div>
            <div className="issue-cell issue-tags-cell">
              {issue.tags?.length ? (
                <div className="issue-summary-tags">
                  {issue.tags.slice(0, 2).map((tag) => (
                    <span key={tag} className="issue-tag compact">
                      {tag}
                    </span>
                  ))}
                  {issue.tags.length > 2 && (
                    <span className="issue-tag compact">+{issue.tags.length - 2}</span>
                  )}
                </div>
              ) : (
                <span className="issue-tags-empty">—</span>
              )}
            </div>
            <div className="issue-cell issue-status-cell">
              <StatusPill status={issue.status} />
            </div>
            <div className="issue-cell issue-priority-cell">
              <PriorityBadge priority={issue.priority} />
            </div>
            <div className="issue-cell issue-assignee-cell">
              {issue.assignee ? issue.assignee.username : "Unassigned"}
            </div>
            <div className="issue-cell issue-updated-cell">{formatRelative(issue.updated_at)}</div>
            <div className="issue-cell issue-actions-cell">
              <div className="issue-row-actions">
                <Link
                  className="issue-action-link"
                  to={`/issues/${issue.id}${issue.status === "CANCELED" ? "?include_deleted=true" : ""}`}
                >
                  View
                </Link>
                {issue.status !== "CANCELED" && (
                  <Link className="issue-action-link" to={`/issues/${issue.id}/edit`}>
                    Edit
                  </Link>
                )}
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

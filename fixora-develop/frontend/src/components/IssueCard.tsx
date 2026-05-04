import { Link } from "react-router-dom";
import type { Issue } from "../types/issue";
import PriorityBadge from "./PriorityBadge";
import StatusPill from "./StatusPill";

function formatDate(value: string) {
  const parsed = new Date(value);
  if (Number.isNaN(parsed.getTime())) return value;
  return parsed.toLocaleDateString();
}

export default function IssueCard({ issue }: { issue: Issue }) {
  return (
    <article className="issue-card">
      <div className="issue-card-header">
        <div>
          <h3>
            <Link className="issue-title-link" to={`/issues/${issue.id}`}>
              <span className="issue-key">FIX-{issue.id}</span>
              {issue.title}
            </Link>
          </h3>
          <p className="issue-meta">
            Created {formatDate(issue.created_at)}
            {issue.assignee ? ` • Assigned to ${issue.assignee.username}` : " • Unassigned"}
          </p>
        </div>
        <div className="issue-card-badges">
          <PriorityBadge priority={issue.priority} />
          <StatusPill status={issue.status} />
        </div>
      </div>
      {issue.description && <p className="issue-description">{issue.description}</p>}
      {issue.tags?.length ? (
        <div className="issue-tags">
          {issue.tags.map((tag) => (
            <span key={tag} className="issue-tag">
              {tag}
            </span>
          ))}
        </div>
      ) : null}
    </article>
  );
}

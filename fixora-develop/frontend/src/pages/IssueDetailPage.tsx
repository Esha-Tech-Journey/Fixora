import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { assignIssue, cancelIssue, getIssueById, updateIssue } from "../api/issues";
import { getCurrentUser } from "../api/accounts";
import UserMenu from "../components/UserMenu";
import type { UserMini } from "../types/user";
import { createComment, getComments } from "../api/comments";
import CommentForm from "../components/CommentForm";
import CommentsList from "../components/CommentsList";
import PriorityBadge from "../components/PriorityBadge";
import StatusPill from "../components/StatusPill";
import ConfirmDialog from "../components/ConfirmDialog";
import ConfirmNoteDialog from "../components/ConfirmNoteDialog";
import type { Issue } from "../types/issue";
import type { Comment } from "../types/comment";

function formatDate(value?: string | null) {
  if (!value) return "N/A";
  const parsed = new Date(value);
  if (Number.isNaN(parsed.getTime())) return value;
  return parsed.toLocaleDateString();
}

export default function IssueDetailPage() {
  const params = useParams();
  const issueId = Number(params.issueId);
  const [issue, setIssue] = useState<Issue | null>(null);
  const [comments, setComments] = useState<Comment[]>([]);
  const [commentsLoading, setCommentsLoading] = useState(true);
  const [commentError, setCommentError] = useState<string | null>(null);
  const [posting, setPosting] = useState(false);
  const [workflowSaving, setWorkflowSaving] = useState(false);
  const [workflowDialogOpen, setWorkflowDialogOpen] = useState(false);
  const [workflowNote, setWorkflowNote] = useState("");
  const [workflowError, setWorkflowError] = useState<string | null>(null);
  const [assigneeInput, setAssigneeInput] = useState<string>("");
  const [assignSaving, setAssignSaving] = useState(false);
  const [assignDialogOpen, setAssignDialogOpen] = useState(false);
  const [assignNote, setAssignNote] = useState("");
  const [assignError, setAssignError] = useState<string | null>(null);
  const [cancelDialogOpen, setCancelDialogOpen] = useState(false);
  const [cancelSaving, setCancelSaving] = useState(false);
  const [cancelError, setCancelError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [currentUser, setCurrentUser] = useState<UserMini | null>(null);

  useEffect(() => {
    let mounted = true;
    const loadMe = async () => {
      try {
        const me = await getCurrentUser();
        if (mounted) {
          setCurrentUser({
            id: me.id,
            username: me.username,
            email: me.email,
          });
        }
      } catch {
        if (mounted) setCurrentUser(null);
      }
    };
    const load = async () => {
      if (!Number.isFinite(issueId)) {
        setError("Invalid issue id.");
        setLoading(false);
        return;
      }
      setLoading(true);
      setError(null);
      try {
        const data = await getIssueById(issueId);
        if (mounted) {
          setIssue(data);
          setAssigneeInput(data.assignee?.id ? String(data.assignee.id) : "");
        }
      } catch (err: any) {
        if (mounted) {
          setError(err?.response?.data?.error ?? "Failed to load issue.");
        }
      } finally {
        if (mounted) setLoading(false);
      }
    };
    void loadMe();
    void load();
    return () => {
      mounted = false;
    };
  }, [issueId]);

  useEffect(() => {
    let mounted = true;
    const loadComments = async () => {
      if (!Number.isFinite(issueId)) return;
      setCommentsLoading(true);
      setCommentError(null);
      try {
        const data = await getComments(issueId);
        if (mounted) setComments(data);
      } catch (err: any) {
        if (mounted) {
          setCommentError(err?.response?.data?.error ?? "Failed to load comments.");
        }
      } finally {
        if (mounted) setCommentsLoading(false);
      }
    };
    void loadComments();
    return () => {
      mounted = false;
    };
  }, [issueId]);

  const handleCreateComment = async (text: string) => {
    if (!Number.isFinite(issueId)) return;
    setPosting(true);
    setCommentError(null);
    try {
      const created = await createComment(issueId, text);
      setComments((prev) => [...prev, created]);
    } catch (err: any) {
      setCommentError(err?.response?.data?.error ?? "Failed to post comment.");
    } finally {
      setPosting(false);
    }
  };

  const submitNoteIfNeeded = async (note: string) => {
    const trimmed = note.trim();
    if (!trimmed || !Number.isFinite(issueId)) return;
    const created = await createComment(issueId, trimmed);
    setComments((prev) => [...prev, created]);
  };

  return (
    <section className="issue-detail-page">
      <header className="issue-detail-header">
        <div className="issue-detail-left">
          <Link className="issue-back" to="/">
            {"<-"} Back to issues
          </Link>
          {issue && (
            <Link className="issue-edit" to={`/issues/${issue.id}/edit`}>
              Edit issue
            </Link>
          )}
        </div>
        <UserMenu user={currentUser} />
      </header>

      {loading && <p className="issues-state">Loading issue...</p>}
      {error && <p className="issues-state error">{error}</p>}

      {!loading && !error && issue && (
        <div className="issue-detail-card">
          <div className="issue-detail-title">
            <div>
              <h1>{issue.title}</h1>
              <p className="issue-meta">
                Created {formatDate(issue.created_at)} - Updated {formatDate(issue.updated_at)}
              </p>
            </div>
            <div className="issue-card-badges">
              <PriorityBadge priority={issue.priority} />
              <StatusPill status={issue.status} />
            </div>
          </div>

          {issue.description && <p className="issue-description">{issue.description}</p>}

          <div className="issue-workflow">
            <div className="issue-workflow-field">
              <label htmlFor="detail-status">Status</label>
              <select
                id="detail-status"
                className="issue-input"
                value={issue.status}
                onChange={(event) =>
                  setIssue((prev) => (prev ? { ...prev, status: event.target.value as Issue["status"] } : prev))
                }
              >
                <option value="TO_DO">To Do</option>
                <option value="IN_PROGRESS">In Progress</option>
                <option value="RESOLVED">Resolved</option>
                <option value="CANCELED">Canceled</option>
              </select>
            </div>
            <div className="issue-workflow-field">
              <label htmlFor="detail-priority">Priority</label>
              <select
                id="detail-priority"
                className="issue-input"
                value={issue.priority}
                onChange={(event) =>
                  setIssue((prev) =>
                    prev ? { ...prev, priority: event.target.value as Issue["priority"] } : prev
                  )
                }
              >
                <option value="HIGH">High</option>
                <option value="MEDIUM">Medium</option>
                <option value="LOW">Low</option>
              </select>
            </div>
            <button
              className="auth-button issue-action-btn"
              type="button"
              disabled={workflowSaving}
              onClick={() => {
                setWorkflowError(null);
                setWorkflowDialogOpen(true);
              }}
            >
              {workflowSaving ? "Updating..." : "Update workflow"}
            </button>
          </div>

          <div className="issue-assign">
            <div className="issue-workflow-field">
              <label htmlFor="detail-assignee">Assignee ID</label>
              <input
                id="detail-assignee"
                className="issue-input"
                type="number"
                min="1"
                value={assigneeInput}
                onChange={(event) => setAssigneeInput(event.target.value)}
                placeholder="Enter user id"
              />
            </div>
            <button
              className="auth-button issue-action-btn"
              type="button"
              disabled={assignSaving}
              onClick={() => {
                setAssignError(null);
                setAssignDialogOpen(true);
              }}
            >
              {assignSaving ? "Assigning..." : "Update assignee"}
            </button>
          </div>

          <div className="issue-detail-grid">
            <div>
              <h4>Assignee</h4>
              <p>{issue.assignee ? issue.assignee.username : "Unassigned"}</p>
            </div>
            <div>
              <h4>Reporter</h4>
              <p>{issue.reporter ? issue.reporter.username : "Unknown"}</p>
            </div>
            <div>
              <h4>Due date</h4>
              <p>{formatDate(issue.due_date)}</p>
            </div>
          </div>

          {issue.tags?.length ? (
            <div className="issue-tags">
              {issue.tags.map((tag) => (
                <span key={tag} className="issue-tag">
                  {tag}
                </span>
              ))}
            </div>
          ) : null}

          <div className="issue-danger">
            {currentUser &&
            (currentUser.id === issue.reporter?.id || currentUser.id === issue.assignee?.id) ? (
              <button
                className="issue-cancel"
                type="button"
                disabled={cancelSaving || issue.status === "CANCELED"}
                onClick={() => {
                  setCancelError(null);
                  setCancelDialogOpen(true);
                }}
              >
                {issue.status === "CANCELED" ? "Issue canceled" : "Cancel issue"}
              </button>
            ) : (
              <p className="issues-state">Only the reporter or assignee can cancel this issue.</p>
            )}
          </div>
        </div>
      )}

      <ConfirmDialog
        open={cancelDialogOpen}
        title="Cancel issue"
        message="Do you really want to cancel this issue?"
        confirmLabel="Confirm Cancellation"
        loadingLabel="Canceling..."
        cancelLabel="Cancel"
        loading={cancelSaving}
        error={cancelError}
        onCancel={() => {
          if (cancelSaving) return;
          setCancelDialogOpen(false);
        }}
        onConfirm={async () => {
          if (!issue) return;
          setCancelSaving(true);
          setCancelError(null);
          try {
            const updated = await cancelIssue(issue.id);
            setIssue(updated);
            setCancelDialogOpen(false);
          } catch (err: any) {
            setCancelError(err?.response?.data?.error ?? "Failed to cancel issue.");
          } finally {
            setCancelSaving(false);
          }
        }}
      />

      <ConfirmNoteDialog
        open={workflowDialogOpen}
        title="Update workflow"
        message="Do you want to update the workflow?"
        confirmLabel="Confirm Update"
        loadingLabel="Updating..."
        loading={workflowSaving}
        error={workflowError}
        note={workflowNote}
        onNoteChange={setWorkflowNote}
        onCancel={() => {
          if (workflowSaving) return;
          setWorkflowDialogOpen(false);
        }}
        onConfirm={async () => {
          if (!issue) return;
          setWorkflowSaving(true);
          setWorkflowError(null);
          try {
            const updated = await updateIssue(issue.id, {
              status: issue.status,
              priority: issue.priority,
            });
            setIssue(updated);
            try {
              await submitNoteIfNeeded(workflowNote);
              setWorkflowNote("");
              setWorkflowDialogOpen(false);
            } catch (noteErr: any) {
              setWorkflowError(noteErr?.response?.data?.error ?? "Updated, but failed to save note.");
            }
          } catch (err: any) {
            setWorkflowError(err?.response?.data?.error ?? "Failed to update workflow.");
          } finally {
            setWorkflowSaving(false);
          }
        }}
      />

      <ConfirmNoteDialog
        open={assignDialogOpen}
        title="Update assignee"
        message="Do you want to update the assignee?"
        confirmLabel="Confirm Update"
        loadingLabel="Updating..."
        loading={assignSaving}
        error={assignError}
        note={assignNote}
        onNoteChange={setAssignNote}
        onCancel={() => {
          if (assignSaving) return;
          setAssignDialogOpen(false);
        }}
        onConfirm={async () => {
          if (!issue) return;
          setAssignSaving(true);
          setAssignError(null);
          try {
            const updated = await assignIssue(
              issue.id,
              assigneeInput ? Number(assigneeInput) : null
            );
            setIssue(updated);
            try {
              await submitNoteIfNeeded(assignNote);
              setAssignNote("");
              setAssignDialogOpen(false);
            } catch (noteErr: any) {
              setAssignError(noteErr?.response?.data?.error ?? "Updated, but failed to save note.");
            }
          } catch (err: any) {
            setAssignError(err?.response?.data?.error ?? "Failed to update assignee.");
          } finally {
            setAssignSaving(false);
          }
        }}
      />

      {!loading && !error && (
        <div className="issue-comments">
          <h2>Activity</h2>
          <CommentForm onSubmit={handleCreateComment} loading={posting} error={commentError} />
          {commentsLoading && <p className="issues-state">Loading comments...</p>}
          {!commentsLoading && comments.length === 0 && (
            <p className="issues-state">No comments yet.</p>
          )}
          {!commentsLoading && comments.length > 0 && <CommentsList comments={comments} />}
        </div>
      )}
    </section>
  );
}

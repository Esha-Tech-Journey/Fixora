import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { getIssueById, updateIssue } from "../api/issues";
import IssueForm from "../components/IssueForm";
import type { Issue } from "../types/issue";

export default function EditIssuePage() {
  const params = useParams();
  const issueId = Number(params.issueId);
  const navigate = useNavigate();
  const [issue, setIssue] = useState<Issue | null>(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let mounted = true;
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
        if (mounted) setIssue(data);
      } catch (err: any) {
        if (mounted) setError(err?.response?.data?.error ?? "Failed to load issue.");
      } finally {
        if (mounted) setLoading(false);
      }
    };
    void load();
    return () => {
      mounted = false;
    };
  }, [issueId]);

  const handleSubmit = async (values: {
    title: string;
    description: string;
    priority: string;
    status: string;
    tags: string[];
    due_date: string;
    assignee_id: string;
  }) => {
    if (!issue) return;
    setSaving(true);
    setError(null);
    try {
      await updateIssue(issue.id, {
        title: values.title.trim(),
        description: values.description.trim(),
        priority: values.priority,
        status: values.status,
        tags: values.tags,
        due_date: values.due_date || null,
        assignee: values.assignee_id ? Number(values.assignee_id) : null,
      });
      navigate(`/issues/${issue.id}`);
    } catch (err: any) {
      setError(err?.response?.data?.error ?? "Failed to update issue.");
      throw err;
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return (
      <section className="issue-detail-page">
        <p className="issues-state">Loading issue...</p>
      </section>
    );
  }

  if (!issue) {
    return (
      <section className="issue-detail-page">
        <p className="issues-state error">{error ?? "Issue not found."}</p>
      </section>
    );
  }

  return (
    <section className="issue-detail-page">
      <header className="issue-detail-header">
        <h1>Edit issue</h1>
        <p className="issue-meta">Update details to keep the team aligned.</p>
      </header>
      <IssueForm
        submitLabel="Save changes"
        loading={saving}
        onSubmit={handleSubmit}
        error={error}
        initialValues={{
          title: issue.title,
          description: issue.description ?? "",
          priority: issue.priority,
          status: issue.status,
          tags: issue.tags ?? [],
          due_date: issue.due_date ?? "",
          assignee_id: issue.assignee?.id ? String(issue.assignee.id) : "",
        }}
      />
    </section>
  );
}

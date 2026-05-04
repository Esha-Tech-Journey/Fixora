import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { createIssue } from "../api/issues";
import IssueForm from "../components/IssueForm";

export default function CreateIssuePage() {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (values: {
    title: string;
    description: string;
    priority: string;
    status: string;
    tags: string[];
    due_date: string;
    assignee_id: string;
  }) => {
    setLoading(true);
    setError(null);
    try {
      const issue = await createIssue({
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
      setError(err?.response?.data?.error ?? "Failed to create issue.");
      throw err;
    } finally {
      setLoading(false);
    }
  };

  return (
    <section className="issue-detail-page">
      <header className="issue-detail-header">
        <h1>Create issue</h1>
        <p className="issue-meta">Capture the problem and keep teams aligned.</p>
      </header>
      <IssueForm submitLabel="Create issue" loading={loading} onSubmit={handleSubmit} error={error} />
    </section>
  );
}

import { useState } from "react";
import type { Priority, Status } from "../types/issue";

type IssueFormValues = {
  title: string;
  description: string;
  priority: Priority;
  status: Status;
  tags: string[];
  due_date: string;
  assignee_id: string;
};

type IssueFormProps = {
  initialValues?: Partial<IssueFormValues>;
  submitLabel: string;
  loading?: boolean;
  onSubmit: (values: IssueFormValues) => Promise<void>;
  error?: string | null;
};

const PRIORITIES: Priority[] = ["HIGH", "MEDIUM", "LOW"];
const STATUSES: Status[] = ["TO_DO", "IN_PROGRESS", "RESOLVED", "CANCELED"];

function normalizeTags(value: string) {
  return value
    .split(",")
    .map((tag) => tag.trim())
    .filter(Boolean);
}

export default function IssueForm({
  initialValues,
  submitLabel,
  loading,
  onSubmit,
  error,
}: IssueFormProps) {
  const [form, setForm] = useState<IssueFormValues>({
    title: initialValues?.title ?? "",
    description: initialValues?.description ?? "",
    priority: initialValues?.priority ?? "MEDIUM",
    status: initialValues?.status ?? "TO_DO",
    tags: initialValues?.tags ?? [],
    due_date: initialValues?.due_date ?? "",
    assignee_id: initialValues?.assignee_id ?? "",
  });
  const [fieldErrors, setFieldErrors] = useState<{ title?: string }>({});

  const update = (key: keyof IssueFormValues, value: string | string[]) => {
    setForm((prev) => ({ ...prev, [key]: value }));
    if (key === "title" && fieldErrors.title) {
      setFieldErrors({});
    }
  };

  const handleSubmit = async (event: React.FormEvent) => {
    event.preventDefault();
    if (!form.title.trim()) {
      setFieldErrors({ title: "Title is required." });
      return;
    }
    await onSubmit(form);
  };

  return (
    <form className="issue-form" onSubmit={handleSubmit}>
      <div className="issue-form-grid">
        <div className="issue-form-field">
          <label htmlFor="issue-title">Title</label>
          <input
            id="issue-title"
            className="issue-input"
            value={form.title}
            onChange={(event) => update("title", event.target.value)}
            placeholder="Short, clear summary"
          />
          {fieldErrors.title && <p className="field-error">{fieldErrors.title}</p>}
        </div>

        <div className="issue-form-row">
          <div className="issue-form-field">
            <label htmlFor="issue-priority">Priority</label>
            <select
              id="issue-priority"
              className="issue-input"
              value={form.priority}
              onChange={(event) => update("priority", event.target.value as Priority)}
            >
              {PRIORITIES.map((priority) => (
                <option key={priority} value={priority}>
                  {priority}
                </option>
              ))}
            </select>
          </div>
          <div className="issue-form-field">
            <label htmlFor="issue-status">Status</label>
            <select
              id="issue-status"
              className="issue-input"
              value={form.status}
              onChange={(event) => update("status", event.target.value as Status)}
            >
              {STATUSES.map((status) => (
                <option key={status} value={status}>
                  {status}
                </option>
              ))}
            </select>
          </div>
        </div>

        <div className="issue-form-field">
          <label htmlFor="issue-description">Description</label>
          <textarea
            id="issue-description"
            className="issue-input"
            rows={5}
            value={form.description}
            onChange={(event) => update("description", event.target.value)}
            placeholder="Add context, steps, or acceptance criteria"
          />
        </div>

        <div className="issue-form-row">
          <div className="issue-form-field">
            <label htmlFor="issue-tags">Tags (comma separated)</label>
            <input
              id="issue-tags"
              className="issue-input"
              value={form.tags.join(", ")}
              onChange={(event) => update("tags", normalizeTags(event.target.value))}
              placeholder="ui, api, bug"
            />
          </div>
          <div className="issue-form-field">
            <label htmlFor="issue-due-date">Due date</label>
            <input
              id="issue-due-date"
              className="issue-input"
              type="date"
              value={form.due_date}
              onChange={(event) => update("due_date", event.target.value)}
            />
          </div>
        </div>

        <div className="issue-form-field">
          <label htmlFor="issue-assignee">Assignee ID (optional)</label>
          <input
            id="issue-assignee"
            className="issue-input"
            type="number"
            min="1"
            value={form.assignee_id}
            onChange={(event) => update("assignee_id", event.target.value)}
            placeholder="Enter a user id"
          />
        </div>
      </div>

      {error && <p className="error">{error}</p>}

      <div className="issue-form-actions">
        <button className="auth-button" type="submit" disabled={loading}>
          {loading ? "Saving..." : submitLabel}
        </button>
      </div>
    </form>
  );
}

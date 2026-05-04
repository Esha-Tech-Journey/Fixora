import { useState } from "react";

type CommentFormProps = {
  onSubmit: (value: string) => Promise<void>;
  loading?: boolean;
  error?: string | null;
};

export default function CommentForm({ onSubmit, loading, error }: CommentFormProps) {
  const [text, setText] = useState("");
  const [fieldError, setFieldError] = useState<string | null>(null);

  const handleSubmit = async (event: React.FormEvent) => {
    event.preventDefault();
    if (!text.trim()) {
      setFieldError("Comment cannot be empty.");
      return;
    }
    setFieldError(null);
    await onSubmit(text.trim());
    setText("");
  };

  return (
    <form className="comment-form" onSubmit={handleSubmit}>
      <label htmlFor="comment-text">Add a comment</label>
      <textarea
        id="comment-text"
        className="issue-input"
        rows={4}
        value={text}
        onChange={(event) => setText(event.target.value)}
        placeholder="Share context, updates, or decisions..."
      />
      {fieldError && <p className="field-error">{fieldError}</p>}
      {error && <p className="error">{error}</p>}
      <div className="issue-form-actions">
        <button className="auth-button" type="submit" disabled={loading}>
          {loading ? "Posting..." : "Post comment"}
        </button>
      </div>
    </form>
  );
}

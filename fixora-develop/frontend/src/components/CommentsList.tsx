import type { Comment } from "../types/comment";

function formatDate(value: string) {
  const parsed = new Date(value);
  if (Number.isNaN(parsed.getTime())) return value;
  return parsed.toLocaleString();
}

export default function CommentsList({ comments }: { comments: Comment[] }) {
  return (
    <div className="comments-list">
      {comments.map((comment) => (
        <div key={comment.id} className="comment-item">
          <div className="comment-header">
            <strong>{comment.author.username}</strong>
            <span>{formatDate(comment.created_at)}</span>
          </div>
          <p>{comment.text}</p>
        </div>
      ))}
    </div>
  );
}

type ConfirmDialogProps = {
  open: boolean;
  title: string;
  message: string;
  confirmLabel: string;
  loadingLabel?: string;
  cancelLabel?: string;
  loading?: boolean;
  error?: string | null;
  onConfirm: () => void;
  onCancel: () => void;
};

export default function ConfirmDialog({
  open,
  title,
  message,
  confirmLabel,
  loadingLabel = "Working...",
  cancelLabel = "Cancel",
  loading = false,
  error,
  onConfirm,
  onCancel,
}: ConfirmDialogProps) {
  if (!open) return null;

  return (
    <div className="dialog-backdrop" role="presentation">
      <div className="dialog" role="dialog" aria-modal="true" aria-labelledby="dialog-title">
        <div className="dialog-header">
          <h3 id="dialog-title">{title}</h3>
        </div>
        <p className="dialog-message">{message}</p>
        {error && <p className="dialog-error">{error}</p>}
        <div className="dialog-actions">
          <button className="issues-ghost dialog-cancel" type="button" onClick={onCancel} disabled={loading}>
            {cancelLabel}
          </button>
          <button className="dialog-confirm" type="button" onClick={onConfirm} disabled={loading}>
            {loading ? loadingLabel : confirmLabel}
          </button>
        </div>
      </div>
    </div>
  );
}

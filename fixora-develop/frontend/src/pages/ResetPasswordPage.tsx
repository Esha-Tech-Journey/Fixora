import { useState } from "react";
import { useNavigate } from "react-router-dom";
import AuthShell from "../components/AuthShell";
import AuthCard from "../components/AuthCard";

export default function ResetPasswordPage() {
  const navigate = useNavigate();
  const [currentPassword, setCurrentPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [message, setMessage] = useState<string | null>(null);

  const onSubmit = (event: React.FormEvent) => {
    event.preventDefault();
    setError(null);
    setMessage(null);
    if (!currentPassword.trim() || !newPassword.trim() || !confirmPassword.trim()) {
      setError("Please fill in all password fields.");
      return;
    }
    if (newPassword !== confirmPassword) {
      setError("New password and confirm password do not match.");
      return;
    }
    setMessage("Your password has been updated.");
    setTimeout(() => navigate("/"), 800);
  };

  return (
    <AuthShell
      leftTitle="Reset your password"
      leftDescription="Secure access to your workspace in a few quick steps."
      benefits={[
        { text: "Keep your account protected" },
        { text: "Regain access in minutes" },
        { text: "Work stays safe and organized" },
      ]}
    >
      <AuthCard title="Fixora" subtitle="Reset password" tagline="Track smart. Fix faster.">
        <form onSubmit={onSubmit} className="auth-form">
          <div className="auth-field">
            <label htmlFor="current-password">Current password</label>
            <input
              id="current-password"
              className="auth-input lock"
              value={currentPassword}
              onChange={(event) => setCurrentPassword(event.target.value)}
              placeholder="Enter current password"
              type="password"
              autoComplete="current-password"
              required
            />
          </div>
          <div className="auth-field">
            <label htmlFor="new-password">New password</label>
            <input
              id="new-password"
              className="auth-input lock"
              value={newPassword}
              onChange={(event) => setNewPassword(event.target.value)}
              placeholder="Create a new password"
              type="password"
              autoComplete="new-password"
              required
            />
          </div>
          <div className="auth-field">
            <label htmlFor="confirm-password">Confirm password</label>
            <input
              id="confirm-password"
              className="auth-input lock"
              value={confirmPassword}
              onChange={(event) => setConfirmPassword(event.target.value)}
              placeholder="Re-enter new password"
              type="password"
              autoComplete="new-password"
              required
            />
          </div>
          {error && <p className="error">{error}</p>}
          {message && <p className="helper-text">{message}</p>}
          <div className="auth-actions">
            <button className="auth-button" type="submit">
              Update password
            </button>
          </div>
        </form>
      </AuthCard>
    </AuthShell>
  );
}

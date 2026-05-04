import { useState } from "react";
import { Link } from "react-router-dom";
import { useAuth } from "../hooks/useAuth";
import AuthShell from "../components/AuthShell";
import AuthCard from "../components/AuthCard";

function RegisterPage() {
  const { doRegister, loading, error } = useAuth();
  const [form, setForm] = useState({
    username: "",
    email: "",
    password: "",
    password_confirm: "",
  });
  const [fieldErrors, setFieldErrors] = useState<{
    username?: string;
    email?: string;
    password?: string;
    password_confirm?: string;
  }>({});

  const onSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    const nextErrors: {
      username?: string;
      email?: string;
      password?: string;
      password_confirm?: string;
    } = {};
    if (!form.username.trim()) nextErrors.username = "Username is required.";
    if (!form.email.trim()) nextErrors.email = "Email is required.";
    if (!form.password.trim()) nextErrors.password = "Password is required.";
    if (!form.password_confirm.trim()) {
      nextErrors.password_confirm = "Please confirm your password.";
    } else if (form.password !== form.password_confirm) {
      nextErrors.password_confirm = "Passwords do not match.";
    }
    setFieldErrors(nextErrors);
    if (Object.keys(nextErrors).length > 0) return;
    await doRegister(form);
    window.location.href = "/";
  };

  const update = (key: string, value: string) => {
    setForm((prev) => ({ ...prev, [key]: value }));
    if (fieldErrors[key as keyof typeof fieldErrors]) {
      setFieldErrors((prev) => ({ ...prev, [key]: undefined }));
    }
  };

  return (
    <AuthShell
      leftTitle="Create your workspace"
      leftDescription="Launch a workspace where every issue has a clear owner and path."
      benefits={[
        { text: "Organize team issues" },
        { text: "Collaborate faster" },
        { text: "Resolve problems efficiently" },
        { text: "Track issue status across the workflow" },
        { text: "Prioritize bugs with clear severity" },
      ]}
    >
      <AuthCard title="Fixora" subtitle="Set up your account" tagline="Track smart. Fix faster.">
        <form onSubmit={onSubmit} className="auth-form">
          <div className="auth-field">
            <label htmlFor="register-username">Username</label>
            <input
              id="register-username"
              className="auth-input user"
              value={form.username}
              onChange={(e) => update("username", e.target.value)}
              placeholder="Choose a username"
              autoComplete="username"
              required
            />
            {fieldErrors.username && <p className="field-error">{fieldErrors.username}</p>}
          </div>
          <div className="auth-field">
            <label htmlFor="register-email">Email</label>
            <input
              id="register-email"
              className="auth-input email"
              value={form.email}
              onChange={(e) => update("email", e.target.value)}
              placeholder="you@company.com"
              type="email"
              autoComplete="email"
              required
            />
            {fieldErrors.email && <p className="field-error">{fieldErrors.email}</p>}
          </div>
          <div className="auth-field">
            <label htmlFor="register-password">Password</label>
            <input
              id="register-password"
              className="auth-input lock"
              value={form.password}
              onChange={(e) => update("password", e.target.value)}
              placeholder="Create a password"
              type="password"
              autoComplete="new-password"
              required
            />
            {fieldErrors.password && <p className="field-error">{fieldErrors.password}</p>}
            <p className="helper-text">Use 8+ characters with a mix of letters and numbers.</p>
          </div>
          <div className="auth-field">
            <label htmlFor="register-confirm">Confirm password</label>
            <input
              id="register-confirm"
              className="auth-input lock"
              value={form.password_confirm}
              onChange={(e) => update("password_confirm", e.target.value)}
              placeholder="Repeat your password"
              type="password"
              autoComplete="new-password"
              required
            />
            {fieldErrors.password_confirm && (
              <p className="field-error">{fieldErrors.password_confirm}</p>
            )}
          </div>
          {error && <p className="error">{error}</p>}
          <div className="auth-actions">
            <button className="auth-button" disabled={loading} type="submit">
              {loading ? "Continuing..." : "Continue"}
            </button>
            <div className="auth-divider" />
            <div className="auth-meta">
              <span>Already have an account?</span>
              <Link className="auth-link" to="/login">
                Sign in
              </Link>
            </div>
          </div>
        </form>
      </AuthCard>
    </AuthShell>
  );
}

export default RegisterPage;

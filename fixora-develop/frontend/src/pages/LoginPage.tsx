import { useState } from "react";
import { Link } from "react-router-dom";
import { useAuth } from "../hooks/useAuth";
import AuthShell from "../components/AuthShell";
import AuthCard from "../components/AuthCard";

function LoginPage() {
  const { doLogin, loading, error } = useAuth();
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [fieldErrors, setFieldErrors] = useState<{ username?: string; password?: string }>({});

  const onSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    const nextErrors: { username?: string; password?: string } = {};
    if (!username.trim()) nextErrors.username = "Username is required.";
    if (!password.trim()) nextErrors.password = "Password is required.";
    setFieldErrors(nextErrors);
    if (Object.keys(nextErrors).length > 0) return;
    await doLogin(username, password);
    window.location.href = "/";
  };

  return (
    <AuthShell
      leftTitle="Welcome back"
      leftDescription="Track issues, collaborate with your team, and resolve problems faster with Fixora."
      benefits={[
        { text: "Organize team issues" },
        { text: "Collaborate faster" },
        { text: "Resolve problems efficiently" },
        { text: "Track issue status across the workflow" },
        { text: "Prioritize bugs with clear severity" },
      ]}
    >
      <AuthCard title="Fixora" subtitle="Sign in to continue" tagline="Track smart. Fix faster.">
        <form onSubmit={onSubmit} className="auth-form">
          <div className="auth-field">
            <label htmlFor="login-username">Username</label>
            <input
              id="login-username"
              className="auth-input user"
              value={username}
              onChange={(e) => {
                setUsername(e.target.value);
                if (fieldErrors.username) {
                  setFieldErrors((prev) => ({ ...prev, username: undefined }));
                }
              }}
              placeholder="Enter your username"
              autoComplete="username"
              required
            />
            {fieldErrors.username && <p className="field-error">{fieldErrors.username}</p>}
          </div>
          <div className="auth-field">
            <label htmlFor="login-password">Password</label>
            <input
              id="login-password"
              className="auth-input lock"
              value={password}
              onChange={(e) => {
                setPassword(e.target.value);
                if (fieldErrors.password) {
                  setFieldErrors((prev) => ({ ...prev, password: undefined }));
                }
              }}
              placeholder="Enter your password"
              type="password"
              autoComplete="current-password"
              required
            />
            {fieldErrors.password && <p className="field-error">{fieldErrors.password}</p>}
          </div>
          {error && <p className="error">{error}</p>}
          <div className="auth-actions">
            <button className="auth-button" disabled={loading} type="submit">
              {loading ? "Continuing..." : "Continue"}
            </button>
            <div className="auth-divider" />
            <div className="auth-meta">
              <span>New here?</span>
              <Link className="auth-link" to="/register">
                Create account
              </Link>
            </div>
          </div>
        </form>
      </AuthCard>
    </AuthShell>
  );
}

export default LoginPage;

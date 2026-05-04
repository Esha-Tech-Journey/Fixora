import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { getCurrentUser } from "../api/accounts";
import type { User } from "../types/user";

export default function EditProfilePage() {
  const [user, setUser] = useState<User | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [form, setForm] = useState({
    username: "",
    email: "",
  });

  useEffect(() => {
    let mounted = true;
    const load = async () => {
      try {
        const data = await getCurrentUser();
        if (mounted) setUser(data);
      } catch (err: any) {
        if (mounted) {
          setError(
            err?.response?.data?.detail ??
              err?.response?.data?.error ??
              "Failed to load profile."
          );
        }
      }
    };
    void load();
    return () => {
      mounted = false;
    };
  }, []);

  useEffect(() => {
    if (!user) return;
    setForm({
      username: user.username ?? "",
      email: user.email ?? "",
    });
  }, [user]);

  const update = (key: keyof typeof form, value: string) => {
    setForm((prev) => ({ ...prev, [key]: value }));
  };

  return (
    <section className="issue-detail-page">
      <header className="issue-detail-header">
        <div className="issue-detail-left">
          <Link className="issue-back" to="/profile">
            {"<-"} Back to profile
          </Link>
        </div>
      </header>
      <div className="issue-detail-card">
        <h1>Edit profile</h1>
        {error && <p className="issues-state error">{error}</p>}
        {!error && !user && <p className="issues-state">Loading profile...</p>}
        {user && (
          <form className="issue-form">
            <div className="issue-form-grid">
              <div className="issue-form-field">
                <label>Username</label>
                <input
                  className="issue-input"
                  value={form.username}
                  onChange={(event) => update("username", event.target.value)}
                />
              </div>
              <div className="issue-form-field">
                <label>Email</label>
                <input
                  className="issue-input"
                  value={form.email}
                  onChange={(event) => update("email", event.target.value)}
                />
              </div>
              <div className="issue-form-field">
                <label>First name</label>
                <input className="issue-input" value="" readOnly />
              </div>
              <div className="issue-form-field">
                <label>Last name</label>
                <input className="issue-input" value="" readOnly />
              </div>
            </div>
            <p className="helper-text">
              Saving changes will be enabled once the backend profile update is available.
            </p>
            <div className="issue-form-actions">
              <button className="auth-button" type="button" disabled>
                Save changes
              </button>
              <Link className="issues-ghost profile-reset" to="/reset-password">
                Reset password
              </Link>
            </div>
          </form>
        )}
      </div>
    </section>
  );
}

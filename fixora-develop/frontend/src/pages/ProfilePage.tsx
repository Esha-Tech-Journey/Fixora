import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { getCurrentUser } from "../api/accounts";
import type { User } from "../types/user";

export default function ProfilePage() {
  const [user, setUser] = useState<User | null>(null);
  const [error, setError] = useState<string | null>(null);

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

  return (
    <section className="issue-detail-page">
      <header className="issue-detail-header">
        <div className="issue-detail-left">
          <Link className="issue-back" to="/">
            {"<-"} Back to issues
          </Link>
        </div>
      </header>
      <div className="profile-card">
        <div className="profile-header">
          <div className="profile-avatar">
            {(user?.username?.[0] ?? "U").toUpperCase()}
          </div>
          <div className="profile-title">
            <h1>Profile</h1>
            <p>{user?.email ?? "Account details"}</p>
          </div>
        </div>
        {error && <p className="issues-state error">{error}</p>}
        {!error && !user && <p className="issues-state">Loading profile...</p>}
        {user && (
          <div className="profile-sections">
            <div className="profile-section">
              <h2>Account details</h2>
              <div className="profile-grid compact">
                <div>
                  <h4>Username</h4>
                  <p>{user.username}</p>
                </div>
                <div>
                  <h4>Email</h4>
                  <p>{user.email}</p>
                </div>
              </div>
            </div>
            <div className="profile-section">
              <h2>Security</h2>
              <p className="profile-help">Manage your password and account access.</p>
              <Link className="issues-ghost profile-reset" to="/reset-password">
                Reset password
              </Link>
            </div>
          </div>
        )}
      </div>
    </section>
  );
}

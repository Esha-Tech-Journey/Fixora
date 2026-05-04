import { useState } from "react";
import { Link } from "react-router-dom";
import { logout } from "../utils/tokens";
import type { UserMini } from "../types/user";

export default function UserMenu({ user }: { user: UserMini | null }) {
  const [open, setOpen] = useState(false);
  const initial = (user?.username?.[0] ?? "U").toUpperCase();

  return (
    <div className="user-menu">
      <button
        className="user-menu-button"
        type="button"
        onClick={() => setOpen((prev) => !prev)}
      >
        <span className="user-avatar">{initial}</span>
        <span className="user-name">{user?.username ?? "User"}</span>
      </button>
      {open && (
        <div className="user-menu-dropdown">
          {user?.email && <div className="user-menu-meta">{user.email}</div>}
          <Link className="user-menu-item" to="/profile" onClick={() => setOpen(false)}>
            Profile
          </Link>
          <button className="user-menu-item logout" type="button" onClick={logout}>
            Logout
          </button>
        </div>
      )}
    </div>
  );
}

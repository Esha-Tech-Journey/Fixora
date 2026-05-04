import { Navigate } from "react-router-dom";
import type { ReactElement } from "react";
import { tokenStorage } from "../utils/tokens";

export function ProtectedRoute({ children }: { children: ReactElement }) {
  const authed = !!tokenStorage.getAccess();
  return authed ? children : <Navigate to="/login" replace />;
}

export default ProtectedRoute;

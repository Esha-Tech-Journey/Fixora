import { createBrowserRouter } from "react-router-dom";
import App from "../App";
import LoginPage from "../pages/LoginPage";
import RegisterPage from "../pages/RegisterPage";
import ProtectedRoute from "../components/ProtectedRoute";
import IssueDetailPage from "../pages/IssueDetailPage";
import CreateIssuePage from "../pages/CreateIssuePage";
import EditIssuePage from "../pages/EditIssuePage";
import ResetPasswordPage from "../pages/ResetPasswordPage";
import ProfilePage from "../pages/ProfilePage";

export const router = createBrowserRouter([
  { path: "/login", element: <LoginPage /> },
  { path: "/register", element: <RegisterPage /> },
  { path: "/reset-password", element: <ResetPasswordPage /> },
  {
    path: "/",
    element: (
      <ProtectedRoute>
        <App />
      </ProtectedRoute>
    ),
  },
  {
    path: "/issues/:issueId",
    element: (
      <ProtectedRoute>
        <IssueDetailPage />
      </ProtectedRoute>
    ),
  },
  {
    path: "/profile",
    element: (
      <ProtectedRoute>
        <ProfilePage />
      </ProtectedRoute>
    ),
  },
  {
    path: "/issues/new",
    element: (
      <ProtectedRoute>
        <CreateIssuePage />
      </ProtectedRoute>
    ),
  },
  {
    path: "/issues/:issueId/edit",
    element: (
      <ProtectedRoute>
        <EditIssuePage />
      </ProtectedRoute>
    ),
  },
]);

export default router;

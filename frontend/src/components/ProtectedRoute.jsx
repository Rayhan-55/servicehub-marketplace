import { Navigate } from "react-router-dom";
import { useAuth } from "../auth";

// Frontend route guard. Mirrors the backend RBAC: blocks unauthenticated users
// and, when `roles` is given, users whose role is not allowed.
export default function ProtectedRoute({ children, roles }) {
  const { user, loading } = useAuth();
  if (loading) return <div className="container">Loading…</div>;
  if (!user) return <Navigate to="/login" replace />;
  if (roles && !roles.includes(user.role))
    return <Navigate to="/" replace />;
  return children;
}

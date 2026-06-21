import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../auth";

export default function Navbar() {
  const { user, logout } = useAuth();
  const nav = useNavigate();

  function handleLogout() {
    logout();
    nav("/login");
  }

  return (
    <nav className="navbar">
      <Link to="/" className="brand">ServiceHub</Link>
      <div className="nav-links">
        <Link to="/">Marketplace</Link>
        {user?.role === "user" && <Link to="/dashboard">My Orders</Link>}
        {user?.role === "vendor" && <Link to="/vendor">Vendor Dashboard</Link>}
        {user?.role === "admin" && <Link to="/admin">Admin</Link>}
        {!user && <Link to="/login">Login</Link>}
        {!user && <Link to="/register">Register</Link>}
        {user && (
          <>
            <span className="who">{user.name} · <em>{user.role}</em></span>
            <button className="btn-ghost" onClick={handleLogout}>Logout</button>
          </>
        )}
      </div>
    </nav>
  );
}

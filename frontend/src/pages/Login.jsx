import { useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import { useAuth } from "../auth";

export default function Login() {
  const { login } = useAuth();
  const nav = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");

  async function submit(e) {
    e.preventDefault();
    setError("");
    try {
      const user = await login(email, password);
      nav(user.role === "vendor" ? "/vendor" : user.role === "admin" ? "/admin" : "/");
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <div className="container narrow">
      <h1>Login</h1>
      <form onSubmit={submit} className="card form">
        <label>Email</label>
        <input type="email" value={email} onChange={(e) => setEmail(e.target.value)} required />
        <label>Password</label>
        <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} required />
        {error && <p className="error">{error}</p>}
        <button className="btn" type="submit">Login</button>
      </form>
      <p className="muted">No account? <Link to="/register">Register</Link></p>
      <div className="card hint">
        <strong>Demo accounts</strong>
        <ul>
          <li>admin@market.com / admin123</li>
          <li>vendor1@market.com / vendor123</li>
          <li>user@market.com / user123</li>
        </ul>
      </div>
    </div>
  );
}

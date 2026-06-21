import { useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import { useAuth } from "../auth";

export default function Register() {
  const { register } = useAuth();
  const nav = useNavigate();
  const [form, setForm] = useState({
    name: "", email: "", password: "", role: "user", business_name: "",
  });
  const [error, setError] = useState("");

  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value });

  async function submit(e) {
    e.preventDefault();
    setError("");
    try {
      const payload = { ...form };
      if (payload.role !== "vendor") delete payload.business_name;
      const user = await register(payload);
      nav(user.role === "vendor" ? "/vendor" : "/");
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <div className="container narrow">
      <h1>Create account</h1>
      <form onSubmit={submit} className="card form">
        <label>Full name</label>
        <input value={form.name} onChange={set("name")} required />
        <label>Email</label>
        <input type="email" value={form.email} onChange={set("email")} required />
        <label>Password (min 6 chars)</label>
        <input type="password" value={form.password} onChange={set("password")} required />
        <label>Account type</label>
        <select value={form.role} onChange={set("role")}>
          <option value="user">End-User (buy services)</option>
          <option value="vendor">Vendor (sell services)</option>
        </select>
        {form.role === "vendor" && (
          <>
            <label>Business name</label>
            <input value={form.business_name} onChange={set("business_name")} required />
          </>
        )}
        {error && <p className="error">{error}</p>}
        <button className="btn" type="submit">Register</button>
      </form>
      <p className="muted">Already have an account? <Link to="/login">Login</Link></p>
    </div>
  );
}

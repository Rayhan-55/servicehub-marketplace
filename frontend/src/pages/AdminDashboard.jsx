import { useEffect, useState } from "react";
import { api } from "../api";

export default function AdminDashboard() {
  const [stats, setStats] = useState(null);
  const [users, setUsers] = useState([]);
  const [orders, setOrders] = useState([]);
  const [error, setError] = useState("");

  useEffect(() => {
    Promise.all([api.get("/admin/stats"), api.get("/admin/users"), api.get("/admin/orders")])
      .then(([st, us, or]) => { setStats(st); setUsers(us); setOrders(or); })
      .catch((e) => setError(e.message));
  }, []);

  return (
    <div className="container">
      <h1>Admin</h1>
      {error && <p className="error">{error}</p>}

      {stats && (
        <div className="stats">
          <div className="stat"><span>{stats.users}</span>Users</div>
          <div className="stat"><span>{stats.vendors}</span>Vendors</div>
          <div className="stat"><span>{stats.services}</span>Services</div>
          <div className="stat"><span>{stats.orders}</span>Orders</div>
          <div className="stat"><span>৳{stats.revenue}</span>Revenue</div>
        </div>
      )}

      <h2>Users</h2>
      <table className="table">
        <thead><tr><th>#</th><th>Name</th><th>Email</th><th>Role</th></tr></thead>
        <tbody>
          {users.map((u) => (
            <tr key={u.id}><td>{u.id}</td><td>{u.name}</td><td>{u.email}</td>
              <td><span className={`badge ${u.role}`}>{u.role}</span></td></tr>
          ))}
        </tbody>
      </table>

      <h2>All orders</h2>
      <table className="table">
        <thead><tr><th>#</th><th>Service</th><th>Amount</th><th>Status</th></tr></thead>
        <tbody>
          {orders.map((o) => (
            <tr key={o.id}><td>{o.id}</td><td>{o.service.title}</td>
              <td>৳{o.amount}</td><td><span className={`badge ${o.status}`}>{o.status}</span></td></tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

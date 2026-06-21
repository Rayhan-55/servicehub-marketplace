import { useEffect, useState } from "react";
import { api } from "../api";

export default function UserDashboard() {
  const [orders, setOrders] = useState([]);
  const [error, setError] = useState("");

  useEffect(() => {
    api.get("/orders/me").then(setOrders).catch((e) => setError(e.message));
  }, []);

  return (
    <div className="container">
      <h1>My Orders</h1>
      {error && <p className="error">{error}</p>}
      {orders.length === 0 ? (
        <p className="muted">You haven't booked any services yet.</p>
      ) : (
        <table className="table">
          <thead>
            <tr><th>#</th><th>Service</th><th>Vendor</th><th>Amount</th><th>Status</th><th>Date</th></tr>
          </thead>
          <tbody>
            {orders.map((o) => (
              <tr key={o.id}>
                <td>{o.id}</td>
                <td>{o.service.title}</td>
                <td>{o.service.vendor.business_name}</td>
                <td>৳{o.amount}</td>
                <td><span className={`badge ${o.status}`}>{o.status}</span></td>
                <td>{new Date(o.created_at).toLocaleDateString()}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}

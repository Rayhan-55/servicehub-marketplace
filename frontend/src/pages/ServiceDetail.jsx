import { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { api } from "../api";
import { useAuth } from "../auth";

export default function ServiceDetail() {
  const { id } = useParams();
  const nav = useNavigate();
  const { user } = useAuth();
  const [s, setS] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    api.get(`/services/${id}`, false).then(setS).catch((e) => setError(e.message));
  }, [id]);

  if (error) return <div className="container"><p className="error">{error}</p></div>;
  if (!s) return <div className="container">Loading…</div>;

  function book() {
    if (!user) return nav("/login");
    nav(`/checkout/${s.id}`);
  }

  return (
    <div className="container narrow">
      <div className="card">
        <span className="pill">{s.category.name}</span>
        <h1>{s.title}</h1>
        <p>{s.description}</p>
        <p className="muted">Offered by <strong>{s.vendor.business_name}</strong></p>
        <div className="price-row">
          <span className="price big">৳{s.price}</span>
          {user?.role === "user" || !user ? (
            <button className="btn" onClick={book}>Book this service</button>
          ) : (
            <span className="muted">Only end-users can book.</span>
          )}
        </div>
      </div>
    </div>
  );
}

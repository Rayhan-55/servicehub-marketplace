import { Link } from "react-router-dom";

export default function ServiceCard({ s }) {
  return (
    <div className="card service-card">
      <div className="card-top">
        <span className="pill">{s.category.name}</span>
        <span className="price">৳{s.price}</span>
      </div>
      <h3>{s.title}</h3>
      <p className="muted">{s.description}</p>
      <div className="card-bottom">
        <span className="vendor">{s.vendor.business_name}</span>
        <Link to={`/services/${s.id}`} className="btn-sm">View</Link>
      </div>
    </div>
  );
}

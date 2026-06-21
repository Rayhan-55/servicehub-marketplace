import { useEffect, useState } from "react";
import { api } from "../api";
import ServiceCard from "../components/ServiceCard";

export default function Marketplace() {
  const [services, setServices] = useState([]);
  const [categories, setCategories] = useState([]);
  const [q, setQ] = useState("");
  const [category, setCategory] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    api.get("/categories", false).then(setCategories).catch(() => {});
  }, []);

  async function load() {
    setLoading(true);
    setError("");
    const params = new URLSearchParams();
    if (q) params.set("q", q);
    if (category) params.set("category", category);
    try {
      const data = await api.get(`/services?${params.toString()}`, false);
      setServices(data);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => { load(); /* eslint-disable-next-line */ }, [category]);

  return (
    <div className="container">
      <h1>Find a service</h1>
      <div className="filters">
        <input
          placeholder="Search services…"
          value={q}
          onChange={(e) => setQ(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && load()}
        />
        <select value={category} onChange={(e) => setCategory(e.target.value)}>
          <option value="">All categories</option>
          {categories.map((c) => (
            <option key={c.id} value={c.slug}>{c.name}</option>
          ))}
        </select>
        <button className="btn" onClick={load}>Search</button>
      </div>

      {error && <p className="error">{error}</p>}
      {loading ? (
        <p>Loading…</p>
      ) : services.length === 0 ? (
        <p className="muted">No services found.</p>
      ) : (
        <div className="grid">
          {services.map((s) => <ServiceCard key={s.id} s={s} />)}
        </div>
      )}
    </div>
  );
}

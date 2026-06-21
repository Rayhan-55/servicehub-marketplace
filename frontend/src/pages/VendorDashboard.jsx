import { useEffect, useState } from "react";
import { api } from "../api";

export default function VendorDashboard() {
  const [services, setServices] = useState([]);
  const [jobs, setJobs] = useState([]);
  const [categories, setCategories] = useState([]);
  const [error, setError] = useState("");
  const [form, setForm] = useState({ title: "", description: "", price: "", category_id: "" });

  async function load() {
    try {
      const [svc, jb, cats] = await Promise.all([
        api.get("/vendor/services"),
        api.get("/vendor/jobs"),
        api.get("/categories", false),
      ]);
      setServices(svc); setJobs(jb); setCategories(cats);
      if (!form.category_id && cats[0]) setForm((f) => ({ ...f, category_id: cats[0].id }));
    } catch (e) { setError(e.message); }
  }
  useEffect(() => { load(); /* eslint-disable-next-line */ }, []);

  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value });

  async function addService(e) {
    e.preventDefault();
    setError("");
    try {
      await api.post("/services", {
        title: form.title,
        description: form.description,
        price: Number(form.price),
        category_id: Number(form.category_id),
      });
      setForm({ title: "", description: "", price: "", category_id: categories[0]?.id || "" });
      load();
    } catch (e) { setError(e.message); }
  }

  async function updatePrice(id, current) {
    const next = prompt("New price (৳):", current);
    if (next == null) return;
    try { await api.put(`/services/${id}`, { price: Number(next) }); load(); }
    catch (e) { setError(e.message); }
  }

  async function remove(id) {
    if (!confirm("Delete this service?")) return;
    try { await api.del(`/services/${id}`); load(); }
    catch (e) { setError(e.message); }
  }

  return (
    <div className="container">
      <h1>Vendor Dashboard</h1>
      {error && <p className="error">{error}</p>}

      <div className="two-col">
        <section>
          <h2>Add a service</h2>
          <form onSubmit={addService} className="card form">
            <label>Title</label>
            <input value={form.title} onChange={set("title")} required />
            <label>Description</label>
            <textarea value={form.description} onChange={set("description")} />
            <label>Price (৳)</label>
            <input type="number" min="1" value={form.price} onChange={set("price")} required />
            <label>Category</label>
            <select value={form.category_id} onChange={set("category_id")}>
              {categories.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
            </select>
            <button className="btn" type="submit">Add service</button>
          </form>
        </section>

        <section>
          <h2>My services ({services.length})</h2>
          {services.map((s) => (
            <div key={s.id} className="card row-item">
              <div>
                <strong>{s.title}</strong> — ৳{s.price}
                <div className="muted">{s.category.name}{!s.is_active && " · inactive"}</div>
              </div>
              <div className="actions">
                <button className="btn-sm" onClick={() => updatePrice(s.id, s.price)}>Edit price</button>
                <button className="btn-ghost danger" onClick={() => remove(s.id)}>Delete</button>
              </div>
            </div>
          ))}
        </section>
      </div>

      <h2>Received jobs ({jobs.length})</h2>
      {jobs.length === 0 ? (
        <p className="muted">No bookings yet.</p>
      ) : (
        <table className="table">
          <thead><tr><th>#</th><th>Service</th><th>Amount</th><th>Status</th><th>Date</th></tr></thead>
          <tbody>
            {jobs.map((o) => (
              <tr key={o.id}>
                <td>{o.id}</td>
                <td>{o.service.title}</td>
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

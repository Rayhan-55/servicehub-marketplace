import { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { api } from "../api";

export default function Checkout() {
  const { serviceId } = useParams();
  const nav = useNavigate();
  const [s, setS] = useState(null);
  const [card, setCard] = useState("4242 4242 4242 4242");
  const [cardName, setCardName] = useState("Test User");
  const [error, setError] = useState("");
  const [done, setDone] = useState(null);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    api.get(`/services/${serviceId}`, false).then(setS).catch((e) => setError(e.message));
  }, [serviceId]);

  async function pay(e) {
    e.preventDefault();
    setError(""); setBusy(true);
    try {
      const order = await api.post("/orders/checkout", {
        service_id: Number(serviceId),
        card_number: card.replace(/\s+/g, ""),
        card_name: cardName,
      });
      setDone(order);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  if (error && !s) return <div className="container"><p className="error">{error}</p></div>;
  if (!s) return <div className="container">Loading…</div>;

  if (done) {
    return (
      <div className="container narrow">
        <div className="card success">
          <h1>✅ Payment successful</h1>
          <p>Order <strong>#{done.id}</strong> for <strong>{done.service.title}</strong> is confirmed.</p>
          <p className="muted">Amount: ৳{done.amount} · Status: {done.status} · Ref: {done.transaction?.reference}</p>
          <button className="btn" onClick={() => nav("/dashboard")}>View my orders</button>
        </div>
      </div>
    );
  }

  return (
    <div className="container narrow">
      <h1>Checkout</h1>
      <div className="card summary">
        <h3>{s.title}</h3>
        <p className="muted">{s.vendor.business_name}</p>
        <p className="price big">৳{s.price}</p>
      </div>
      <form onSubmit={pay} className="card form">
        <p className="sandbox-note">🔒 Sandbox gateway — no real charge. A card ending in an
          <strong> even</strong> digit succeeds; an <strong>odd</strong> digit fails.</p>
        <label>Name on card</label>
        <input value={cardName} onChange={(e) => setCardName(e.target.value)} required />
        <label>Card number</label>
        <input value={card} onChange={(e) => setCard(e.target.value)} required />
        {error && <p className="error">{error}</p>}
        <button className="btn" type="submit" disabled={busy}>
          {busy ? "Processing…" : `Pay ৳${s.price}`}
        </button>
      </form>
    </div>
  );
}

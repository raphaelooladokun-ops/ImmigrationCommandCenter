import { useEffect, useState } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import { api } from '../api/client';

export function MonthlyReturnsListPage() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [returns, setReturns] = useState<any[] | null>(null);
  const [month, setMonth] = useState(() => new Date().toISOString().slice(0, 7));
  const [busy, setBusy] = useState(false);

  function load() {
    if (!id) return;
    api.get<any[]>(`/companies/${id}/monthly-returns`).then(setReturns);
  }
  useEffect(load, [id]);

  async function createReturn(e: React.FormEvent) {
    e.preventDefault();
    if (!id) return;
    setBusy(true);
    try {
      const mr = await api.post<any>(`/companies/${id}/monthly-returns`, { month });
      navigate(`/returns/${mr.id}`);
    } finally {
      setBusy(false);
    }
  }

  if (!returns) return <div>Loading…</div>;

  return (
    <div style={{ display: 'grid', gap: '1rem' }}>
      <Link to={`/companies/${id}`} style={{ fontSize: '0.8rem', color: 'var(--text-muted)', textDecoration: 'none' }}>
        ← back to company
      </Link>
      <div className="card">
        <div className="heading" style={{ marginBottom: '0.6rem' }}>Start / open a monthly return</div>
        <form onSubmit={createReturn} style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
          <input type="month" value={month} onChange={(e) => setMonth(e.target.value)} style={{ padding: '0.5rem', borderRadius: 8, border: '1px solid var(--border)' }} />
          <button className="btn" disabled={busy} type="submit">
            Open
          </button>
        </form>
      </div>

      <div className="card">
        <div className="heading" style={{ marginBottom: '0.6rem' }}>History</div>
        <div style={{ display: 'grid', gap: '0.4rem' }}>
          {returns.map((r) => (
            <Link
              key={r.id}
              to={`/returns/${r.id}`}
              className="card"
              style={{ textDecoration: 'none', color: 'inherit', display: 'flex', justifyContent: 'space-between', padding: '0.6rem 0.9rem' }}
            >
              <strong>{r.month}</strong>
              <span className={`pill ${r.status === 'filed' ? 'pill-ready' : 'pill-monitoring'}`}>{r.status}</span>
            </Link>
          ))}
          {returns.length === 0 && <div style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>No returns yet.</div>}
        </div>
      </div>
    </div>
  );
}

import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { api } from '../api/client';
import { StatusPill } from '../components/StatusPill';

export function CompanyListPage() {
  const [companies, setCompanies] = useState<any[] | null>(null);
  const [showNew, setShowNew] = useState(false);
  const [form, setForm] = useState({ name: '', rcNumber: '', businessType: '', fullAddress: '' });
  const [busy, setBusy] = useState(false);

  function load() {
    api.get<any[]>('/companies').then(setCompanies);
  }
  useEffect(load, []);

  async function createCompany(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true);
    try {
      await api.post('/companies', form);
      setForm({ name: '', rcNumber: '', businessType: '', fullAddress: '' });
      setShowNew(false);
      load();
    } finally {
      setBusy(false);
    }
  }

  if (!companies) return <div>Loading…</div>;

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
        <h1 className="title">Companies</h1>
        <button className="btn" onClick={() => setShowNew((s) => !s)}>
          {showNew ? 'Cancel' : '+ New company'}
        </button>
      </div>

      {showNew && (
        <form onSubmit={createCompany} className="card" style={{ marginBottom: '1rem', display: 'grid', gap: '0.6rem', gridTemplateColumns: '1fr 1fr' }}>
          <input placeholder="Company name" required value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} style={inputStyle} />
          <input placeholder="RC number" value={form.rcNumber} onChange={(e) => setForm({ ...form, rcNumber: e.target.value })} style={inputStyle} />
          <input placeholder="Business type" value={form.businessType} onChange={(e) => setForm({ ...form, businessType: e.target.value })} style={inputStyle} />
          <input placeholder="Full address" value={form.fullAddress} onChange={(e) => setForm({ ...form, fullAddress: e.target.value })} style={inputStyle} />
          <button className="btn" disabled={busy} style={{ gridColumn: '1 / -1', justifySelf: 'start' }}>
            {busy ? 'Creating…' : 'Create company'}
          </button>
        </form>
      )}

      <div style={{ display: 'grid', gap: '0.7rem' }}>
        {companies.map((c) => (
          <Link key={c.id} to={`/companies/${c.id}`} className="card" style={{ textDecoration: 'none', color: 'inherit', display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '0.5rem' }}>
            <div>
              <div style={{ fontWeight: 700 }}>{c.name}</div>
              <div className="subtitle" style={{ fontSize: '0.8rem' }}>
                {c.businessType} {c.rcNumber ? `· ${c.rcNumber}` : ''}
              </div>
            </div>
            <StatusPill value={c.itfStatus === 'active' ? 'active' : 'expired'} label={`ITF: ${c.itfStatus}`} />
          </Link>
        ))}
      </div>
    </div>
  );
}

const inputStyle: React.CSSProperties = { padding: '0.55rem 0.7rem', borderRadius: 8, border: '1px solid var(--border)' };

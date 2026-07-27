import { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { api } from '../api/client';
import { StatusPill } from '../components/StatusPill';
import { urgencyLabel, fmtDate } from '../lib/format';

export function QuotaPositionDetailPage() {
  const { id } = useParams<{ id: string }>();
  const [pos, setPos] = useState<any | null>(null);
  const [newName, setNewName] = useState('');
  const [newQual, setNewQual] = useState('');

  function load() {
    if (!id) return;
    api.get<any>(`/quota-positions/${id}`).then(setPos);
  }
  useEffect(load, [id]);

  async function addUnderstudy(e: React.FormEvent) {
    e.preventDefault();
    if (!id || !newName) return;
    await api.post(`/quota-positions/${id}/understudies`, { fullName: newName, qualification: newQual || null });
    setNewName('');
    setNewQual('');
    load();
  }

  async function removeUnderstudy(understudyId: string) {
    await api.delete(`/understudies/${understudyId}`);
    load();
  }

  if (!pos) return <div>Loading…</div>;

  return (
    <div style={{ display: 'grid', gap: '1rem' }}>
      <div className="card">
        <Link to={`/companies/${pos.companyId}`} style={{ fontSize: '0.8rem', color: 'var(--text-muted)', textDecoration: 'none' }}>
          ← {pos.company?.name}
        </Link>
        <div style={{ display: 'flex', justifyContent: 'space-between', flexWrap: 'wrap', gap: '0.5rem', marginTop: '0.4rem' }}>
          <div>
            <h1 className="title" style={{ fontSize: '1.3rem' }}>{pos.role}</h1>
            <div className="subtitle" style={{ fontSize: '0.85rem' }}>Quota ref: {pos.quotaRef ?? '—'}</div>
          </div>
          <StatusPill value={pos.urgency} label={urgencyLabel(pos.urgency)} />
        </div>
        <div className="grid-2" style={{ marginTop: '0.75rem' }}>
          <div>Effective: {fmtDate(pos.effectiveDate)}</div>
          <div>Expiry: {pos.isPur ? 'PUR — no clock' : fmtDate(pos.expiryDate)}</div>
          <div>Utilized: {pos.utilized ? `Yes — ${pos.filledBy?.fullName}` : 'No'}</div>
          <div>Status: {pos.status}</div>
        </div>
      </div>

      <div className="card">
        <div className="heading" style={{ marginBottom: '0.6rem' }}>Nigerian understudies</div>
        <div style={{ display: 'grid', gap: '0.4rem', marginBottom: '0.75rem' }}>
          {pos.understudies.map((u: any) => (
            <div key={u.id} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '0.4rem 0.6rem', background: 'var(--grey-bg)', borderRadius: 8 }}>
              <span>
                {u.fullName} <span style={{ color: 'var(--text-muted)', fontSize: '0.8rem' }}>{u.qualification}</span>
              </span>
              <button className="btn secondary" style={{ fontSize: '0.72rem', padding: '0.2rem 0.5rem' }} onClick={() => removeUnderstudy(u.id)}>
                Remove
              </button>
            </div>
          ))}
          {pos.understudies.length === 0 && <div style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>No understudies listed.</div>}
        </div>
        <form onSubmit={addUnderstudy} style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
          <input placeholder="Full name" value={newName} onChange={(e) => setNewName(e.target.value)} style={inputStyle} />
          <input placeholder="Qualification" value={newQual} onChange={(e) => setNewQual(e.target.value)} style={inputStyle} />
          <button className="btn" type="submit">Add understudy</button>
        </form>
      </div>
    </div>
  );
}

const inputStyle: React.CSSProperties = { padding: '0.5rem 0.65rem', borderRadius: 8, border: '1px solid var(--border)' };

import { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { api } from '../api/client';
import { StatusPill } from '../components/StatusPill';
import { urgencyLabel, fmtDate } from '../lib/format';

export function ExpatriateDetailPage() {
  const { id } = useParams<{ id: string }>();
  const [expat, setExpat] = useState<any | null>(null);
  const [showNewDep, setShowNewDep] = useState(false);
  const [depForm, setDepForm] = useState({ fullName: '', relationship: 'spouse', passportNo: '', grantedDate: '', expiryDate: '' });

  function load() {
    if (!id) return;
    api.get<any>(`/expatriates/${id}`).then(setExpat);
  }
  useEffect(load, [id]);

  async function addDependant(e: React.FormEvent) {
    e.preventDefault();
    if (!id || !depForm.fullName) return;
    await api.post(`/expatriates/${id}/dependants`, {
      fullName: depForm.fullName,
      relationship: depForm.relationship,
      passportNo: depForm.passportNo || null,
      grantedDate: depForm.grantedDate || null,
      expiryDate: depForm.expiryDate || null,
    });
    setDepForm({ fullName: '', relationship: 'spouse', passportNo: '', grantedDate: '', expiryDate: '' });
    setShowNewDep(false);
    load();
  }

  if (!expat) return <div>Loading…</div>;

  return (
    <div style={{ display: 'grid', gap: '1rem' }}>
      <div className="card">
        <Link to={`/companies/${expat.companyId}`} style={{ fontSize: '0.8rem', color: 'var(--text-muted)', textDecoration: 'none' }}>
          ← back to company
        </Link>
        <div style={{ display: 'flex', justifyContent: 'space-between', flexWrap: 'wrap', gap: '0.5rem', marginTop: '0.4rem' }}>
          <div>
            <h1 className="title" style={{ fontSize: '1.3rem' }}>{expat.fullName}</h1>
            <div className="subtitle" style={{ fontSize: '0.85rem' }}>
              {expat.quotaPosition?.role ?? '—'} · {expat.nationality} · {expat.qualification}
            </div>
          </div>
          <StatusPill value={expat.urgency} label={urgencyLabel(expat.urgency)} />
        </div>
        <div className="grid-2" style={{ marginTop: '0.75rem', fontSize: '0.88rem' }}>
          <div>Passport: {expat.passportNo} (exp {fmtDate(expat.passportExpiry)})</div>
          <div>e-CERPAC: {expat.ecerpacNo}</div>
          <div>CERPAC granted: {fmtDate(expat.cerpacGrantedDate)}</div>
          <div>CERPAC expiry: {fmtDate(expat.cerpacExpiryDate)}</div>
          <div>Permit type: {expat.permitType ?? '—'}</div>
          <div>Place/town: {expat.placeTown ?? '—'}</div>
        </div>
        {expat.quotaGate?.blocked && (
          <div className="card" style={{ marginTop: '0.75rem', background: '#fdecec', border: '1px solid var(--red)', color: 'var(--red)', fontWeight: 700, fontSize: '0.85rem' }}>
            ⚠ {expat.quotaGate.message}
          </div>
        )}
      </div>

      <div className="card">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.6rem' }}>
          <div className="heading">Dependants</div>
          <button className="btn secondary" style={{ fontSize: '0.78rem' }} onClick={() => setShowNewDep((s) => !s)}>
            {showNewDep ? 'Cancel' : '+ Add dependant'}
          </button>
        </div>

        {showNewDep && (
          <form onSubmit={addDependant} style={{ display: 'grid', gap: '0.5rem', gridTemplateColumns: '1fr 1fr', marginBottom: '0.9rem' }}>
            <input placeholder="Full name" value={depForm.fullName} onChange={(e) => setDepForm({ ...depForm, fullName: e.target.value })} style={inputStyle} />
            <select value={depForm.relationship} onChange={(e) => setDepForm({ ...depForm, relationship: e.target.value })} style={inputStyle}>
              <option value="spouse">Spouse</option>
              <option value="minor">Minor</option>
              <option value="dependant parent">Dependant parent</option>
            </select>
            <input placeholder="Passport no." value={depForm.passportNo} onChange={(e) => setDepForm({ ...depForm, passportNo: e.target.value })} style={inputStyle} />
            <input type="date" placeholder="Granted" value={depForm.grantedDate} onChange={(e) => setDepForm({ ...depForm, grantedDate: e.target.value })} style={inputStyle} />
            <input type="date" placeholder="Expiry" value={depForm.expiryDate} onChange={(e) => setDepForm({ ...depForm, expiryDate: e.target.value })} style={inputStyle} />
            <button className="btn" type="submit">Save dependant</button>
          </form>
        )}

        <div style={{ display: 'grid', gap: '0.4rem' }}>
          {expat.dependants.map((d: any) => (
            <div key={d.id} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '0.5rem 0.7rem', background: 'var(--grey-bg)', borderRadius: 8, flexWrap: 'wrap', gap: '0.4rem' }}>
              <span>
                {d.fullName} <span style={{ color: 'var(--text-muted)', fontSize: '0.8rem' }}>({d.relationship})</span>
              </span>
              <span style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
                <StatusPill value={d.urgency} label={urgencyLabel(d.urgency)} />
                <span style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>exp {fmtDate(d.expiryDate)}</span>
              </span>
            </div>
          ))}
          {expat.dependants.length === 0 && <div style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>No dependants.</div>}
        </div>
      </div>
    </div>
  );
}

const inputStyle: React.CSSProperties = { padding: '0.5rem 0.65rem', borderRadius: 8, border: '1px solid var(--border)' };

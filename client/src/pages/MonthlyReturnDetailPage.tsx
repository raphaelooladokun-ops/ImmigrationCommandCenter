import { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { api, ApiError } from '../api/client';
import { fmtDate } from '../lib/format';

export function MonthlyReturnDetailPage() {
  const { id } = useParams<{ id: string }>();
  const [mr, setMr] = useState<any | null>(null);
  const [pack, setPack] = useState<any | null>(null);
  const [facts, setFacts] = useState({ nigerianSeniorCount: 0, nigerianMiddleCount: 0, nigerianJuniorCount: 0, signatoryName: '', signatoryPosition: '' });
  const [error, setError] = useState<string | null>(null);
  const [fileFlags, setFileFlags] = useState<any[] | null>(null);
  const [busy, setBusy] = useState(false);

  function load() {
    if (!id) return;
    api.get<any>(`/monthly-returns/${id}`).then((m) => {
      setMr(m);
      setFacts({
        nigerianSeniorCount: m.nigerianSeniorCount,
        nigerianMiddleCount: m.nigerianMiddleCount,
        nigerianJuniorCount: m.nigerianJuniorCount,
        signatoryName: m.signatoryName ?? '',
        signatoryPosition: m.signatoryPosition ?? '',
      });
      if (m.status === 'filed' && m.snapshotJson) setPack(m.snapshotJson);
    });
  }
  useEffect(load, [id]);

  async function saveFacts() {
    if (!id) return;
    await api.patch(`/monthly-returns/${id}`, facts);
    load();
  }

  async function generate() {
    if (!id) return;
    setBusy(true);
    setError(null);
    try {
      await saveFacts();
      const p = await api.post<any>(`/monthly-returns/${id}/generate`);
      setPack(p);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Could not generate');
    } finally {
      setBusy(false);
    }
  }

  async function file(force = false) {
    if (!id) return;
    setBusy(true);
    setError(null);
    setFileFlags(null);
    try {
      await api.post(`/monthly-returns/${id}/file`, { force });
      load();
    } catch (err) {
      if (err instanceof ApiError && err.status === 409 && err.body?.flags) {
        setFileFlags(err.body.flags);
      } else {
        setError(err instanceof ApiError ? err.message : 'Could not file');
      }
    } finally {
      setBusy(false);
    }
  }

  if (!mr) return <div>Loading…</div>;
  const isDraft = mr.status === 'draft';

  return (
    <div style={{ display: 'grid', gap: '1rem' }}>
      <Link to={`/companies/${mr.companyId}/returns`} style={{ fontSize: '0.8rem', color: 'var(--text-muted)', textDecoration: 'none' }}>
        ← all returns
      </Link>

      <div className="card">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '0.5rem' }}>
          <h1 className="title" style={{ fontSize: '1.3rem' }}>Monthly Return — {mr.month}</h1>
          <span className={`pill ${mr.status === 'filed' ? 'pill-ready' : 'pill-monitoring'}`}>{mr.status}</span>
        </div>
        {mr.status === 'filed' && (
          <div style={{ marginTop: '0.5rem', fontSize: '0.85rem', color: 'var(--text-muted)' }}>
            Filed {fmtDate(mr.filedAt)} — frozen. This is exactly what was submitted.
          </div>
        )}
      </div>

      {isDraft && (
        <div className="card">
          <div className="heading" style={{ marginBottom: '0.6rem' }}>Step 1 — this month's facts (delta capture)</div>
          <div style={{ display: 'grid', gap: '0.6rem', gridTemplateColumns: '1fr 1fr 1fr' }}>
            <label style={labelStyle}>
              Nigerians — senior
              <input type="number" min={0} value={facts.nigerianSeniorCount} onChange={(e) => setFacts({ ...facts, nigerianSeniorCount: Number(e.target.value) })} style={inputStyle} />
            </label>
            <label style={labelStyle}>
              Nigerians — middle
              <input type="number" min={0} value={facts.nigerianMiddleCount} onChange={(e) => setFacts({ ...facts, nigerianMiddleCount: Number(e.target.value) })} style={inputStyle} />
            </label>
            <label style={labelStyle}>
              Nigerians — junior
              <input type="number" min={0} value={facts.nigerianJuniorCount} onChange={(e) => setFacts({ ...facts, nigerianJuniorCount: Number(e.target.value) })} style={inputStyle} />
            </label>
            <label style={labelStyle}>
              Signatory name
              <input value={facts.signatoryName} onChange={(e) => setFacts({ ...facts, signatoryName: e.target.value })} style={inputStyle} />
            </label>
            <label style={labelStyle}>
              Signatory position
              <input value={facts.signatoryPosition} onChange={(e) => setFacts({ ...facts, signatoryPosition: e.target.value })} style={inputStyle} />
            </label>
          </div>
          <div style={{ marginTop: '0.6rem', fontSize: '0.8rem', color: 'var(--text-muted)' }}>
            Understudy changes, new CERPAC/passport numbers, and deletions are applied directly on the company's
            register (Companies → this company) before generating.
          </div>
          <button className="btn secondary" style={{ marginTop: '0.6rem' }} onClick={saveFacts}>
            Save facts
          </button>
        </div>
      )}

      {isDraft && (
        <div className="card">
          <div className="heading" style={{ marginBottom: '0.6rem' }}>Step 2 — generate</div>
          <button className="btn" disabled={busy} onClick={generate}>
            {busy ? 'Generating…' : 'Generate return'}
          </button>
          {error && <div style={{ color: 'var(--red)', fontWeight: 700, marginTop: '0.5rem' }}>{error}</div>}
        </div>
      )}

      {pack && (
        <>
          {pack.validationFlags?.length > 0 && (
            <div className="card" style={{ borderLeft: '4px solid var(--coral)' }}>
              <div className="heading" style={{ marginBottom: '0.5rem' }}>Validation flags</div>
              <div style={{ display: 'grid', gap: '0.3rem' }}>
                {pack.validationFlags.map((f: any, i: number) => (
                  <div key={i} style={{ fontSize: '0.85rem', color: f.severity === 'error' ? 'var(--red)' : 'var(--navy)' }}>
                    {f.severity === 'error' ? '⛔' : '⚠'} {f.message}
                  </div>
                ))}
              </div>
            </div>
          )}

          <div className="card">
            <div className="heading" style={{ marginBottom: '0.6rem' }}>Sheet 1 — Quota Utilization</div>
            <div style={{ overflowX: 'auto' }}>
              <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.8rem' }}>
                <thead>
                  <tr style={{ textAlign: 'left', color: 'var(--text-muted)' }}>
                    <th style={th}>#</th><th style={th}>Role</th><th style={th}>Effective</th><th style={th}>Yrs</th>
                    <th style={th}>Util</th><th style={th}>Expiry</th><th style={th}>Filling</th><th style={th}>Understudies</th>
                  </tr>
                </thead>
                <tbody>
                  {pack.quotaUtilization.map((r: any) => (
                    <tr key={r.quotaPositionId} style={{ borderTop: '1px solid var(--border)' }}>
                      <td style={td}>{r.sn}</td>
                      <td style={td}>{r.role}</td>
                      <td style={td}>{fmtDate(r.effectiveDate)}</td>
                      <td style={td}>{r.yearsValidity}</td>
                      <td style={td}>{r.numberUtilized ? 'Yes' : 'No'}</td>
                      <td style={td}>{r.isPur ? 'PUR' : fmtDate(r.expiryDate)}</td>
                      <td style={td}>{r.fillingExpatriate ? `${r.fillingExpatriate.name} (${r.fillingExpatriate.qualification ?? '—'})` : '—'}</td>
                      <td style={td}>{r.understudies.map((u: any) => u.name).join(', ') || '—'}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          <div className="card">
            <div className="heading" style={{ marginBottom: '0.6rem' }}>Sheet 2 — Visa / CERPAC Information</div>
            <div style={{ overflowX: 'auto' }}>
              <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.8rem' }}>
                <thead>
                  <tr style={{ textAlign: 'left', color: 'var(--text-muted)' }}>
                    <th style={th}>#</th><th style={th}>Name</th><th style={th}>Sex</th><th style={th}>Nationality</th>
                    <th style={th}>Passport</th><th style={th}>e-CERPAC</th><th style={th}>Position</th><th style={th}>Permit</th>
                    <th style={th}>Granted</th><th style={th}>Expiry</th>
                  </tr>
                </thead>
                <tbody>
                  {pack.visaCerpac.map((r: any) => (
                    <tr key={r.personId} style={{ borderTop: '1px solid var(--border)', background: r.personType === 'dependant' ? 'var(--grey-bg)' : undefined }}>
                      <td style={td}>{r.sn ?? ''}</td>
                      <td style={td}>{r.name}</td>
                      <td style={td}>{r.sex ?? '—'}</td>
                      <td style={td}>{r.nationality ?? '—'}</td>
                      <td style={td}>{r.passportNo ?? '—'}</td>
                      <td style={td}>{r.ecerpacNo ?? '—'}</td>
                      <td style={td}>{r.position}</td>
                      <td style={td}>{r.permitType ?? '—'}</td>
                      <td style={td}>{fmtDate(r.grantedDate)}</td>
                      <td style={td}>{fmtDate(r.expiryDate)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          <div className="card">
            <div className="heading" style={{ marginBottom: '0.6rem' }}>Sheet 3 — Summary</div>
            <div className="grid-2">
              <div>
                <div className="subtitle">Permit breakdown</div>
                <div>RP Form A: {pack.summary.permitBreakdown.RP_A}</div>
                <div>RP Form B: {pack.summary.permitBreakdown.RP_B}</div>
                <div>TWP: {pack.summary.permitBreakdown.TWP}</div>
                <div>Visitor: {pack.summary.permitBreakdown.VISITOR}</div>
                <div><strong>Total: {pack.summary.permitBreakdown.total}</strong></div>
              </div>
              <div>
                <div className="subtitle">Quota</div>
                <div>Granted: {pack.summary.quota.granted}</div>
                <div>Utilized: {pack.summary.quota.utilized}</div>
                <div>Non-utilized: {pack.summary.quota.nonUtilized}</div>
              </div>
              <div>
                <div className="subtitle">Nigerian employees</div>
                <div>Senior: {pack.summary.nigerians.senior}</div>
                <div>Middle: {pack.summary.nigerians.middle}</div>
                <div>Junior: {pack.summary.nigerians.junior}</div>
                <div><strong>Total: {pack.summary.nigerians.total}</strong></div>
              </div>
              <div>
                <div className="subtitle">Signatory</div>
                <div>{pack.summary.signatoryName || '—'}</div>
                <div>{pack.summary.signatoryPosition || '—'}</div>
              </div>
            </div>
          </div>

          {isDraft && (
            <div className="card">
              <div className="heading" style={{ marginBottom: '0.6rem' }}>Step 3 — file</div>
              <button className="btn" disabled={busy} onClick={() => file(false)}>
                {busy ? 'Filing…' : 'Mark filed'}
              </button>
              {fileFlags && (
                <div style={{ marginTop: '0.75rem' }}>
                  <div style={{ color: 'var(--red)', fontWeight: 700, marginBottom: '0.4rem' }}>
                    Validation errors must be resolved before filing:
                  </div>
                  {fileFlags.map((f, i) => (
                    <div key={i} style={{ fontSize: '0.85rem', color: 'var(--red)' }}>⛔ {f.message}</div>
                  ))}
                  <button className="btn danger" style={{ marginTop: '0.6rem' }} onClick={() => file(true)}>
                    File anyway
                  </button>
                </div>
              )}
            </div>
          )}
        </>
      )}
    </div>
  );
}

const th: React.CSSProperties = { padding: '0.4rem 0.5rem', fontWeight: 700, fontSize: '0.72rem' };
const td: React.CSSProperties = { padding: '0.4rem 0.5rem' };
const inputStyle: React.CSSProperties = { padding: '0.45rem 0.6rem', borderRadius: 8, border: '1px solid var(--border)', marginTop: 4 };
const labelStyle: React.CSSProperties = { display: 'flex', flexDirection: 'column', fontSize: '0.8rem', color: 'var(--text-muted)', fontWeight: 700 };

import { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { api } from '../api/client';
import { StatusPill } from '../components/StatusPill';
import { urgencyLabel, fmtDate } from '../lib/format';
import { NewJobControl } from '../components/NewJobControl';

export function CompanyDetailPage() {
  const { id } = useParams<{ id: string }>();
  const [company, setCompany] = useState<any | null>(null);
  const [jobs, setJobs] = useState<any[] | null>(null);

  function load() {
    if (!id) return;
    api.get<any>(`/companies/${id}`).then(setCompany);
    api.get<any[]>(`/jobs?companyId=${id}`).then(setJobs);
  }
  useEffect(load, [id]);

  async function toggleItf() {
    if (!company) return;
    const next = company.itfStatus === 'active' ? 'expired' : 'active';
    await api.patch(`/companies/${id}`, { itfStatus: next });
    load();
  }

  if (!company) return <div>Loading…</div>;

  return (
    <div style={{ display: 'grid', gap: '1rem' }}>
      <div className="card">
        <div style={{ display: 'flex', justifyContent: 'space-between', flexWrap: 'wrap', gap: '0.75rem' }}>
          <div>
            <h1 className="title" style={{ fontSize: '1.4rem' }}>{company.name}</h1>
            <div className="subtitle" style={{ fontSize: '0.85rem' }}>{company.businessType}</div>
            <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginTop: 4 }}>{company.fullAddress}</div>
          </div>
          <div style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
            <StatusPill value={company.itfStatus === 'active' ? 'active' : 'expired'} label={`ITF: ${company.itfStatus}`} />
            <button className="btn secondary" style={{ fontSize: '0.75rem', padding: '0.3rem 0.6rem' }} onClick={toggleItf}>
              Toggle ITF
            </button>
            <Link to={`/companies/${id}/returns`} className="btn" style={{ textDecoration: 'none' }}>
              Monthly Returns
            </Link>
          </div>
        </div>
      </div>

      <div className="card">
        <div className="heading" style={{ marginBottom: '0.6rem' }}>Quota Positions ({company.quotaPositions.length})</div>
        <div style={{ overflowX: 'auto' }}>
          <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.85rem' }}>
            <thead>
              <tr style={{ textAlign: 'left', color: 'var(--text-muted)' }}>
                <th style={th}>Role</th>
                <th style={th}>Quota Ref</th>
                <th style={th}>Effective</th>
                <th style={th}>Expiry</th>
                <th style={th}>Status</th>
                <th style={th}>Filling</th>
                <th style={th}>Understudies</th>
                <th style={th}></th>
              </tr>
            </thead>
            <tbody>
              {company.quotaPositions.map((p: any) => (
                <tr key={p.id} style={{ borderTop: '1px solid var(--border)' }}>
                  <td style={td}>
                    <Link to={`/positions/${p.id}`} style={{ fontWeight: 700, textDecoration: 'none', color: 'var(--navy)' }}>
                      {p.role}
                    </Link>
                    {p.status === 'vacated_not_freed' && (
                      <div>
                        <span className="pill pill-neutral" style={{ fontSize: '0.68rem' }}>vacated, not freed</span>
                      </div>
                    )}
                  </td>
                  <td style={td}>{p.quotaRef ?? '—'}</td>
                  <td style={td}>{fmtDate(p.effectiveDate)}</td>
                  <td style={td}>{p.isPur ? '—' : fmtDate(p.expiryDate)}</td>
                  <td style={td}>
                    <StatusPill value={p.urgency} label={urgencyLabel(p.urgency)} />
                  </td>
                  <td style={td}>{p.filledBy ? p.filledBy.fullName : <span style={{ color: 'var(--text-muted)' }}>vacant</span>}</td>
                  <td style={td}>{p.understudies.length}</td>
                  <td style={td}>
                    <NewJobControl companyId={company.id} subjectType="quota_position" subjectId={p.id} onCreated={load} />
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <div className="card">
        <div className="heading" style={{ marginBottom: '0.6rem' }}>Expatriates ({company.expatriates.length})</div>
        <div style={{ display: 'grid', gap: '0.6rem' }}>
          {company.expatriates.map((e: any) => (
            <div key={e.id} className="card" style={{ background: 'var(--grey-bg)' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', flexWrap: 'wrap', gap: '0.5rem' }}>
                <div>
                  <Link to={`/expatriates/${e.id}`} style={{ fontWeight: 700, textDecoration: 'none', color: 'var(--navy)' }}>
                    {e.fullName}
                  </Link>
                  <div className="subtitle" style={{ fontSize: '0.78rem' }}>
                    {e.quotaPosition?.role ?? '—'} · {e.nationality} · CERPAC {e.ecerpacNo ?? '—'}
                  </div>
                </div>
                <div style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
                  <StatusPill value={e.urgency} label={urgencyLabel(e.urgency)} />
                  <span style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>exp {fmtDate(e.cerpacExpiryDate)}</span>
                  <NewJobControl companyId={company.id} subjectType="expatriate" subjectId={e.id} onCreated={load} />
                </div>
              </div>
              {e.dependants?.length > 0 && (
                <div style={{ marginTop: '0.5rem', paddingLeft: '0.75rem', borderLeft: '2px solid var(--border)' }}>
                  {e.dependants.map((d: any) => (
                    <div key={d.id} style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.8rem', padding: '0.15rem 0' }}>
                      <span>
                        {d.fullName} <span style={{ color: 'var(--text-muted)' }}>({d.relationship})</span>
                      </span>
                      <span style={{ color: 'var(--text-muted)' }}>exp {fmtDate(d.expiryDate)}</span>
                    </div>
                  ))}
                </div>
              )}
            </div>
          ))}
        </div>
      </div>

      <div className="card">
        <div className="heading" style={{ marginBottom: '0.6rem' }}>Jobs ({jobs?.length ?? 0})</div>
        <div style={{ display: 'grid', gap: '0.4rem' }}>
          {jobs?.map((j) => (
            <Link
              key={j.id}
              to={`/jobs/${j.id}`}
              className="card"
              style={{ textDecoration: 'none', color: 'inherit', display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '0.6rem 0.9rem' }}
            >
              <span>
                <strong>{j.jobTypeLabel}</strong>{' '}
                <span style={{ color: 'var(--text-muted)', fontSize: '0.82rem' }}>
                  {j.subjectType === 'expatriate' ? j.expatriate?.fullName : j.quotaPosition?.role}
                </span>
              </span>
              <span style={{ display: 'flex', gap: '0.4rem' }}>
                {j.blocked && <span className="pill pill-expired">Blocked</span>}
                <StatusPill value={j.readiness} label={`${j.readinessPct}%`} />
              </span>
            </Link>
          ))}
          {jobs?.length === 0 && <div style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>No jobs yet.</div>}
        </div>
      </div>
    </div>
  );
}

const th: React.CSSProperties = { padding: '0.4rem 0.5rem', fontWeight: 700, fontSize: '0.78rem' };
const td: React.CSSProperties = { padding: '0.5rem' };

import { useEffect, useState } from 'react';
import { api } from '../api/client';
import { StatusPill } from '../components/StatusPill';
import { urgencyLabel, fmtDate } from '../lib/format';

export function ClientHome() {
  const [company, setCompany] = useState<any | null>(null);
  const [jobs, setJobs] = useState<any[] | null>(null);

  useEffect(() => {
    api.get<any[]>('/companies').then(async (companies) => {
      const c = companies[0];
      if (!c) return;
      const full = await api.get<any>(`/companies/${c.id}`);
      setCompany(full);
      const j = await api.get<any[]>(`/jobs?companyId=${c.id}`);
      setJobs(j);
    });
  }, []);

  if (!company) return <div>Loading…</div>;

  const outstanding =
    jobs?.flatMap((j) =>
      (j.docItems ?? [])
        .filter((d: any) => d.waitingOnClient && !d.received)
        .map((d: any) => ({ ...d, jobLabel: j.jobTypeLabel, subject: j.subjectType === 'expatriate' ? j.expatriate?.fullName : j.quotaPosition?.role, expiry: j.track === 'cerpac' ? j.expatriate?.cerpacExpiryDate : j.quotaPosition?.expiryDate })),
    ) ?? [];

  const upcoming = [
    ...company.quotaPositions.filter((p: any) => p.expiring).map((p: any) => ({ name: p.role, kind: 'Quota position', urgency: p.urgency, expiry: p.expiryDate })),
    ...company.expatriates.filter((e: any) => e.expiring).map((e: any) => ({ name: e.fullName, kind: 'CERPAC', urgency: e.urgency, expiry: e.cerpacExpiryDate })),
  ];

  return (
    <div style={{ display: 'grid', gap: '1rem' }}>
      <div className="card">
        <h1 className="title" style={{ fontSize: '1.4rem' }}>{company.name}</h1>
        <div className="subtitle" style={{ fontSize: '0.85rem' }}>{company.businessType}</div>
      </div>

      {outstanding.length > 0 && (
        <div className="card" style={{ borderLeft: '4px solid var(--coral)' }}>
          <div className="heading" style={{ marginBottom: '0.6rem' }}>What we're waiting on from you</div>
          <div style={{ display: 'grid', gap: '0.4rem' }}>
            {outstanding.map((d) => (
              <div key={d.id} style={{ display: 'flex', justifyContent: 'space-between', padding: '0.5rem 0.7rem', background: 'var(--grey-bg)', borderRadius: 8, flexWrap: 'wrap', gap: '0.4rem' }}>
                <span>
                  <strong>{d.name}</strong> <span style={{ color: 'var(--text-muted)', fontSize: '0.8rem' }}>— {d.jobLabel} ({d.subject})</span>
                  {d.remark && <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>{d.remark}</div>}
                </span>
                <span style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>needed by {fmtDate(d.expiry)}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      <div className="card">
        <div className="heading" style={{ marginBottom: '0.6rem' }}>Upcoming expiries</div>
        <div style={{ display: 'grid', gap: '0.4rem' }}>
          {upcoming.map((u, i) => (
            <div key={i} style={{ display: 'flex', justifyContent: 'space-between', padding: '0.4rem 0.6rem' }}>
              <span>{u.name} <span style={{ color: 'var(--text-muted)', fontSize: '0.8rem' }}>({u.kind})</span></span>
              <span style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
                <StatusPill value={u.urgency} label={urgencyLabel(u.urgency)} />
                <span style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>{fmtDate(u.expiry)}</span>
              </span>
            </div>
          ))}
          {upcoming.length === 0 && <div style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>Nothing expiring soon.</div>}
        </div>
      </div>

      <div className="card">
        <div className="heading" style={{ marginBottom: '0.6rem' }}>Your quota positions</div>
        <div style={{ display: 'grid', gap: '0.4rem' }}>
          {company.quotaPositions.map((p: any) => (
            <div key={p.id} style={{ display: 'flex', justifyContent: 'space-between', padding: '0.4rem 0.6rem' }}>
              <span>{p.role}</span>
              <StatusPill value={p.urgency} label={urgencyLabel(p.urgency)} />
            </div>
          ))}
        </div>
      </div>

      <div className="card">
        <div className="heading" style={{ marginBottom: '0.6rem' }}>Your people</div>
        <div style={{ display: 'grid', gap: '0.4rem' }}>
          {company.expatriates.map((e: any) => (
            <div key={e.id} style={{ display: 'flex', justifyContent: 'space-between', padding: '0.4rem 0.6rem' }}>
              <span>{e.fullName} <span style={{ color: 'var(--text-muted)', fontSize: '0.8rem' }}>({e.quotaPosition?.role ?? '—'})</span></span>
              <StatusPill value={e.urgency} label={urgencyLabel(e.urgency)} />
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

import { useEffect, useState } from 'react';
import { api } from '../api/client';
import { JobCard } from '../components/JobCard';
import { fmtDate } from '../lib/format';
import { Link } from 'react-router-dom';

export function PrincipalHome() {
  const [data, setData] = useState<any | null>(null);

  useEffect(() => {
    api.get<any>('/principal/overview').then(setData);
  }, []);

  if (!data) return <div>Loading…</div>;

  return (
    <div style={{ display: 'grid', gap: '1rem' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '0.5rem' }}>
        <h1 className="title">Principal Oversight</h1>
        <div className="pill pill-expired" style={{ fontSize: '0.9rem', padding: '0.4rem 0.9rem' }}>
          {data.redCellCount} red-cell across the whole book ({data.totalJobs} jobs total)
        </div>
      </div>

      <div className="grid-2">
        <div className="card">
          <div className="heading" style={{ marginBottom: '0.6rem' }}>By company</div>
          <div style={{ display: 'grid', gap: '0.35rem' }}>
            {data.byCompany.map((c: any) => (
              <Link key={c.companyId} to={`/companies/${c.companyId}`} style={{ display: 'flex', justifyContent: 'space-between', textDecoration: 'none', color: 'inherit', padding: '0.4rem 0.5rem', borderRadius: 6 }}>
                <span>{c.companyName}</span>
                <span>
                  {c.redCell > 0 && <span className="pill pill-expired" style={{ marginRight: 6 }}>{c.redCell}</span>}
                  <span style={{ color: 'var(--text-muted)', fontSize: '0.8rem' }}>{c.total} jobs</span>
                </span>
              </Link>
            ))}
          </div>
        </div>

        <div className="card">
          <div className="heading" style={{ marginBottom: '0.6rem' }}>Positions vacated, not freed</div>
          <div style={{ display: 'grid', gap: '0.35rem' }}>
            {data.vacatedNotFreedPositions.map((p: any) => (
              <div key={p.id} style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.85rem' }}>
                <span>{p.role} — {p.company?.name}</span>
                <span style={{ color: 'var(--text-muted)' }}>since {fmtDate(p.updatedAt)}</span>
              </div>
            ))}
            {data.vacatedNotFreedPositions.length === 0 && <div style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>None.</div>}
          </div>
        </div>
      </div>

      <div className="card">
        <div className="heading" style={{ marginBottom: '0.6rem' }}>Red-cell jobs</div>
        {data.redCellJobs.length === 0 ? (
          <div style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>None right now.</div>
        ) : (
          data.redCellJobs.map((j: any) => <JobCard key={j.id} job={j} />)
        )}
      </div>

      <div className="card">
        <div className="heading" style={{ marginBottom: '0.6rem' }}>Jobs in Query</div>
        {data.jobsInQuery.length === 0 ? (
          <div style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>None right now.</div>
        ) : (
          data.jobsInQuery.map((j: any) => <JobCard key={j.id} job={j} />)
        )}
      </div>
    </div>
  );
}

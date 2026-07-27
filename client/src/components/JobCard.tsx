import { Link } from 'react-router-dom';
import { StatusPill } from './StatusPill';
import { ReadinessBar } from './ReadinessBar';
import { urgencyLabel, fmtDate } from '../lib/format';

export function JobCard({ job }: { job: any }) {
  const expiryDate =
    job.track === 'cerpac' ? job.expatriate?.cerpacExpiryDate : job.quotaPosition?.expiryDate;
  const subjectName =
    job.subjectType === 'expatriate' ? job.expatriate?.fullName : job.quotaPosition?.role ?? job.company?.name;

  return (
    <Link
      to={`/jobs/${job.id}`}
      className="card"
      style={{ display: 'block', textDecoration: 'none', color: 'inherit', marginBottom: '0.6rem' }}
    >
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: '0.5rem' }}>
        <div>
          <div style={{ fontWeight: 700 }}>{subjectName}</div>
          <div className="subtitle" style={{ fontSize: '0.8rem' }}>
            {job.jobTypeLabel} · {job.company?.name}
          </div>
        </div>
        <StatusPill value={job.urgency} label={urgencyLabel(job.urgency)} />
      </div>
      <div style={{ marginTop: '0.6rem' }}>
        <ReadinessBar pct={job.readinessPct} />
      </div>
      <div style={{ display: 'flex', justifyContent: 'space-between', marginTop: '0.4rem', fontSize: '0.78rem', color: 'var(--text-muted)' }}>
        <span>Expiry: {fmtDate(expiryDate)}</span>
        {job.blocked && <span style={{ color: 'var(--red)', fontWeight: 700 }}>⚠ Gate blocked</span>}
      </div>
    </Link>
  );
}

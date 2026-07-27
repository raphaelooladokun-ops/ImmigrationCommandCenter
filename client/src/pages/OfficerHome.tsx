import { useEffect, useState } from 'react';
import { api } from '../api/client';
import { JobCard } from '../components/JobCard';

interface Buckets {
  ready_due: any[];
  ready_not_due: any[];
  not_ready_expiring: any[];
  not_ready_time_left: any[];
}

function Quadrant({ title, hint, color, jobs }: { title: string; hint: string; color: string; jobs: any[] }) {
  return (
    <div className="card" style={{ borderTop: `4px solid ${color}`, minHeight: 220 }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'baseline' }}>
        <div className="heading">{title}</div>
        <span className="subtitle" style={{ fontSize: '0.78rem' }}>{jobs.length}</span>
      </div>
      <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)', marginBottom: '0.7rem' }}>{hint}</div>
      {jobs.length === 0 ? (
        <div style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>Nothing here.</div>
      ) : (
        <div style={{ maxHeight: 420, overflowY: 'auto' }}>
          {jobs.map((j) => (
            <JobCard key={j.id} job={j} />
          ))}
        </div>
      )}
    </div>
  );
}

export function OfficerHome() {
  const [data, setData] = useState<{ redCellCount: number; buckets: Buckets } | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .get<{ redCellCount: number; buckets: Buckets }>('/jobs/triage')
      .then(setData)
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <div>Loading triage grid…</div>;
  if (!data) return <div>Could not load.</div>;

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem', flexWrap: 'wrap', gap: '0.5rem' }}>
        <h1 className="title">Triage</h1>
        {data.redCellCount > 0 && (
          <div className="pill pill-expired" style={{ fontSize: '0.9rem', padding: '0.4rem 0.9rem' }}>
            {data.redCellCount} job{data.redCellCount === 1 ? '' : 's'} need escalation now
          </div>
        )}
      </div>
      <div className="grid-2">
        <Quadrant
          title="Not ready & expiring"
          hint="Escalate — overstay risk"
          color="var(--red)"
          jobs={data.buckets.not_ready_expiring}
        />
        <Quadrant title="Ready & due" hint="Submit now" color="var(--teal)" jobs={data.buckets.ready_due} />
        <Quadrant
          title="Not ready — time left"
          hint="Chase documents"
          color="var(--amber)"
          jobs={data.buckets.not_ready_time_left}
        />
        <Quadrant
          title="Ready — not due"
          hint="File when the window opens"
          color="var(--navy-tint)"
          jobs={data.buckets.ready_not_due}
        />
      </div>
    </div>
  );
}

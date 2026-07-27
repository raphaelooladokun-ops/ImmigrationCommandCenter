import { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { api, ApiError } from '../api/client';
import { StatusPill } from '../components/StatusPill';
import { ReadinessBar } from '../components/ReadinessBar';
import { StageTracker } from '../components/StageTracker';
import { urgencyLabel } from '../lib/format';

export function JobDetailPage() {
  const { id } = useParams<{ id: string }>();
  const [job, setJob] = useState<any | null>(null);
  const [note, setNote] = useState('');
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  function load() {
    if (!id) return;
    api.get<any>(`/jobs/${id}`).then((j) => {
      setJob(j);
      setNote(j.queryNote ?? '');
    });
  }
  useEffect(load, [id]);

  async function toggleDoc(docItemId: string, field: string, value: boolean) {
    if (!id) return;
    await api.patch(`/jobs/${id}/doc-items/${docItemId}`, { [field]: value });
    load();
  }

  async function advance(toStage?: string) {
    if (!id) return;
    setError(null);
    setBusy(true);
    try {
      await api.post(`/jobs/${id}/advance`, toStage ? { toStage, note } : {});
      load();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Could not advance stage');
    } finally {
      setBusy(false);
    }
  }

  async function saveNote() {
    if (!id) return;
    await api.patch(`/jobs/${id}`, { queryNote: note });
    load();
  }

  if (!job) return <div>Loading…</div>;

  const subjectName = job.subjectType === 'expatriate' ? job.expatriate?.fullName : job.quotaPosition?.role;
  const isQuotaTrack = job.track === 'quota';

  return (
    <div style={{ display: 'grid', gap: '1rem' }}>
      <div className="card">
        <Link to={`/companies/${job.companyId}`} style={{ fontSize: '0.8rem', color: 'var(--text-muted)', textDecoration: 'none' }}>
          ← {job.company?.name}
        </Link>
        <div style={{ display: 'flex', justifyContent: 'space-between', flexWrap: 'wrap', gap: '0.6rem', marginTop: '0.4rem' }}>
          <div>
            <h1 className="title" style={{ fontSize: '1.3rem' }}>{job.jobTypeLabel}</h1>
            <div className="subtitle" style={{ fontSize: '0.85rem' }}>{subjectName}</div>
          </div>
          <StatusPill value={job.urgency} label={urgencyLabel(job.urgency)} />
        </div>
        {job.gates?.length > 0 && (
          <div style={{ marginTop: '0.75rem' }}>
            {job.gates.map((g: any, i: number) => (
              <div key={i} className="card" style={{ background: '#fdecec', border: '1px solid var(--red)', color: 'var(--red)', fontWeight: 700, fontSize: '0.85rem', marginBottom: '0.4rem' }}>
                ⚠ {g.message}
              </div>
            ))}
          </div>
        )}
      </div>

      <div className="card">
        <div className="heading" style={{ marginBottom: '0.7rem' }}>Stage tracker</div>
        <StageTracker track={job.track} currentStage={job.stage} />
        <div style={{ display: 'flex', gap: '0.5rem', marginTop: '1rem', flexWrap: 'wrap' }}>
          <button className="btn" disabled={busy} onClick={() => advance()}>
            Advance to next stage
          </button>
          {isQuotaTrack && job.stage === 'ministry_review' && (
            <button className="btn secondary" disabled={busy} onClick={() => advance('query')}>
              Send to Query
            </button>
          )}
          {job.stage === 'query' && (
            <button className="btn secondary" disabled={busy} onClick={() => advance('document_collection')}>
              Resume from Query
            </button>
          )}
        </div>
        {error && <div style={{ color: 'var(--red)', fontWeight: 700, fontSize: '0.85rem', marginTop: '0.5rem' }}>{error}</div>}
      </div>

      <div className="card">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.6rem' }}>
          <div className="heading">Checklist</div>
          <ReadinessBar pct={job.readinessPct} />
        </div>
        <div style={{ display: 'grid', gap: '0.4rem' }}>
          {job.docItems.map((doc: any) => (
            <div key={doc.id} className="card" style={{ padding: '0.5rem 0.75rem', display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '0.4rem' }}>
              <label style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', cursor: 'pointer' }}>
                <input type="checkbox" checked={doc.received} onChange={(e) => toggleDoc(doc.id, 'received', e.target.checked)} />
                <span style={{ textDecoration: doc.received ? 'line-through' : 'none', color: doc.received ? 'var(--text-muted)' : 'var(--navy)' }}>
                  {doc.name}
                </span>
              </label>
              <label style={{ display: 'flex', alignItems: 'center', gap: '0.35rem', fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                <input type="checkbox" checked={doc.waitingOnClient} onChange={(e) => toggleDoc(doc.id, 'waitingOnClient', e.target.checked)} />
                waiting on client
              </label>
            </div>
          ))}
        </div>
      </div>

      <div className="card">
        <div className="heading" style={{ marginBottom: '0.5rem' }}>Query / rejection note</div>
        <textarea
          value={note}
          onChange={(e) => setNote(e.target.value)}
          rows={3}
          style={{ width: '100%', padding: '0.6rem', borderRadius: 8, border: '1px solid var(--border)', fontFamily: 'var(--font-body)' }}
          placeholder="Ministry query, rejection reason, or internal note…"
        />
        <button className="btn secondary" style={{ marginTop: '0.5rem' }} onClick={saveNote}>
          Save note
        </button>
      </div>
    </div>
  );
}

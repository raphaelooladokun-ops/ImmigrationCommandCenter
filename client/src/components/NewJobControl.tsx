import { useState } from 'react';
import { useJobTypes } from '../lib/useJobTypes';
import { api } from '../api/client';

export function NewJobControl({
  companyId,
  subjectType,
  subjectId,
  onCreated,
}: {
  companyId: string;
  subjectType: 'quota_position' | 'expatriate';
  subjectId: string;
  onCreated: () => void;
}) {
  const jobTypes = useJobTypes();
  const [open, setOpen] = useState(false);
  const [jobType, setJobType] = useState('');
  const [busy, setBusy] = useState(false);

  const options = jobTypes
    ? Object.entries(jobTypes).filter(([, cfg]) => cfg.subjectType === subjectType)
    : [];

  async function create() {
    if (!jobType) return;
    setBusy(true);
    try {
      const body: any = { jobType, companyId };
      if (subjectType === 'quota_position') body.quotaPositionId = subjectId;
      if (subjectType === 'expatriate') body.expatriateId = subjectId;
      await api.post('/jobs', body);
      setOpen(false);
      setJobType('');
      onCreated();
    } finally {
      setBusy(false);
    }
  }

  if (!open) {
    return (
      <button className="btn secondary" style={{ fontSize: '0.75rem', padding: '0.3rem 0.6rem' }} onClick={() => setOpen(true)}>
        + New job
      </button>
    );
  }

  return (
    <div style={{ display: 'flex', gap: '0.4rem', alignItems: 'center' }}>
      <select value={jobType} onChange={(e) => setJobType(e.target.value)} style={{ padding: '0.35rem', borderRadius: 6, border: '1px solid var(--border)', fontSize: '0.8rem' }}>
        <option value="">Choose job type…</option>
        {options.map(([key, cfg]) => (
          <option key={key} value={key}>
            {cfg.label}
          </option>
        ))}
      </select>
      <button className="btn" style={{ fontSize: '0.75rem', padding: '0.35rem 0.6rem' }} disabled={!jobType || busy} onClick={create}>
        {busy ? '…' : 'Create'}
      </button>
      <button className="btn secondary" style={{ fontSize: '0.75rem', padding: '0.35rem 0.6rem' }} onClick={() => setOpen(false)}>
        ×
      </button>
    </div>
  );
}

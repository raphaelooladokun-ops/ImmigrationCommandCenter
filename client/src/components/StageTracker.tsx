import { stageLabel } from '../lib/format';

const SEQUENCES: Record<string, string[]> = {
  cerpac: ['document_collection', 'portal_upload', 'payment', 'biometrics', 'approval'],
  quota: ['document_collection', 'portal_upload', 'ministry_review', 'approval'],
};

export function StageTracker({ track, currentStage }: { track: 'cerpac' | 'quota'; currentStage: string }) {
  const sequence = SEQUENCES[track];
  const isQuery = currentStage === 'query';
  const currentIdx = sequence.indexOf(currentStage);

  return (
    <div>
      <div style={{ display: 'flex', alignItems: 'center' }}>
        {sequence.map((stage, i) => {
          const done = !isQuery && i < currentIdx;
          const active = !isQuery && i === currentIdx;
          return (
            <div key={stage} style={{ display: 'flex', alignItems: 'center', flex: i < sequence.length - 1 ? 1 : undefined }}>
              <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 4, minWidth: 90 }}>
                <div
                  style={{
                    width: 26,
                    height: 26,
                    borderRadius: '50%',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    fontSize: '0.75rem',
                    fontWeight: 700,
                    color: done || active ? 'white' : 'var(--navy-tint)',
                    background: done ? 'var(--teal)' : active ? 'var(--navy)' : '#dce3ea',
                  }}
                >
                  {i + 1}
                </div>
                <span style={{ fontSize: '0.72rem', textAlign: 'center', color: active ? 'var(--navy)' : 'var(--text-muted)', fontWeight: active ? 700 : 400 }}>
                  {stageLabel(stage)}
                </span>
              </div>
              {i < sequence.length - 1 && (
                <div style={{ flex: 1, height: 2, background: done ? 'var(--teal)' : '#dce3ea', marginBottom: 18 }} />
              )}
            </div>
          );
        })}
      </div>
      {isQuery && (
        <div style={{ marginTop: '0.6rem' }}>
          <span className="pill pill-renewal_due">Looped back — in Query</span>
        </div>
      )}
    </div>
  );
}

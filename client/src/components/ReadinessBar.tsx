export function ReadinessBar({ pct }: { pct: number }) {
  const color = pct >= 100 ? 'var(--teal)' : pct >= 90 ? 'var(--teal)' : pct >= 60 ? 'var(--amber)' : 'var(--red)';
  return (
    <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
      <div style={{ flex: 1, height: 8, borderRadius: 999, background: '#e1e6ec', overflow: 'hidden' }}>
        <div style={{ width: `${Math.min(pct, 100)}%`, height: '100%', background: color, transition: 'width 0.2s' }} />
      </div>
      <span style={{ fontSize: '0.8rem', fontWeight: 700, color: 'var(--navy)', minWidth: 34, textAlign: 'right' }}>
        {pct}%
      </span>
    </div>
  );
}

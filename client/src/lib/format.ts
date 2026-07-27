export function fmtDate(iso: string | null | undefined): string {
  if (!iso) return '—';
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return '—';
  return d.toLocaleDateString('en-GB', { day: '2-digit', month: 'short', year: 'numeric', timeZone: 'UTC' });
}

const URGENCY_LABELS: Record<string, string> = {
  expired: 'Expired',
  urgent: 'Urgent',
  immediate_prep: 'Immediate prep',
  renewal_soon: 'Renewal soon',
  upcoming: 'Upcoming',
  monitoring: 'Monitoring',
  pur: 'PUR',
  renewal_due: 'Renewal due',
  reminder_90: '90-day reminder',
  reminder_60: '60-day reminder',
  reminder_30: '30-day reminder',
};

export function urgencyLabel(u: string): string {
  return URGENCY_LABELS[u] ?? u;
}

const READINESS_LABELS: Record<string, string> = {
  ready: 'Ready',
  almost_ready: 'Almost ready',
  in_progress: 'In progress',
  not_ready: 'Not ready',
};

export function readinessLabel(r: string): string {
  return READINESS_LABELS[r] ?? r;
}

const STAGE_LABELS: Record<string, string> = {
  document_collection: 'Document collection',
  portal_upload: 'Portal upload',
  payment: 'Payment',
  biometrics: 'Biometrics',
  ministry_review: 'Ministry review',
  query: 'Query',
  approval: 'Approval',
};

export function stageLabel(s: string): string {
  return STAGE_LABELS[s] ?? s;
}

const QUADRANT_LABELS: Record<string, string> = {
  ready_due: 'Ready — submit now',
  ready_not_due: 'Ready — not due yet',
  not_ready_expiring: 'Not ready & expiring — escalate',
  not_ready_time_left: 'Not ready — time left',
};

export function quadrantLabel(q: string): string {
  return QUADRANT_LABELS[q] ?? q;
}

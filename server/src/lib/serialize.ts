import {
  cerpacUrgency,
  quotaUrgency,
  isCerpacExpiring,
  isQuotaExpiring,
  readinessPct,
  readinessLevel,
  triageQuadrant,
  checkQuotaGate,
  checkItfGate,
  checkNsitfGate,
} from './derived';
import { JOB_TYPES, NSITF_GATE_ENABLED } from './jobTypes';

export function serializeQuotaPosition(pos: any, today: Date = new Date()) {
  const urgency = quotaUrgency(pos.expiryDate, pos.isPur, today);
  const expiring = isQuotaExpiring(urgency);
  const activeExpat = (pos.expatriates ?? []).find((e: any) => e.status === 'active') ?? null;
  return {
    ...pos,
    urgency,
    expiring,
    utilized: !!activeExpat,
    filledBy: activeExpat ? { id: activeExpat.id, fullName: activeExpat.fullName } : null,
  };
}

export function serializeExpatriate(expat: any, today: Date = new Date()) {
  const urgency = cerpacUrgency(expat.cerpacExpiryDate, today);
  const expiring = isCerpacExpiring(urgency);
  const gate = expat.quotaPosition
    ? checkQuotaGate(expat.quotaPosition.expiryDate, expat.quotaPosition.isPur, today)
    : { blocked: false };
  return { ...expat, urgency, expiring, quotaGate: gate };
}

export function serializeDependant(dep: any, today: Date = new Date()) {
  const urgency = cerpacUrgency(dep.expiryDate, today);
  const expiring = isCerpacExpiring(urgency);
  return { ...dep, urgency, expiring };
}

export function serializeJob(job: any, today: Date = new Date()) {
  const config = JOB_TYPES[job.jobType];
  const docItems = job.docItems ?? [];
  const required = docItems.length;
  const received = docItems.filter((d: any) => d.received).length;
  const pct = readinessPct(received, required);
  const readiness = readinessLevel(pct);

  let urgency: string = 'upcoming';
  let expiring = false;
  if (config.track === 'cerpac') {
    const expiryDate = job.expatriate?.cerpacExpiryDate ?? null;
    urgency = cerpacUrgency(expiryDate, today);
    expiring = isCerpacExpiring(urgency as any);
  } else if (job.quotaPosition) {
    urgency = quotaUrgency(job.quotaPosition.expiryDate, job.quotaPosition.isPur, today);
    expiring = isQuotaExpiring(urgency as any);
  }

  const quadrant = triageQuadrant(pct, expiring);

  const gates: Array<{ type: string; blocked: boolean; message?: string }> = [];
  if (config.quotaGate && job.expatriate?.quotaPosition) {
    const g = checkQuotaGate(
      job.expatriate.quotaPosition.expiryDate,
      job.expatriate.quotaPosition.isPur,
      today,
    );
    if (g.blocked) gates.push({ type: 'quota', blocked: true, message: g.message });
  }
  if (config.itfGate && job.company) {
    const g = checkItfGate(job.company.itfStatus, true);
    if (g.blocked) gates.push({ type: 'itf', blocked: true, message: g.message });
  }
  if (config.nsitfGate && job.company) {
    const g = checkNsitfGate(job.company.nsitfStatus, NSITF_GATE_ENABLED);
    if (g.blocked) gates.push({ type: 'nsitf', blocked: true, message: g.message });
  }

  return {
    ...job,
    jobTypeLabel: config.label,
    track: config.track,
    readinessPct: pct,
    readiness,
    urgency,
    expiring,
    quadrant,
    gates,
    blocked: gates.length > 0,
  };
}

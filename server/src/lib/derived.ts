// Derived status engine (§5). Nothing here is ever persisted — every status
// the user sees is computed on read from stored dates and doc counts.

export type CerpacUrgency =
  | 'expired'
  | 'urgent'
  | 'immediate_prep'
  | 'renewal_soon'
  | 'upcoming'
  | 'monitoring';

export type QuotaUrgency =
  | 'pur'
  | 'expired'
  | 'renewal_due'
  | 'reminder_90'
  | 'reminder_60'
  | 'reminder_30'
  | 'upcoming';

export type ReadinessLevel = 'ready' | 'almost_ready' | 'in_progress' | 'not_ready';

const DAY_MS = 24 * 60 * 60 * 1000;

function daysBetween(from: Date, to: Date): number {
  const a = Date.UTC(from.getFullYear(), from.getMonth(), from.getDate());
  const b = Date.UTC(to.getFullYear(), to.getMonth(), to.getDate());
  return Math.round((b - a) / DAY_MS);
}

/** CERPAC-track urgency — 30-day action threshold (§5). */
export function cerpacUrgency(expiryDate: Date | null, today: Date = new Date()): CerpacUrgency {
  if (!expiryDate) return 'monitoring';
  const daysLeft = daysBetween(today, expiryDate);
  if (daysLeft < 0) return 'expired';
  if (daysLeft <= 7) return 'urgent';
  if (daysLeft <= 14) return 'immediate_prep';
  if (daysLeft <= 21) return 'renewal_soon';
  if (daysLeft <= 30) return 'upcoming';
  return 'monitoring';
}

/** Quota-track urgency — 6-month action threshold (§5). PUR positions have no clock. */
export function quotaUrgency(
  expiryDate: Date | null,
  isPur: boolean,
  today: Date = new Date(),
): QuotaUrgency {
  if (isPur) return 'pur';
  if (!expiryDate) return 'upcoming';
  const daysLeft = daysBetween(today, expiryDate);
  if (daysLeft < 0) return 'expired';
  if (daysLeft <= 30) return 'reminder_30';
  if (daysLeft <= 60) return 'reminder_60';
  if (daysLeft <= 90) return 'reminder_90';
  if (daysLeft <= 180) return 'renewal_due'; // action_date = expiry - 6 months
  return 'upcoming';
}

/** Whether an urgency value falls inside the "action window" for the grid's X axis (§5). */
export function isCerpacExpiring(u: CerpacUrgency): boolean {
  return u !== 'monitoring';
}
export function isQuotaExpiring(u: QuotaUrgency): boolean {
  return u !== 'upcoming' && u !== 'pur';
}

export function readinessPct(received: number, required: number): number {
  if (required <= 0) return 100;
  return Math.round((received / required) * 100);
}

export function readinessLevel(pct: number): ReadinessLevel {
  if (pct >= 100) return 'ready';
  if (pct >= 90) return 'almost_ready';
  if (pct >= 60) return 'in_progress';
  return 'not_ready';
}

export type TriageQuadrant = 'ready_due' | 'ready_not_due' | 'not_ready_expiring' | 'not_ready_time_left';

/**
 * The home-screen grid (§5): readiness (ready/not ready) x time (expiring/time left).
 * `not_ready_expiring` is the point of the whole app — escalate, overstay risk.
 */
export function triageQuadrant(readyPct: number, expiring: boolean): TriageQuadrant {
  const ready = readyPct >= 100;
  if (ready && expiring) return 'ready_due';
  if (ready && !expiring) return 'ready_not_due';
  if (!ready && expiring) return 'not_ready_expiring';
  return 'not_ready_time_left';
}

export interface QuotaGateResult {
  blocked: boolean;
  message?: string;
  daysUntilQuotaExpiry?: number;
}

/** §7 — the gate that would have caught the Altius/Goldcoin cascade. */
export function checkQuotaGate(
  quotaExpiryDate: Date | null,
  isPur: boolean,
  today: Date = new Date(),
): QuotaGateResult {
  if (isPur || !quotaExpiryDate) return { blocked: false };
  const daysLeft = daysBetween(today, quotaExpiryDate);
  const sixMonthsDays = 182; // ~6 months
  if (daysLeft < sixMonthsDays) {
    return {
      blocked: true,
      daysUntilQuotaExpiry: daysLeft,
      message:
        daysLeft < 0
          ? `Quota position expired ${Math.abs(daysLeft)} days ago — renew quota before CERPAC. This will fail at NIS.`
          : `Quota position expires in ${daysLeft} days — renew quota before CERPAC. This will fail at NIS.`,
    };
  }
  return { blocked: false, daysUntilQuotaExpiry: daysLeft };
}

export interface ItfGateResult {
  blocked: boolean;
  message?: string;
}

/** §8 — ITF gate is ACTIVE; NSITF is wired but off (checked identically once flipped). */
export function checkItfGate(itfStatus: string, itfActive: boolean): ItfGateResult {
  if (!itfActive) return { blocked: false };
  if (itfStatus !== 'active') {
    return {
      blocked: true,
      message: 'ITF compliance certificate is not active — cannot submit this job.',
    };
  }
  return { blocked: false };
}

export function checkNsitfGate(nsitfStatus: string, nsitfActive: boolean): ItfGateResult {
  if (!nsitfActive) return { blocked: false };
  if (nsitfStatus !== 'active') {
    return {
      blocked: true,
      message: 'NSITF compliance certificate is not active — cannot submit this job.',
    };
  }
  return { blocked: false };
}

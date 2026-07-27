// Job type registry (§4). Single source of truth for checklists, tracks,
// gate flags and portal targets. Flip a flag here rather than rebuilding —
// e.g. NSITF or the EAS portal migration (§8, §12).

export type Track = 'cerpac' | 'quota';
export type SubjectType = 'company' | 'quota_position' | 'expatriate';

export interface JobTypeConfig {
  label: string;
  track: Track;
  subjectType: SubjectType;
  checklist: string[];
  /** §7 — block progress past document_collection if linked quota position has <6mo validity. */
  quotaGate: boolean;
  /** §8 — block progress if company ITF cert is not active. */
  itfGate: boolean;
  /** §8 — wired but off by default; flip when it starts biting. */
  nsitfGate: boolean;
  portalTarget: string; // NIS / FMI / EAS — configurable (§12)
  /** §4 — the "last 3 months" doc item on Quota Renewal auto-satisfies from filed MonthlyReturns. */
  autoSatisfyReturns?: boolean;
}

export const JOB_TYPES: Record<string, JobTypeConfig> = {
  cerpac_renewal: {
    label: 'CERPAC Renewal',
    track: 'cerpac',
    subjectType: 'expatriate',
    checklist: [
      'Passport Biodata',
      'CV',
      'Certificate',
      'EQ Approval',
      'Employment Letter',
      'Acceptance Letter',
      'Immigration Responsibility Letter',
      'Board Resolution (MD positions)',
      'Current CERPAC',
      'Passport Photograph',
      'Payment Receipt',
      'Biometrics',
      'Approval',
    ],
    quotaGate: true,
    itfGate: false,
    nsitfGate: false,
    portalTarget: 'NIS',
  },
  regularization: {
    label: 'Regularization (STR first-timer)',
    track: 'cerpac',
    subjectType: 'expatriate',
    checklist: [
      'Passport Biodata',
      'CV',
      'Certificate',
      'EQ Approval',
      'Employment Letter',
      'Acceptance Letter',
      'Immigration Responsibility Letter',
      'Board Resolution (MD positions)',
      'Entry Stamp',
      'Passport Photograph',
      'Payment Receipt',
      'Biometrics',
      'Approval',
    ],
    quotaGate: false,
    itfGate: false,
    nsitfGate: false,
    portalTarget: 'NIS',
  },
  out_of_country: {
    label: 'Out of Country (OOC)',
    track: 'cerpac',
    subjectType: 'expatriate',
    checklist: [
      'Passport Biodata',
      'CV',
      'Certificate',
      'EQ Approval',
      'Employment Letter',
      'Acceptance Letter',
      'Immigration Responsibility Letter',
      'Board Resolution (MD)',
      'Payment Receipt',
      'Biometrics',
      'Approval',
    ],
    quotaGate: false,
    itfGate: false,
    nsitfGate: false,
    portalTarget: 'NIS',
  },
  dependant_cerpac: {
    label: 'Dependant CERPAC',
    track: 'cerpac',
    subjectType: 'expatriate',
    checklist: [
      'Application Letter',
      'Principal CERPAC',
      'Dependant Passport',
      'Passport Photo',
      'Marriage Certificate',
      'Birth Certificate',
      'Endorsement Page (children)',
      'Immigration Responsibility Letter',
      'Letter of Consent',
      'Payment',
      'Biometrics',
      'Approval',
    ],
    quotaGate: false,
    itfGate: false,
    nsitfGate: false,
    portalTarget: 'NIS',
  },
  business_permit: {
    label: 'Business Permit',
    track: 'quota',
    subjectType: 'company',
    checklist: [
      'Application Letter',
      'CAC Certificate of Incorporation',
      'CAC Status Report',
      'Memorandum & Articles',
      'Tax Clearance Certificate',
      'Company Profile',
      'Bank Reference',
      'CCI/Capital Importation',
      'Lease Agreement',
    ],
    quotaGate: false,
    itfGate: false,
    nsitfGate: false,
    portalTarget: 'FMI',
  },
  establishment_grant: {
    label: 'Establishment Grant (first quota)',
    track: 'quota',
    subjectType: 'company',
    checklist: [
      'Application Letter',
      'Business Permit',
      'Tax Clearance',
      'Proposed Annual Salary of Expatriates',
      'Status Report',
      'Tenancy Agreement',
      'Certificate of Capital Importation',
      'Certificate of Incorporation',
      'Memorandum & Articles',
      'Lease Agreement',
      'Company Profile',
      'Proposed Training Programme',
    ],
    quotaGate: false,
    itfGate: true,
    nsitfGate: true,
    portalTarget: 'FMI',
  },
  additional_grant: {
    label: 'Additional Grant',
    track: 'quota',
    subjectType: 'company',
    checklist: [
      'Application Letter',
      'Business Permit',
      'Tax Clearance',
      'Training Programme',
      'List of Nigerian Understudies',
      'List of Nigerian Senior Staff',
      'Current Audited Financial Statement',
      'ITF Compliance Certificate',
      'Copy of Quota Approval to be renewed',
    ],
    quotaGate: false,
    itfGate: true,
    nsitfGate: true,
    portalTarget: 'FMI',
  },
  quota_renewal: {
    label: 'Quota Renewal',
    track: 'quota',
    subjectType: 'quota_position',
    checklist: [
      'Application Letter',
      'Business Permit',
      'Tax Clearance',
      'Current Tax Clearance',
      'Expatriate Quota Returns (last 3 months)',
      'Training Programme',
      'List of Nigerian Understudies',
      'List of Nigerian Senior Staff',
      'Current Audited Financial Statement',
      'ITF Compliance Certificate',
      'Copy of Quota Approval to be renewed',
    ],
    quotaGate: false,
    itfGate: true,
    nsitfGate: true,
    portalTarget: 'FMI',
    autoSatisfyReturns: true,
  },
  deletion: {
    label: 'Deletion',
    track: 'quota',
    subjectType: 'expatriate',
    checklist: [
      'Application Letter',
      'Resignation/Termination Letter or Death Certificate',
      'Passport Biodata',
      'CERPAC',
      'Exit Evidence (air ticket)',
    ],
    quotaGate: false,
    itfGate: false,
    nsitfGate: false,
    portalTarget: 'NIS',
  },
  monthly_quota_returns: {
    label: 'Monthly Quota Returns',
    track: 'quota',
    subjectType: 'company',
    checklist: [],
    quotaGate: false,
    itfGate: false,
    nsitfGate: false,
    portalTarget: 'FMI',
  },
};

// §8 — NSITF gate is modelled identically to ITF but wired OFF. Flip this one
// flag when it starts biting; per-job-type nsitfGate flags are already in place.
export const NSITF_GATE_ENABLED = false;

export const STAGE_SEQUENCE: Record<Track, string[]> = {
  cerpac: ['document_collection', 'portal_upload', 'payment', 'biometrics', 'approval'],
  // ministry_review can branch to query, which loops back to document_collection (§6).
  quota: ['document_collection', 'portal_upload', 'ministry_review', 'approval'],
};

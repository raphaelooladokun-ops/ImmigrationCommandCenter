import { prisma } from './prisma';

export interface ValidationFlag {
  severity: 'error' | 'warning';
  message: string;
}

export interface QuotaUtilizationRow {
  sn: number;
  quotaPositionId: string;
  role: string;
  quotaRef: string | null;
  effectiveDate: string | null;
  numberGranted: number;
  yearsValidity: string;
  isPur: boolean;
  numberUtilized: number;
  numberUnutilized: number;
  expiryDate: string | null;
  fillingExpatriate: { name: string; qualification: string | null } | null;
  understudies: Array<{ name: string; qualification: string | null }>;
}

export interface VisaCerpacRow {
  sn: number | null;
  personId: string;
  personType: 'expatriate' | 'dependant';
  name: string;
  sex: string | null;
  dateOfBirth: string | null;
  nationality: string | null;
  passportNo: string | null;
  ecerpacNo: string | null;
  aliensRegNo: string | null;
  position: string;
  permitType: string | null;
  grantedDate: string | null;
  expiryDate: string | null;
  placeTown: string | null;
  biometricNo: string | null;
}

export interface SummaryPage {
  permitBreakdown: { RP_A: number; RP_B: number; TWP: number; VISITOR: number; total: number };
  quota: { granted: number; utilized: number; nonUtilized: number };
  nigerians: { senior: number; middle: number; junior: number; total: number };
  signatoryName: string | null;
  signatoryPosition: string | null;
}

export interface ReturnPack {
  companyId: string;
  companyName: string;
  businessType: string | null;
  fullAddress: string | null;
  month: string;
  quotaUtilization: QuotaUtilizationRow[];
  visaCerpac: VisaCerpacRow[];
  summary: SummaryPage;
  validationFlags: ValidationFlag[];
}

function fmtDate(d: Date | null): string | null {
  if (!d) return null;
  return d.toISOString().slice(0, 10);
}

function yearsBetween(effective: Date | null, expiry: Date | null): string {
  if (!effective || !expiry) return '';
  const years = (expiry.getTime() - effective.getTime()) / (365.25 * 24 * 60 * 60 * 1000);
  return String(Math.round(years));
}

export async function buildReturnPack(
  companyId: string,
  month: string,
  facts: { nigerianSeniorCount: number; nigerianMiddleCount: number; nigerianJuniorCount: number; signatoryName: string | null; signatoryPosition: string | null },
): Promise<ReturnPack> {
  const company = await prisma.company.findUniqueOrThrow({
    where: { id: companyId },
    include: {
      quotaPositions: {
        include: { expatriates: { where: { status: 'active' } }, understudies: true },
        orderBy: { createdAt: 'asc' },
      },
      expatriates: {
        where: { status: { not: 'deleted' } },
        include: { dependants: { where: { status: { not: 'deleted' } } }, quotaPosition: true },
        orderBy: { createdAt: 'asc' },
      },
    },
  });

  const flags: ValidationFlag[] = [];

  // ---- Sheet 1: Quota Utilization ----------------------------------------
  const quotaUtilization: QuotaUtilizationRow[] = company.quotaPositions.map((pos, i) => {
    const fillingExpat = pos.expatriates[0] ?? null;
    const utilized = !!fillingExpat;
    if (!pos.understudies.length) {
      flags.push({ severity: 'warning', message: `${pos.role}: quota position has no understudy listed.` });
    }
    return {
      sn: i + 1,
      quotaPositionId: pos.id,
      role: pos.role,
      quotaRef: pos.quotaRef,
      effectiveDate: fmtDate(pos.effectiveDate),
      numberGranted: 1,
      yearsValidity: pos.isPur ? 'PUR' : yearsBetween(pos.effectiveDate, pos.expiryDate),
      isPur: pos.isPur,
      numberUtilized: utilized ? 1 : 0,
      numberUnutilized: utilized ? 0 : 1,
      expiryDate: pos.isPur ? null : fmtDate(pos.expiryDate),
      fillingExpatriate: fillingExpat
        ? { name: fillingExpat.fullName, qualification: fillingExpat.qualification }
        : null,
      understudies: pos.understudies.map((u) => ({ name: u.fullName, qualification: u.qualification })),
    };
  });

  // ---- Sheet 2: Visa / CERPAC information ---------------------------------
  const visaCerpac: VisaCerpacRow[] = [];
  let sn = 0;
  for (const expat of company.expatriates) {
    sn += 1;
    if (!expat.passportNo) {
      flags.push({ severity: 'error', message: `${expat.fullName}: passport number is blank.` });
    }
    if (!expat.ecerpacNo || /awa?iting/i.test(expat.ecerpacNo)) {
      flags.push({ severity: 'error', message: `${expat.fullName}: e-CERPAC number is missing or malformed.` });
    }
    visaCerpac.push({
      sn,
      personId: expat.id,
      personType: 'expatriate',
      name: expat.fullName,
      sex: expat.sex,
      dateOfBirth: fmtDate(expat.dateOfBirth),
      nationality: expat.nationality,
      passportNo: expat.passportNo,
      ecerpacNo: expat.ecerpacNo,
      aliensRegNo: expat.aliensRegNo,
      position: expat.quotaPosition?.role ?? '',
      permitType: expat.permitType,
      grantedDate: fmtDate(expat.cerpacGrantedDate),
      expiryDate: fmtDate(expat.cerpacExpiryDate),
      placeTown: expat.placeTown,
      biometricNo: expat.biometricNo,
    });

    for (const dep of expat.dependants) {
      if (!dep.grantedDate || !dep.expiryDate) {
        flags.push({ severity: 'warning', message: `${dep.fullName} (dependant of ${expat.fullName}): missing permit dates.` });
      }
      if (!dep.passportNo) {
        flags.push({ severity: 'error', message: `${dep.fullName}: passport number is blank.` });
      }
      visaCerpac.push({
        sn: null,
        personId: dep.id,
        personType: 'dependant',
        name: dep.fullName,
        sex: null,
        dateOfBirth: null,
        nationality: expat.nationality,
        passportNo: dep.passportNo,
        ecerpacNo: dep.ecerpacNo,
        aliensRegNo: null,
        position: dep.relationship,
        permitType: dep.permitType,
        grantedDate: fmtDate(dep.grantedDate),
        expiryDate: fmtDate(dep.expiryDate),
        placeTown: null,
        biometricNo: null,
      });
    }
  }

  // ---- Sheet 3: Summary ----------------------------------------------------
  const permitBreakdown = { RP_A: 0, RP_B: 0, TWP: 0, VISITOR: 0, total: 0 };
  for (const row of visaCerpac) {
    if (row.permitType && row.permitType in permitBreakdown) {
      (permitBreakdown as any)[row.permitType] += 1;
      permitBreakdown.total += 1;
    }
  }
  const granted = company.quotaPositions.length;
  const utilized = quotaUtilization.filter((r) => r.numberUtilized === 1).length;

  const summary: SummaryPage = {
    permitBreakdown,
    quota: { granted, utilized, nonUtilized: granted - utilized },
    nigerians: {
      senior: facts.nigerianSeniorCount,
      middle: facts.nigerianMiddleCount,
      junior: facts.nigerianJuniorCount,
      total: facts.nigerianSeniorCount + facts.nigerianMiddleCount + facts.nigerianJuniorCount,
    },
    signatoryName: facts.signatoryName,
    signatoryPosition: facts.signatoryPosition,
  };

  return {
    companyId: company.id,
    companyName: company.name,
    businessType: company.businessType,
    fullAddress: company.fullAddress,
    month,
    quotaUtilization,
    visaCerpac,
    summary,
    validationFlags: flags,
  };
}

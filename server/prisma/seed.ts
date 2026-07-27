import { PrismaClient } from '@prisma/client';
import bcrypt from 'bcryptjs';

const prisma = new PrismaClient();

function d(s: string | null): Date | null {
  if (!s) return null;
  const [m, day, y] = s.split('/').map(Number);
  return new Date(Date.UTC(y, m - 1, day));
}

async function main() {
  console.log('Seeding...');

  // -------------------------------------------------------------------------
  // Company 1: Geeta Plastic Products Nigeria Limited (real sample data, from
  // the officer's actual June 2026 NIS monthly returns pack).
  // -------------------------------------------------------------------------
  const geeta = await prisma.company.create({
    data: {
      name: 'Geeta Plastic Products Nigeria Limited',
      rcNumber: 'RC-GEETA-0001',
      businessType: 'Plastic Manufacturing',
      fullAddress: 'Plot 9, Block E Badejo Kalesanwo Street Matori Industrial Estate, Mushin, Lagos.',
      itfStatus: 'active',
      itfExpiry: d('12/31/2026'),
      nsitfStatus: 'none',
    },
  });

  interface PosSeed {
    role: string;
    quotaRef: string | null;
    effectiveDate: string | null;
    expiryDate: string | null;
    isPur?: boolean;
    understudies: Array<{ fullName: string; qualification: string | null }>;
  }

  const positionSeeds: PosSeed[] = [
    {
      role: 'Managing Director',
      quotaRef: 'B25-7727',
      effectiveDate: '5/12/2026',
      expiryDate: '8/16/2028',
      understudies: [
        { fullName: 'Olarewaju Niyi Segun', qualification: 'B.Sc' },
        { fullName: 'Sylvia Ufuoma Okoro', qualification: 'B.Sc' },
      ],
    },
    {
      role: 'Business Development Manager',
      quotaRef: null,
      effectiveDate: '11/17/2024',
      expiryDate: '11/16/2026',
      understudies: [
        { fullName: 'Emmanuel Arthur', qualification: 'B.Sc' },
        { fullName: 'Aremu Dare Joseph', qualification: 'OND' },
      ],
    },
    {
      role: 'Polymer Analyst',
      quotaRef: null,
      effectiveDate: '11/17/2024',
      expiryDate: '11/16/2026',
      understudies: [
        { fullName: 'Oseni Wasiu', qualification: 'Diploma' },
        { fullName: 'Olatunbosun Akeem', qualification: 'Diploma' },
      ],
    },
    {
      role: 'Operation/Technical Manager',
      quotaRef: null,
      effectiveDate: '12/17/2024',
      expiryDate: '11/16/2026',
      understudies: [
        { fullName: 'Adekunle Ogunrinde', qualification: 'BSc (Info. Tech)' },
        { fullName: 'Confidence Mehara', qualification: 'HND' },
      ],
    },
    {
      role: 'Mould Designer/Technicians',
      quotaRef: null,
      effectiveDate: '12/10/2025',
      expiryDate: '12/9/2027',
      understudies: [
        { fullName: 'Samson Ogundare', qualification: 'HND, Mech. Engr.' },
        { fullName: 'Awotoye Abiodun', qualification: 'HND' },
        { fullName: 'Hassan Oluwayinka', qualification: 'Diploma Mech' },
      ],
    },
    {
      role: 'Plastic Technologist',
      quotaRef: null,
      effectiveDate: '11/17/2024',
      expiryDate: '11/16/2026',
      understudies: [
        { fullName: 'Olayiwola Ramon', qualification: 'OND' },
        { fullName: 'Francis Oladipo', qualification: 'OND' },
      ],
    },
    {
      role: 'Executive Director',
      quotaRef: 'MIA / B.3175/I/47',
      effectiveDate: '8/7/2012',
      expiryDate: null,
      isPur: true,
      understudies: [],
    },
    {
      role: 'System Analyst',
      quotaRef: null,
      effectiveDate: '12/10/2025',
      expiryDate: '12/9/2027',
      understudies: [
        { fullName: 'Blessing Essien', qualification: 'B.Arts' },
        { fullName: 'Ajuwon Catherin', qualification: 'HND' },
        { fullName: 'Olayiwola Oladipupo Oladimeji', qualification: 'OND' },
      ],
    },
    {
      role: 'Plastic Technologist',
      quotaRef: null,
      effectiveDate: '12/10/2025',
      expiryDate: '12/9/2027',
      understudies: [],
    },
    {
      role: 'Quality Control Manager',
      quotaRef: null,
      effectiveDate: '10/27/2024',
      expiryDate: '10/26/2026',
      understudies: [],
    },
    {
      role: 'Plastic Technologist',
      quotaRef: null,
      effectiveDate: '12/10/2025',
      expiryDate: '12/9/2027',
      understudies: [
        { fullName: 'Uche Ibikunle', qualification: 'BSc' },
        { fullName: 'Obisesan Adewale', qualification: 'Diploma' },
      ],
    },
    {
      role: 'Plastic Technologist',
      quotaRef: null,
      effectiveDate: '12/10/2025',
      expiryDate: '12/9/2027',
      understudies: [
        { fullName: 'Alex Imeh Umanah', qualification: 'OND' },
        { fullName: 'Olayiwola Oladimeji', qualification: 'OND' },
      ],
    },
    {
      role: 'Operation Manager',
      quotaRef: null,
      effectiveDate: '10/27/2024',
      expiryDate: '10/26/2026',
      understudies: [
        { fullName: 'Iorpande Abraham', qualification: 'HND' },
        { fullName: 'Igba Theophilus', qualification: 'HND' },
      ],
    },
    {
      role: 'Operation Manager',
      quotaRef: null,
      effectiveDate: '10/27/2024',
      expiryDate: '10/26/2026',
      understudies: [
        { fullName: 'Shaibu Muhammed', qualification: 'HND' },
        { fullName: 'Nyikyaa Michael', qualification: 'HND' },
      ],
    },
    {
      role: 'IT Manager',
      quotaRef: 'B25-7727',
      effectiveDate: '2/6/2026',
      expiryDate: '1/24/2028',
      understudies: [
        { fullName: 'Joshua Anyanedum', qualification: 'OND' },
        { fullName: 'Confidence Mehara', qualification: 'HND' },
      ],
    },
    {
      role: 'Technical Manager',
      quotaRef: null,
      effectiveDate: '1/25/2024',
      expiryDate: '1/24/2028',
      understudies: [
        { fullName: 'Oseni Wasiu', qualification: 'OND' },
        { fullName: 'Olatunbosun Akeem', qualification: 'OND' },
      ],
    },
  ];

  const positions = [];
  for (const p of positionSeeds) {
    const pos = await prisma.quotaPosition.create({
      data: {
        companyId: geeta.id,
        role: p.role,
        quotaRef: p.quotaRef,
        effectiveDate: d(p.effectiveDate),
        expiryDate: d(p.expiryDate),
        isPur: !!p.isPur,
        understudies: { create: p.understudies },
      },
    });
    positions.push(pos);
  }
  // positions[i] corresponds 1:1 to positionSeeds[i] (S/N 1..16 in the source pack).

  interface DepSeed {
    fullName: string;
    relationship: string;
    passportNo: string | null;
    permitType: 'RP_A' | 'RP_B' | null;
    grantedDate: string | null;
    expiryDate: string | null;
    ecerpacNo: string | null;
  }
  interface ExpatSeed {
    positionIndex: number;
    fullName: string;
    qualification: string | null;
    sex: string;
    dob: string;
    nationality: string;
    passportNo: string;
    ecerpacNo: string;
    permitType: 'RP_A';
    grantedDate: string;
    expiryDate: string;
    placeTown: string;
    biometricNo: string | null;
    dependants: DepSeed[];
  }

  const expatSeeds: ExpatSeed[] = [
    {
      positionIndex: 0,
      fullName: 'Sajnani Tony Shamdas',
      qualification: 'B. Arts',
      sex: 'MALE',
      dob: '11/6/1974',
      nationality: 'Indian',
      passportNo: 'Z5674434',
      ecerpacNo: 'AOO35694',
      permitType: 'RP_A',
      grantedDate: '8/8/2025',
      expiryDate: '8/7/2027',
      placeTown: 'Lagos',
      biometricNo: 'MRLAZH161219122250',
      dependants: [
        { fullName: 'Sajnani Nisha Tony', relationship: 'spouse', passportNo: 'Z5430913', permitType: 'RP_B', grantedDate: '5/18/2025', expiryDate: '5/17/2027', ecerpacNo: 'AO219697' },
        { fullName: 'Sajnani Yahvi Tony', relationship: 'minor', passportNo: 'U0933743', permitType: null, grantedDate: null, expiryDate: null, ecerpacNo: 'STAMPED' },
        { fullName: 'Jagtiani Gulab Varkha', relationship: 'dependant parent', passportNo: 'Z5671467', permitType: 'RP_B', grantedDate: '8/8/2025', expiryDate: '8/7/2027', ecerpacNo: 'AOO18584' },
      ],
    },
    {
      positionIndex: 1,
      fullName: 'Rao Jaya Prakash',
      qualification: 'Dip. Mech Eng.',
      sex: 'MALE',
      dob: '8/17/1967',
      nationality: 'Indian',
      passportNo: 'Z5652830',
      ecerpacNo: 'AB260102596',
      permitType: 'RP_A',
      grantedDate: '1/23/2026',
      expiryDate: '1/22/2027',
      placeTown: 'Lagos',
      biometricNo: 'MRDLAZH161219123303',
      dependants: [
        { fullName: 'Rao Sushma Jayaprakash', relationship: 'spouse', passportNo: 'V9067694', permitType: 'RP_B', grantedDate: null, expiryDate: null, ecerpacNo: 'AO438392' },
      ],
    },
    {
      positionIndex: 2,
      fullName: 'Panchal Jigar Hareshkumar',
      qualification: 'Dip. Plastic Engr.',
      sex: 'MALE',
      dob: '10/19/1988',
      nationality: 'Indian',
      passportNo: 'U8737669',
      ecerpacNo: 'AB260102398',
      permitType: 'RP_A',
      grantedDate: '1/22/2026',
      expiryDate: '1/21/2027',
      placeTown: 'Lagos',
      biometricNo: null,
      dependants: [
        { fullName: 'Panchal Urvi Jigar', relationship: 'spouse', passportNo: 'R4599175', permitType: 'RP_B', grantedDate: '1/22/2026', expiryDate: '1/21/2027', ecerpacNo: 'AB260102398-001' },
        { fullName: 'Panchal Viyana Jigar', relationship: 'minor', passportNo: 'AM250854', permitType: 'RP_B', grantedDate: '1/22/2026', expiryDate: '1/21/2027', ecerpacNo: 'AB260102398-002' },
      ],
    },
    {
      positionIndex: 4,
      fullName: 'Abdul Rahman Ashraf Ali',
      qualification: 'Trade Test Cert.',
      sex: 'MALE',
      dob: '6/10/1979',
      nationality: 'Indian',
      passportNo: 'N5630976',
      ecerpacNo: 'AB260202328',
      permitType: 'RP_A',
      grantedDate: '2/17/2026',
      expiryDate: '2/16/2027',
      placeTown: 'Lagos',
      biometricNo: 'MRDLAZH51219063712',
      dependants: [],
    },
    {
      positionIndex: 5,
      fullName: 'Solanki Pappu',
      qualification: 'Dip Plastic Tech',
      sex: 'MALE',
      dob: '12/10/1994',
      nationality: 'Indian',
      passportNo: 'P9928096',
      ecerpacNo: 'AB260103241',
      permitType: 'RP_A',
      grantedDate: '1/29/2026',
      expiryDate: '1/28/2027',
      placeTown: 'Lagos',
      biometricNo: null,
      dependants: [
        { fullName: 'Solanki Ravina', relationship: 'spouse', passportNo: 'X7719974', permitType: 'RP_B', grantedDate: '7/18/2026', expiryDate: '7/17/2027', ecerpacNo: 'AB260103241-001' },
        { fullName: 'Solanki Ojashvee', relationship: 'minor', passportNo: 'X7722753', permitType: 'RP_B', grantedDate: '7/18/2026', expiryDate: '7/17/2027', ecerpacNo: 'AB260103241-002' },
        { fullName: 'Solanki Avyaan', relationship: 'minor', passportNo: 'AS014774', permitType: 'RP_B', grantedDate: '7/18/2026', expiryDate: '7/17/2027', ecerpacNo: 'AB260103241-003' },
      ],
    },
    {
      positionIndex: 7,
      fullName: 'Modi Abhishek',
      qualification: 'B.Com',
      sex: 'MALE',
      dob: '9/23/1992',
      nationality: 'Indian',
      passportNo: 'Z4873261',
      ecerpacNo: 'AB260300976',
      permitType: 'RP_A',
      grantedDate: '3/5/2026',
      expiryDate: '3/4/2027',
      placeTown: 'Lagos',
      biometricNo: null,
      dependants: [
        { fullName: 'Sinha Poushali', relationship: 'spouse', passportNo: 'Z7087097', permitType: 'RP_B', grantedDate: '3/13/2026', expiryDate: '3/12/2027', ecerpacNo: 'AB26300976-001' },
      ],
    },
    {
      positionIndex: 10,
      fullName: 'Nikam Rakesh Pitambar',
      qualification: 'Dip. Mech Engr.',
      sex: 'MALE',
      dob: '4/29/1996',
      nationality: 'Indian',
      passportNo: 'V2348998',
      ecerpacNo: 'AB251201796',
      permitType: 'RP_A',
      grantedDate: '12/13/2025',
      expiryDate: '12/14/2026',
      placeTown: 'Lagos',
      biometricNo: null,
      dependants: [],
    },
    {
      positionIndex: 11,
      fullName: 'Annadurai Hari Hara Sudhan',
      qualification: 'Dip. Printing Tech',
      sex: 'MALE',
      dob: '9/14/1994',
      nationality: 'Indian',
      passportNo: 'W7802170',
      ecerpacNo: 'AB260603983',
      permitType: 'RP_A',
      grantedDate: '6/30/2026',
      expiryDate: '6/29/2027',
      placeTown: 'Lagos',
      biometricNo: null,
      dependants: [
        { fullName: 'Hari Hara Sudhan Malathi', relationship: 'spouse', passportNo: 'V8886694', permitType: 'RP_B', grantedDate: '6/30/2026', expiryDate: '6/29/2027', ecerpacNo: 'AB260603983-001' },
        { fullName: 'Hari Hara Sudhananithra Sankari', relationship: 'minor', passportNo: 'V8886289', permitType: 'RP_B', grantedDate: '6/30/2026', expiryDate: '6/29/2027', ecerpacNo: 'AB260603983-002' },
      ],
    },
    {
      positionIndex: 12,
      fullName: 'Concessao Assisi John Fidelis',
      qualification: 'B.Sc Math, Dip. in Elect & Elect',
      sex: 'MALE',
      dob: '8/3/1962',
      nationality: 'Indian',
      passportNo: 'T9681604',
      ecerpacNo: 'AB260500032',
      permitType: 'RP_A',
      grantedDate: '4/30/2026',
      expiryDate: '4/29/2027',
      placeTown: 'Lagos',
      biometricNo: 'MRDLAZH240120085255',
      dependants: [
        { fullName: 'Concessao Marita', relationship: 'spouse', passportNo: 'V2975463', permitType: 'RP_B', grantedDate: '4/30/2026', expiryDate: '4/29/2027', ecerpacNo: 'AB260500032-001' },
      ],
    },
    {
      positionIndex: 13,
      fullName: 'Patil Vargish Vishnu',
      qualification: 'Dip. Biz Mgt',
      sex: 'MALE',
      dob: '9/27/1988',
      nationality: 'Indian',
      passportNo: 'R7619319',
      ecerpacNo: 'AB260300974',
      permitType: 'RP_A',
      grantedDate: '3/5/2026',
      expiryDate: '3/4/2027',
      placeTown: 'Lagos',
      biometricNo: null,
      dependants: [
        { fullName: 'Patil Amisha Vargish', relationship: 'spouse', passportNo: 'Y3922295', permitType: 'RP_B', grantedDate: '3/12/2026', expiryDate: '3/11/2027', ecerpacNo: 'AB260300974-002' },
        { fullName: 'Patil Rihan Vargish', relationship: 'minor', passportNo: 'CO947652', permitType: 'RP_B', grantedDate: '3/12/2026', expiryDate: '3/11/2027', ecerpacNo: 'AB260300974-001' },
      ],
    },
    {
      positionIndex: 14,
      fullName: 'Saleem Jaffer Hassan',
      qualification: 'Computer Science',
      sex: 'MALE',
      dob: '12/17/1983',
      nationality: 'Indian',
      passportNo: 'C3853019',
      ecerpacNo: 'AB260203421',
      permitType: 'RP_A',
      grantedDate: '2/25/2026',
      expiryDate: '2/24/2027',
      placeTown: 'Lagos',
      biometricNo: null,
      dependants: [],
    },
  ];

  const expatsByName = new Map<string, string>();
  for (const e of expatSeeds) {
    const expat = await prisma.expatriate.create({
      data: {
        companyId: geeta.id,
        quotaPositionId: positions[e.positionIndex].id,
        fullName: e.fullName,
        qualification: e.qualification,
        sex: e.sex,
        dateOfBirth: d(e.dob),
        nationality: e.nationality,
        passportNo: e.passportNo,
        passportExpiry: d('12/31/2029'),
        ecerpacNo: e.ecerpacNo,
        permitType: e.permitType,
        cerpacGrantedDate: d(e.grantedDate),
        cerpacExpiryDate: d(e.expiryDate),
        placeTown: e.placeTown,
        biometricNo: e.biometricNo,
        dependants: {
          create: e.dependants.map((dep) => ({
            fullName: dep.fullName,
            relationship: dep.relationship,
            passportNo: dep.passportNo,
            permitType: dep.permitType,
            grantedDate: d(dep.grantedDate),
            expiryDate: d(dep.expiryDate),
            ecerpacNo: dep.ecerpacNo,
          })),
        },
      },
    });
    expatsByName.set(e.fullName, expat.id);
  }

  // -------------------------------------------------------------------------
  // June 2026 monthly return — filed, reproduced from the officer's real pack.
  // -------------------------------------------------------------------------
  const { buildReturnPack } = await import('../src/lib/monthlyReturn');
  const facts = {
    nigerianSeniorCount: 12,
    nigerianMiddleCount: 26,
    nigerianJuniorCount: 192,
    signatoryName: null,
    signatoryPosition: null,
  };
  const pack = await buildReturnPack(geeta.id, '2026-06', facts);
  await prisma.monthlyReturn.create({
    data: {
      companyId: geeta.id,
      month: '2026-06',
      status: 'filed',
      generatedAt: d('7/2/2026'),
      filedAt: d('7/2/2026'),
      snapshotJson: pack as any,
      ...facts,
    },
  });

  // A live July 2026 draft return-in-progress, to demo the delta-capture step.
  await prisma.monthlyReturn.create({
    data: {
      companyId: geeta.id,
      month: '2026-07',
      status: 'draft',
      nigerianSeniorCount: 12,
      nigerianMiddleCount: 26,
      nigerianJuniorCount: 193,
    },
  });

  // -------------------------------------------------------------------------
  // Demo jobs on Geeta — a CERPAC Renewal in progress, and a Quota Renewal.
  // -------------------------------------------------------------------------
  const nikamId = expatsByName.get('Nikam Rakesh Pitambar')!;
  const cerpacJob = await prisma.job.create({
    data: {
      jobType: 'cerpac_renewal',
      subjectType: 'expatriate',
      companyId: geeta.id,
      expatriateId: nikamId,
      portalTarget: 'NIS',
      stage: 'portal_upload',
      submittedAt: new Date(),
      docItems: {
        create: [
          'Passport Biodata', 'CV', 'Certificate', 'EQ Approval', 'Employment Letter',
          'Acceptance Letter', 'Immigration Responsibility Letter', 'Board Resolution (MD positions)',
          'Current CERPAC', 'Passport Photograph',
        ].map((name) => ({ name, received: true }))
          .concat([{ name: 'Payment Receipt', received: false }, { name: 'Biometrics', received: false }, { name: 'Approval', received: false }]),
      },
      stageEvents: { create: [{ stage: 'document_collection' }, { stage: 'portal_upload' }] },
    },
  });

  const qcmPosition = positions[9]; // Quality Control Manager — vacant, un-utilized
  await prisma.job.create({
    data: {
      jobType: 'quota_renewal',
      subjectType: 'quota_position',
      companyId: geeta.id,
      quotaPositionId: qcmPosition.id,
      portalTarget: 'FMI',
      stage: 'document_collection',
      docItems: {
        create: [
          { name: 'Application Letter', received: true },
          { name: 'Business Permit', received: true },
          { name: 'Tax Clearance', received: false, waitingOnClient: true, remark: 'Awaiting from client accountant' },
          { name: 'Current Tax Clearance', received: false, waitingOnClient: true },
          { name: 'Expatriate Quota Returns (last 3 months)', received: false },
          { name: 'Training Programme', received: true },
          { name: 'List of Nigerian Understudies', received: true },
          { name: 'List of Nigerian Senior Staff', received: true },
          { name: 'Current Audited Financial Statement', received: false, waitingOnClient: true },
          { name: 'ITF Compliance Certificate', received: true },
          { name: 'Copy of Quota Approval to be renewed', received: true },
        ],
      },
      stageEvents: { create: [{ stage: 'document_collection' }] },
    },
  });
  void cerpacJob;

  // -------------------------------------------------------------------------
  // Company 2: Altius Manufacturing Ltd — small crafted example that
  // demonstrates the quota→CERPAC gate (§7) and an overstay-risk red cell.
  // -------------------------------------------------------------------------
  const altius = await prisma.company.create({
    data: {
      name: 'Altius Manufacturing Ltd',
      rcNumber: 'RC-ALTIUS-0002',
      businessType: 'Industrial Equipment',
      fullAddress: '14 Amuwo Odofin Industrial Layout, Lagos.',
      itfStatus: 'expired',
      itfExpiry: d('3/1/2026'),
      nsitfStatus: 'none',
    },
  });

  const today = new Date();
  const inDays = (n: number) => new Date(today.getTime() + n * 24 * 60 * 60 * 1000);

  // Quota position expiring in ~4 months (< 6-month gate threshold) — blocks CERPAC renewal.
  const altiusPosition = await prisma.quotaPosition.create({
    data: {
      companyId: altius.id,
      role: 'Production Manager',
      quotaRef: 'A24-1190',
      effectiveDate: d('11/1/2024'),
      expiryDate: inDays(120),
      understudies: { create: [{ fullName: 'Chukwuemeka Obi', qualification: 'B.Eng' }] },
    },
  });

  const goldcoinExpat = await prisma.expatriate.create({
    data: {
      companyId: altius.id,
      quotaPositionId: altiusPosition.id,
      fullName: 'Kowalski Jan',
      qualification: 'M.Eng Industrial',
      sex: 'MALE',
      dateOfBirth: d('3/4/1980'),
      nationality: 'Polish',
      passportNo: 'PL5566778',
      passportExpiry: d('6/1/2028'),
      ecerpacNo: 'AB260900011',
      permitType: 'RP_A',
      cerpacGrantedDate: inDays(-300),
      cerpacExpiryDate: inDays(10), // urgent — 10 days left
      placeTown: 'Lagos',
    },
  });

  // Fully document-ready CERPAC renewal, but blocked at the quota gate — the
  // exact scenario the officer described (would have caught the cascade).
  await prisma.job.create({
    data: {
      jobType: 'cerpac_renewal',
      subjectType: 'expatriate',
      companyId: altius.id,
      expatriateId: goldcoinExpat.id,
      portalTarget: 'NIS',
      stage: 'document_collection',
      docItems: {
        create: [
          'Passport Biodata', 'CV', 'Certificate', 'EQ Approval', 'Employment Letter',
          'Acceptance Letter', 'Immigration Responsibility Letter', 'Board Resolution (MD positions)',
          'Current CERPAC', 'Passport Photograph', 'Payment Receipt', 'Biometrics', 'Approval',
        ].map((name) => ({ name, received: true })),
      },
      stageEvents: { create: [{ stage: 'document_collection' }] },
    },
  });

  // Second expat — expired CERPAC, checklist barely started: the red cell.
  const overstayExpat = await prisma.expatriate.create({
    data: {
      companyId: altius.id,
      fullName: 'Petrov Ivan',
      qualification: 'HND Mechanical',
      sex: 'MALE',
      dateOfBirth: d('7/19/1985'),
      nationality: 'Ukrainian',
      passportNo: 'UA9988776',
      passportExpiry: d('1/1/2027'),
      ecerpacNo: 'AB260900099',
      permitType: 'RP_A',
      cerpacGrantedDate: inDays(-400),
      cerpacExpiryDate: inDays(-15), // already expired
      placeTown: 'Lagos',
    },
  });

  await prisma.job.create({
    data: {
      jobType: 'cerpac_renewal',
      subjectType: 'expatriate',
      companyId: altius.id,
      expatriateId: overstayExpat.id,
      portalTarget: 'NIS',
      stage: 'document_collection',
      docItems: {
        create: [
          { name: 'Passport Biodata', received: true },
          { name: 'CV', received: true },
          { name: 'Certificate', received: false, waitingOnClient: true },
          { name: 'EQ Approval', received: false },
          { name: 'Employment Letter', received: false, waitingOnClient: true },
          { name: 'Acceptance Letter', received: false },
          { name: 'Immigration Responsibility Letter', received: false },
          { name: 'Board Resolution (MD positions)', received: false },
          { name: 'Current CERPAC', received: true },
          { name: 'Passport Photograph', received: false, waitingOnClient: true },
          { name: 'Payment Receipt', received: false },
          { name: 'Biometrics', received: false },
          { name: 'Approval', received: false },
        ],
      },
      stageEvents: { create: [{ stage: 'document_collection' }] },
      rejectionNote: null,
      queryNote: 'Client slow to return signed employment letter — escalated 2x.',
    },
  });

  // A position vacated but not yet freed online (§11 — deliberately manual).
  await prisma.quotaPosition.create({
    data: {
      companyId: altius.id,
      role: 'Finance Controller',
      quotaRef: 'A23-0087',
      effectiveDate: d('2/1/2023'),
      expiryDate: inDays(500),
      status: 'vacated_not_freed',
    },
  });

  // -------------------------------------------------------------------------
  // Users — one per role. Client user is scoped to Geeta.
  // -------------------------------------------------------------------------
  const pwHash = await bcrypt.hash('password123', 10);
  await prisma.user.createMany({
    data: [
      { email: 'officer@rabbiconsult.com', passwordHash: pwHash, role: 'officer', fullName: 'Rabbi (Officer)' },
      { email: 'principal@rabbiconsult.com', passwordHash: pwHash, role: 'principal', fullName: 'Principal' },
      { email: 'client@geetaplastic.com', passwordHash: pwHash, role: 'client', fullName: 'Geeta Plastic Contact', companyId: geeta.id },
    ],
  });

  console.log('Seed complete.');
  console.log('Login: officer@rabbiconsult.com / principal@rabbiconsult.com / client@geetaplastic.com — password: password123');
}

main()
  .catch((e) => {
    console.error(e);
    process.exit(1);
  })
  .finally(async () => {
    await prisma.$disconnect();
  });

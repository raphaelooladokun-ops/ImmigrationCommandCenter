import { Router } from 'express';
import { prisma } from '../lib/prisma';
import { requireAuth, requireRole, companyScopeFilter } from '../middleware/auth';
import { serializeJob } from '../lib/serialize';
import { JOB_TYPES, STAGE_SEQUENCE } from '../lib/jobTypes';
import { checkQuotaGate, checkItfGate, checkNsitfGate } from '../lib/derived';
import { NSITF_GATE_ENABLED } from '../lib/jobTypes';

const router = Router();
router.use(requireAuth);

const jobInclude = {
  docItems: true,
  company: true,
  expatriate: { include: { quotaPosition: true } },
  quotaPosition: true,
};

/** §4 auto-satisfy: mark the "last 3 months" returns item received if 3 filed MonthlyReturns exist. */
async function buildDocItems(jobType: string, companyId: string) {
  const config = JOB_TYPES[jobType];
  let filedCount = 0;
  if (config.autoSatisfyReturns) {
    filedCount = await prisma.monthlyReturn.count({ where: { companyId, status: 'filed' } });
  }
  return config.checklist.map((name) => ({
    name,
    received: config.autoSatisfyReturns && name === 'Expatriate Quota Returns (last 3 months)' && filedCount >= 3,
    remark:
      config.autoSatisfyReturns && name === 'Expatriate Quota Returns (last 3 months)' && filedCount >= 3
        ? `Auto-satisfied — ${filedCount} filed monthly returns on record.`
        : null,
  }));
}

router.get('/', async (req, res) => {
  const scope = companyScopeFilter(req);
  const { companyId, jobType, stage, quadrant } = req.query as Record<string, string | undefined>;
  const where: any = { ...scope };
  if (companyId) where.companyId = companyId;
  if (jobType) where.jobType = jobType;
  if (stage) where.stage = stage;

  const jobs = await prisma.job.findMany({
    where,
    include: jobInclude,
    orderBy: { startedAt: 'desc' },
  });
  let serialized = jobs.map((j) => serializeJob(j));
  if (quadrant) serialized = serialized.filter((j) => j.quadrant === quadrant);
  res.json(serialized);
});

/** §5 home screen — the triage grid, pre-bucketed into the four quadrants. */
router.get('/triage', async (req, res) => {
  const scope = companyScopeFilter(req);
  const jobs = await prisma.job.findMany({ where: scope, include: jobInclude, orderBy: { startedAt: 'asc' } });
  const serialized = jobs.map((j) => serializeJob(j));
  const buckets = {
    ready_due: serialized.filter((j) => j.quadrant === 'ready_due'),
    ready_not_due: serialized.filter((j) => j.quadrant === 'ready_not_due'),
    not_ready_expiring: serialized.filter((j) => j.quadrant === 'not_ready_expiring'),
    not_ready_time_left: serialized.filter((j) => j.quadrant === 'not_ready_time_left'),
  };
  res.json({ redCellCount: buckets.not_ready_expiring.length, buckets });
});

router.post('/', requireRole('officer', 'principal'), async (req, res) => {
  const { jobType, companyId, quotaPositionId, expatriateId, portalTarget, fastTrack } = req.body ?? {};
  const config = JOB_TYPES[jobType];
  if (!config) return res.status(400).json({ error: `Unknown job type: ${jobType}` });
  if (!companyId) return res.status(400).json({ error: 'companyId is required' });

  const subjectType = config.subjectType;
  if (subjectType === 'quota_position' && !quotaPositionId) {
    return res.status(400).json({ error: 'quotaPositionId is required for this job type' });
  }
  if (subjectType === 'expatriate' && !expatriateId) {
    return res.status(400).json({ error: 'expatriateId is required for this job type' });
  }

  const docItems = await buildDocItems(jobType, companyId);

  const job = await prisma.job.create({
    data: {
      jobType,
      subjectType,
      companyId,
      quotaPositionId: subjectType === 'quota_position' ? quotaPositionId : quotaPositionId ?? null,
      expatriateId: subjectType === 'expatriate' ? expatriateId : null,
      portalTarget: portalTarget || config.portalTarget,
      fastTrack: !!fastTrack,
      stage: 'document_collection',
      docItems: { create: docItems },
      stageEvents: { create: { stage: 'document_collection' } },
    },
    include: jobInclude,
  });
  res.status(201).json(serializeJob(job));
});

router.get('/:id', async (req, res) => {
  const job = await prisma.job.findUnique({ where: { id: req.params.id }, include: jobInclude });
  if (!job) return res.status(404).json({ error: 'Not found' });
  res.json(serializeJob(job));
});

router.patch('/:id', requireRole('officer', 'principal'), async (req, res) => {
  const { queryNote, rejectionNote, fastTrack, portalTarget } = req.body ?? {};
  const job = await prisma.job.update({
    where: { id: req.params.id },
    data: { queryNote, rejectionNote, fastTrack, portalTarget },
    include: jobInclude,
  });
  res.json(serializeJob(job));
});

/**
 * Advance the job's stage tracker (§6). Blocks past document_collection if a
 * configured gate (§7 quota→CERPAC, §8 ITF/NSITF) is not clear. Ministry
 * review can branch to `query` (loops back to document_collection) instead
 * of advancing forward — pass `toStage: "query"` explicitly with a note.
 */
router.post('/:id/advance', requireRole('officer', 'principal'), async (req, res) => {
  const { toStage, note } = req.body ?? {};
  const job = await prisma.job.findUnique({ where: { id: req.params.id }, include: jobInclude });
  if (!job) return res.status(404).json({ error: 'Not found' });
  const config = JOB_TYPES[job.jobType];
  const sequence = STAGE_SEQUENCE[config.track];

  let nextStage = toStage;
  if (!nextStage) {
    const idx = sequence.indexOf(job.stage);
    if (idx === -1 || idx === sequence.length - 1) {
      return res.status(400).json({ error: 'Job is already at its final stage' });
    }
    nextStage = sequence[idx + 1];
  }

  // Gate check — only enforced when leaving document_collection.
  if (job.stage === 'document_collection' && nextStage !== 'document_collection') {
    if (config.quotaGate && job.expatriate?.quotaPosition) {
      const g = checkQuotaGate(job.expatriate.quotaPosition.expiryDate, job.expatriate.quotaPosition.isPur);
      if (g.blocked) return res.status(409).json({ error: g.message, gate: 'quota' });
    }
    if (config.itfGate) {
      const g = checkItfGate(job.company.itfStatus, true);
      if (g.blocked) return res.status(409).json({ error: g.message, gate: 'itf' });
    }
    if (config.nsitfGate) {
      const g = checkNsitfGate(job.company.nsitfStatus, NSITF_GATE_ENABLED);
      if (g.blocked) return res.status(409).json({ error: g.message, gate: 'nsitf' });
    }
  }

  const now = new Date();
  const data: any = { stage: nextStage, stageEvents: { create: { stage: nextStage, note } } };
  if (nextStage === 'portal_upload' && !job.submittedAt) data.submittedAt = now;
  if (nextStage === 'approval') data.approvedAt = now;
  if (nextStage === 'query' && note) data.queryNote = note;

  const updated = await prisma.job.update({ where: { id: req.params.id }, data, include: jobInclude });
  res.json(serializeJob(updated));
});

router.patch('/:jobId/doc-items/:docItemId', requireRole('officer', 'principal'), async (req, res) => {
  const { received, remark, waitingOnClient } = req.body ?? {};
  const docItem = await prisma.docItem.update({
    where: { id: req.params.docItemId },
    data: { received, remark, waitingOnClient },
  });
  res.json(docItem);
});

export default router;

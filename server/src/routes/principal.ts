import { Router } from 'express';
import { prisma } from '../lib/prisma';
import { requireAuth, requireRole } from '../middleware/auth';
import { serializeJob } from '../lib/serialize';

const router = Router();
router.use(requireAuth, requireRole('officer', 'principal'));

const jobInclude = {
  docItems: true,
  company: true,
  expatriate: { include: { quotaPosition: true } },
  quotaPosition: true,
};

/** §10 principal view — whole book across all companies and job types. */
router.get('/overview', async (_req, res) => {
  const [jobs, vacatedPositions] = await Promise.all([
    prisma.job.findMany({ include: jobInclude, orderBy: { startedAt: 'desc' } }),
    prisma.quotaPosition.findMany({
      where: { status: 'vacated_not_freed' },
      include: { company: true },
    }),
  ]);

  const serialized = jobs.map((j) => serializeJob(j));
  const redCell = serialized.filter((j) => j.quadrant === 'not_ready_expiring');
  const inQuery = serialized.filter((j) => j.stage === 'query');

  const byCompany = new Map<string, { companyId: string; companyName: string; redCell: number; total: number }>();
  for (const j of serialized) {
    const key = j.companyId as string;
    if (!byCompany.has(key)) {
      byCompany.set(key, { companyId: key, companyName: j.company?.name ?? '', redCell: 0, total: 0 });
    }
    const entry = byCompany.get(key)!;
    entry.total += 1;
    if (j.quadrant === 'not_ready_expiring') entry.redCell += 1;
  }

  res.json({
    redCellCount: redCell.length,
    totalJobs: serialized.length,
    redCellJobs: redCell,
    jobsInQuery: inQuery,
    vacatedNotFreedPositions: vacatedPositions,
    byCompany: Array.from(byCompany.values()).sort((a, b) => b.redCell - a.redCell),
  });
});

export default router;

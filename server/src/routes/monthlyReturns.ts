import { Router } from 'express';
import { prisma } from '../lib/prisma';
import { requireAuth, requireRole, companyScopeFilter } from '../middleware/auth';
import { buildReturnPack } from '../lib/monthlyReturn';

const router = Router();
router.use(requireAuth);

router.get('/companies/:companyId/monthly-returns', async (req, res) => {
  const scope = companyScopeFilter(req);
  if (scope.companyId && scope.companyId !== req.params.companyId) {
    return res.status(403).json({ error: 'Forbidden' });
  }
  const returns = await prisma.monthlyReturn.findMany({
    where: { companyId: req.params.companyId },
    orderBy: { month: 'desc' },
  });
  res.json(returns);
});

router.post('/companies/:companyId/monthly-returns', requireRole('officer', 'principal'), async (req, res) => {
  const { month } = req.body ?? {};
  if (!month || !/^\d{4}-\d{2}$/.test(month)) {
    return res.status(400).json({ error: 'month is required in YYYY-MM format' });
  }
  const previous = await prisma.monthlyReturn.findFirst({
    where: { companyId: req.params.companyId },
    orderBy: { month: 'desc' },
  });
  const mr = await prisma.monthlyReturn.upsert({
    where: { companyId_month: { companyId: req.params.companyId, month } },
    update: {},
    create: {
      companyId: req.params.companyId,
      month,
      nigerianSeniorCount: previous?.nigerianSeniorCount ?? 0,
      nigerianMiddleCount: previous?.nigerianMiddleCount ?? 0,
      nigerianJuniorCount: previous?.nigerianJuniorCount ?? 0,
      signatoryName: previous?.signatoryName ?? null,
      signatoryPosition: previous?.signatoryPosition ?? null,
    },
  });
  res.status(201).json(mr);
});

router.get('/monthly-returns/:id', async (req, res) => {
  const mr = await prisma.monthlyReturn.findUnique({ where: { id: req.params.id } });
  if (!mr) return res.status(404).json({ error: 'Not found' });
  res.json(mr);
});

/** §9 step 2 — delta-capture facts that aren't derivable from the register (Nigerian staff counts, signatory). */
router.patch('/monthly-returns/:id', requireRole('officer', 'principal'), async (req, res) => {
  const { nigerianSeniorCount, nigerianMiddleCount, nigerianJuniorCount, signatoryName, signatoryPosition } =
    req.body ?? {};
  const existing = await prisma.monthlyReturn.findUnique({ where: { id: req.params.id } });
  if (!existing) return res.status(404).json({ error: 'Not found' });
  if (existing.status === 'filed') {
    return res.status(409).json({ error: 'Return is already filed and is frozen.' });
  }
  const mr = await prisma.monthlyReturn.update({
    where: { id: req.params.id },
    data: { nigerianSeniorCount, nigerianMiddleCount, nigerianJuniorCount, signatoryName, signatoryPosition },
  });
  res.json(mr);
});

/** §9 step 3 — generate the three-sheet pack live from current register state. Does not freeze anything. */
router.post('/monthly-returns/:id/generate', requireRole('officer', 'principal'), async (req, res) => {
  const mr = await prisma.monthlyReturn.findUnique({ where: { id: req.params.id } });
  if (!mr) return res.status(404).json({ error: 'Not found' });

  const pack = await buildReturnPack(mr.companyId, mr.month, {
    nigerianSeniorCount: mr.nigerianSeniorCount,
    nigerianMiddleCount: mr.nigerianMiddleCount,
    nigerianJuniorCount: mr.nigerianJuniorCount,
    signatoryName: mr.signatoryName,
    signatoryPosition: mr.signatoryPosition,
  });

  await prisma.monthlyReturn.update({ where: { id: mr.id }, data: { generatedAt: new Date() } });

  res.json(pack);
});

/** §9 step 4 — officer reviews, then files. Freezes the pack into snapshot_json. */
router.post('/monthly-returns/:id/file', requireRole('officer', 'principal'), async (req, res) => {
  const { force } = req.body ?? {};
  const mr = await prisma.monthlyReturn.findUnique({ where: { id: req.params.id } });
  if (!mr) return res.status(404).json({ error: 'Not found' });
  if (mr.status === 'filed') return res.status(409).json({ error: 'Return is already filed.' });

  const pack = await buildReturnPack(mr.companyId, mr.month, {
    nigerianSeniorCount: mr.nigerianSeniorCount,
    nigerianMiddleCount: mr.nigerianMiddleCount,
    nigerianJuniorCount: mr.nigerianJuniorCount,
    signatoryName: mr.signatoryName,
    signatoryPosition: mr.signatoryPosition,
  });

  const errorFlags = pack.validationFlags.filter((f) => f.severity === 'error');
  if (errorFlags.length > 0 && !force) {
    return res.status(409).json({ error: 'Validation errors must be resolved before filing.', flags: errorFlags });
  }

  const now = new Date();
  const updated = await prisma.monthlyReturn.update({
    where: { id: mr.id },
    data: { status: 'filed', filedAt: now, generatedAt: now, snapshotJson: pack as any },
  });
  res.json(updated);
});

export default router;

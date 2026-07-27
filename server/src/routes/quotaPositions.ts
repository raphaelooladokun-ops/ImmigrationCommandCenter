import { Router } from 'express';
import { prisma } from '../lib/prisma';
import { requireAuth, requireRole } from '../middleware/auth';
import { serializeQuotaPosition } from '../lib/serialize';

const router = Router();
router.use(requireAuth);

router.post('/companies/:companyId/quota-positions', requireRole('officer', 'principal'), async (req, res) => {
  const { role, quotaRef, effectiveDate, expiryDate, isPur } = req.body ?? {};
  if (!role) return res.status(400).json({ error: 'role is required' });
  const pos = await prisma.quotaPosition.create({
    data: {
      companyId: req.params.companyId,
      role,
      quotaRef,
      effectiveDate: effectiveDate ? new Date(effectiveDate) : null,
      expiryDate: expiryDate ? new Date(expiryDate) : null,
      isPur: !!isPur,
    },
  });
  res.status(201).json(pos);
});

router.get('/quota-positions/:id', async (req, res) => {
  const pos = await prisma.quotaPosition.findUnique({
    where: { id: req.params.id },
    include: { expatriates: true, understudies: true, jobs: { include: { docItems: true } }, company: true },
  });
  if (!pos) return res.status(404).json({ error: 'Not found' });
  res.json(serializeQuotaPosition(pos));
});

router.patch('/quota-positions/:id', requireRole('officer', 'principal'), async (req, res) => {
  const { role, quotaRef, effectiveDate, expiryDate, isPur, status } = req.body ?? {};
  const pos = await prisma.quotaPosition.update({
    where: { id: req.params.id },
    data: {
      role,
      quotaRef,
      effectiveDate: effectiveDate ? new Date(effectiveDate) : effectiveDate === null ? null : undefined,
      expiryDate: expiryDate ? new Date(expiryDate) : expiryDate === null ? null : undefined,
      isPur,
      status,
    },
  });
  res.json(pos);
});

router.post('/quota-positions/:id/understudies', requireRole('officer', 'principal'), async (req, res) => {
  const { fullName, qualification } = req.body ?? {};
  if (!fullName) return res.status(400).json({ error: 'fullName is required' });
  const understudy = await prisma.understudy.create({
    data: { quotaPositionId: req.params.id, fullName, qualification },
  });
  res.status(201).json(understudy);
});

router.patch('/understudies/:id', requireRole('officer', 'principal'), async (req, res) => {
  const { fullName, qualification } = req.body ?? {};
  const understudy = await prisma.understudy.update({
    where: { id: req.params.id },
    data: { fullName, qualification },
  });
  res.json(understudy);
});

router.delete('/understudies/:id', requireRole('officer', 'principal'), async (req, res) => {
  await prisma.understudy.delete({ where: { id: req.params.id } });
  res.status(204).end();
});

export default router;

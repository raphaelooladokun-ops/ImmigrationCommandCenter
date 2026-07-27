import { Router } from 'express';
import { prisma } from '../lib/prisma';
import { requireAuth, requireRole, companyScopeFilter } from '../middleware/auth';
import { serializeQuotaPosition, serializeExpatriate, serializeDependant } from '../lib/serialize';

const router = Router();
router.use(requireAuth);

router.get('/', async (req, res) => {
  const scope = companyScopeFilter(req);
  const companies = await prisma.company.findMany({
    where: scope.companyId ? { id: scope.companyId } : {},
    orderBy: { name: 'asc' },
  });
  res.json(companies);
});

router.post('/', requireRole('officer', 'principal'), async (req, res) => {
  const { name, rcNumber, businessType, fullAddress, itfStatus, itfExpiry } = req.body ?? {};
  if (!name) return res.status(400).json({ error: 'name is required' });
  const company = await prisma.company.create({
    data: { name, rcNumber, businessType, fullAddress, itfStatus, itfExpiry: itfExpiry ? new Date(itfExpiry) : null },
  });
  res.status(201).json(company);
});

router.get('/:id', async (req, res) => {
  const scope = companyScopeFilter(req);
  if (scope.companyId && scope.companyId !== req.params.id) {
    return res.status(403).json({ error: 'Forbidden' });
  }
  const company = await prisma.company.findUnique({
    where: { id: req.params.id },
    include: {
      quotaPositions: { include: { expatriates: true, understudies: true }, orderBy: { role: 'asc' } },
      expatriates: { include: { quotaPosition: true, dependants: true }, orderBy: { fullName: 'asc' } },
      companyDocs: true,
    },
  });
  if (!company) return res.status(404).json({ error: 'Not found' });

  const today = new Date();
  const quotaPositions = company.quotaPositions.map((p) => serializeQuotaPosition(p, today));
  const expatriates = company.expatriates.map((e) => ({
    ...serializeExpatriate(e, today),
    dependants: e.dependants.map((d) => serializeDependant(d, today)),
  }));

  res.json({ ...company, quotaPositions, expatriates });
});

router.patch('/:id', requireRole('officer', 'principal'), async (req, res) => {
  const { name, rcNumber, businessType, fullAddress, itfStatus, itfExpiry, nsitfStatus, nsitfExpiry } =
    req.body ?? {};
  const company = await prisma.company.update({
    where: { id: req.params.id },
    data: {
      name,
      rcNumber,
      businessType,
      fullAddress,
      itfStatus,
      itfExpiry: itfExpiry ? new Date(itfExpiry) : itfExpiry === null ? null : undefined,
      nsitfStatus,
      nsitfExpiry: nsitfExpiry ? new Date(nsitfExpiry) : nsitfExpiry === null ? null : undefined,
    },
  });
  res.json(company);
});

export default router;

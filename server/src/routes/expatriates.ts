import { Router } from 'express';
import { prisma } from '../lib/prisma';
import { requireAuth, requireRole } from '../middleware/auth';
import { serializeExpatriate, serializeDependant } from '../lib/serialize';

const router = Router();
router.use(requireAuth);

router.post('/companies/:companyId/expatriates', requireRole('officer', 'principal'), async (req, res) => {
  const body = req.body ?? {};
  if (!body.fullName) return res.status(400).json({ error: 'fullName is required' });
  const expat = await prisma.expatriate.create({
    data: {
      companyId: req.params.companyId,
      quotaPositionId: body.quotaPositionId ?? null,
      surnameInitial: body.surnameInitial,
      fullName: body.fullName,
      sex: body.sex,
      dateOfBirth: body.dateOfBirth ? new Date(body.dateOfBirth) : null,
      nationality: body.nationality,
      passportNo: body.passportNo,
      passportExpiry: body.passportExpiry ? new Date(body.passportExpiry) : null,
      ecerpacNo: body.ecerpacNo,
      aliensRegNo: body.aliensRegNo,
      biometricNo: body.biometricNo,
      permitType: body.permitType,
      cerpacGrantedDate: body.cerpacGrantedDate ? new Date(body.cerpacGrantedDate) : null,
      cerpacExpiryDate: body.cerpacExpiryDate ? new Date(body.cerpacExpiryDate) : null,
      placeTown: body.placeTown,
    },
  });
  res.status(201).json(expat);
});

router.get('/expatriates/:id', async (req, res) => {
  const expat = await prisma.expatriate.findUnique({
    where: { id: req.params.id },
    include: { quotaPosition: true, dependants: true, jobs: { include: { docItems: true } } },
  });
  if (!expat) return res.status(404).json({ error: 'Not found' });
  res.json({
    ...serializeExpatriate(expat),
    dependants: expat.dependants.map((d) => serializeDependant(d)),
  });
});

router.patch('/expatriates/:id', requireRole('officer', 'principal'), async (req, res) => {
  const body = req.body ?? {};
  const expat = await prisma.expatriate.update({
    where: { id: req.params.id },
    data: {
      quotaPositionId: body.quotaPositionId,
      surnameInitial: body.surnameInitial,
      fullName: body.fullName,
      sex: body.sex,
      dateOfBirth: body.dateOfBirth ? new Date(body.dateOfBirth) : body.dateOfBirth === null ? null : undefined,
      nationality: body.nationality,
      passportNo: body.passportNo,
      passportExpiry:
        body.passportExpiry ? new Date(body.passportExpiry) : body.passportExpiry === null ? null : undefined,
      ecerpacNo: body.ecerpacNo,
      aliensRegNo: body.aliensRegNo,
      biometricNo: body.biometricNo,
      permitType: body.permitType,
      cerpacGrantedDate:
        body.cerpacGrantedDate ? new Date(body.cerpacGrantedDate) : body.cerpacGrantedDate === null ? null : undefined,
      cerpacExpiryDate:
        body.cerpacExpiryDate ? new Date(body.cerpacExpiryDate) : body.cerpacExpiryDate === null ? null : undefined,
      placeTown: body.placeTown,
      status: body.status,
    },
  });
  res.json(expat);
});

router.post('/expatriates/:id/dependants', requireRole('officer', 'principal'), async (req, res) => {
  const body = req.body ?? {};
  if (!body.fullName || !body.relationship) {
    return res.status(400).json({ error: 'fullName and relationship are required' });
  }
  const dep = await prisma.dependant.create({
    data: {
      expatriateId: req.params.id,
      fullName: body.fullName,
      relationship: body.relationship,
      passportNo: body.passportNo,
      passportExpiry: body.passportExpiry ? new Date(body.passportExpiry) : null,
      ecerpacNo: body.ecerpacNo,
      permitType: body.permitType,
      grantedDate: body.grantedDate ? new Date(body.grantedDate) : null,
      expiryDate: body.expiryDate ? new Date(body.expiryDate) : null,
    },
  });
  res.status(201).json(dep);
});

router.patch('/dependants/:id', requireRole('officer', 'principal'), async (req, res) => {
  const body = req.body ?? {};
  const dep = await prisma.dependant.update({
    where: { id: req.params.id },
    data: {
      fullName: body.fullName,
      relationship: body.relationship,
      passportNo: body.passportNo,
      passportExpiry: body.passportExpiry ? new Date(body.passportExpiry) : body.passportExpiry === null ? null : undefined,
      ecerpacNo: body.ecerpacNo,
      permitType: body.permitType,
      grantedDate: body.grantedDate ? new Date(body.grantedDate) : body.grantedDate === null ? null : undefined,
      expiryDate: body.expiryDate ? new Date(body.expiryDate) : body.expiryDate === null ? null : undefined,
      status: body.status,
    },
  });
  res.json(dep);
});

export default router;

import { Router } from 'express';
import { requireAuth } from '../middleware/auth';
import { JOB_TYPES } from '../lib/jobTypes';

const router = Router();
router.use(requireAuth);

router.get('/job-types', (_req, res) => {
  res.json(JOB_TYPES);
});

export default router;

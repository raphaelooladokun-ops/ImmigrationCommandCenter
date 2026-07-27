import 'dotenv/config';
import express from 'express';
import cors from 'cors';
import authRoutes from './routes/auth';
import companyRoutes from './routes/companies';
import quotaPositionRoutes from './routes/quotaPositions';
import expatriateRoutes from './routes/expatriates';
import jobRoutes from './routes/jobs';
import monthlyReturnRoutes from './routes/monthlyReturns';
import principalRoutes from './routes/principal';
import metaRoutes from './routes/meta';

const app = express();
app.use(cors());
app.use(express.json());

app.get('/api/health', (_req, res) => res.json({ ok: true }));

app.use('/api/auth', authRoutes);
app.use('/api/meta', metaRoutes);
app.use('/api/companies', companyRoutes);
app.use('/api', quotaPositionRoutes);
app.use('/api', expatriateRoutes);
app.use('/api/jobs', jobRoutes);
app.use('/api', monthlyReturnRoutes);
app.use('/api/principal', principalRoutes);

const PORT = Number(process.env.PORT) || 4000;
app.listen(PORT, () => {
  console.log(`ICC server listening on port ${PORT}`);
});

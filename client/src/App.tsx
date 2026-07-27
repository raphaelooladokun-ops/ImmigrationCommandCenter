import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider, useAuth } from './auth/AuthContext';
import { Layout } from './components/Layout';
import { LoginPage } from './pages/LoginPage';
import { OfficerHome } from './pages/OfficerHome';
import { CompanyListPage } from './pages/CompanyListPage';
import { CompanyDetailPage } from './pages/CompanyDetailPage';
import { QuotaPositionDetailPage } from './pages/QuotaPositionDetailPage';
import { ExpatriateDetailPage } from './pages/ExpatriateDetailPage';
import { JobDetailPage } from './pages/JobDetailPage';
import { MonthlyReturnsListPage } from './pages/MonthlyReturnsListPage';
import { MonthlyReturnDetailPage } from './pages/MonthlyReturnDetailPage';
import { ClientHome } from './pages/ClientHome';
import { PrincipalHome } from './pages/PrincipalHome';

function RequireAuth({ children }: { children: React.ReactNode }) {
  const { user } = useAuth();
  if (!user) return <Navigate to="/login" replace />;
  return <Layout>{children}</Layout>;
}

function HomeRoute() {
  const { user } = useAuth();
  if (user?.role === 'client') return <ClientHome />;
  if (user?.role === 'principal') return <PrincipalHome />;
  return <OfficerHome />;
}

function AppRoutes() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route path="/" element={<RequireAuth><HomeRoute /></RequireAuth>} />
      <Route path="/principal" element={<RequireAuth><PrincipalHome /></RequireAuth>} />
      <Route path="/companies" element={<RequireAuth><CompanyListPage /></RequireAuth>} />
      <Route path="/companies/:id" element={<RequireAuth><CompanyDetailPage /></RequireAuth>} />
      <Route path="/companies/:id/returns" element={<RequireAuth><MonthlyReturnsListPage /></RequireAuth>} />
      <Route path="/returns/:id" element={<RequireAuth><MonthlyReturnDetailPage /></RequireAuth>} />
      <Route path="/positions/:id" element={<RequireAuth><QuotaPositionDetailPage /></RequireAuth>} />
      <Route path="/expatriates/:id" element={<RequireAuth><ExpatriateDetailPage /></RequireAuth>} />
      <Route path="/jobs/:id" element={<RequireAuth><JobDetailPage /></RequireAuth>} />
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}

function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <AppRoutes />
      </AuthProvider>
    </BrowserRouter>
  );
}

export default App;

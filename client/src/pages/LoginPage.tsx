import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../auth/AuthContext';
import { ApiError } from '../api/client';

export function LoginPage() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    setBusy(true);
    try {
      await login(email, password);
      navigate('/');
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Login failed');
    } finally {
      setBusy(false);
    }
  }

  return (
    <div style={{ minHeight: '100vh', display: 'flex', alignItems: 'center', justifyContent: 'center', background: 'var(--grey-bg)' }}>
      <div className="card" style={{ width: 380, maxWidth: '92vw' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem', marginBottom: '1.5rem' }}>
          <div style={{ width: 36, height: 36, borderRadius: 9, background: 'linear-gradient(135deg, var(--teal), var(--navy))' }} />
          <div>
            <div className="title" style={{ fontSize: '1.2rem' }}>Rabbi Consult</div>
            <div className="subtitle" style={{ fontSize: '0.8rem' }}>Immigration Compliance Command Center</div>
          </div>
        </div>
        <form onSubmit={onSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '0.8rem' }}>
          <label style={{ display: 'flex', flexDirection: 'column', gap: 4 }}>
            <span className="subtitle" style={{ fontSize: '0.8rem' }}>Email</span>
            <input
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              style={{ padding: '0.55rem 0.7rem', borderRadius: 8, border: '1px solid var(--border)' }}
              placeholder="officer@rabbiconsult.com"
            />
          </label>
          <label style={{ display: 'flex', flexDirection: 'column', gap: 4 }}>
            <span className="subtitle" style={{ fontSize: '0.8rem' }}>Password</span>
            <input
              type="password"
              required
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              style={{ padding: '0.55rem 0.7rem', borderRadius: 8, border: '1px solid var(--border)' }}
              placeholder="password123"
            />
          </label>
          {error && <div style={{ color: 'var(--red)', fontSize: '0.85rem', fontWeight: 700 }}>{error}</div>}
          <button className="btn" disabled={busy} type="submit" style={{ marginTop: '0.4rem' }}>
            {busy ? 'Signing in…' : 'Sign in'}
          </button>
        </form>
        <div style={{ marginTop: '1.2rem', fontSize: '0.78rem', color: 'var(--text-muted)', lineHeight: 1.6 }}>
          Demo logins (password: <code>password123</code>):
          <br />officer@rabbiconsult.com
          <br />principal@rabbiconsult.com
          <br />client@geetaplastic.com
        </div>
      </div>
    </div>
  );
}

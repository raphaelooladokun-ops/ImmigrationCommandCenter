import { type ReactNode, useEffect, useState } from 'react';
import { NavLink, useNavigate } from 'react-router-dom';
import { useAuth } from '../auth/AuthContext';
import { api } from '../api/client';

function NavItem({ to, children }: { to: string; children: ReactNode }) {
  return (
    <NavLink
      to={to}
      style={({ isActive }) => ({
        padding: '0.5rem 0.9rem',
        borderRadius: 8,
        fontWeight: 700,
        fontSize: '0.9rem',
        textDecoration: 'none',
        color: isActive ? 'white' : 'var(--navy)',
        background: isActive ? 'var(--navy)' : 'transparent',
        whiteSpace: 'nowrap',
      })}
    >
      {children}
    </NavLink>
  );
}

export function Layout({ children }: { children: ReactNode }) {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [redCellCount, setRedCellCount] = useState<number | null>(null);

  useEffect(() => {
    if (!user || user.role === 'client') return;
    let cancelled = false;
    const load = () => {
      api
        .get<{ redCellCount: number }>('/jobs/triage')
        .then((d) => !cancelled && setRedCellCount(d.redCellCount))
        .catch(() => {});
    };
    load();
    const id = setInterval(load, 60_000);
    return () => {
      cancelled = true;
      clearInterval(id);
    };
  }, [user]);

  return (
    <div style={{ minHeight: '100%', display: 'flex', flexDirection: 'column' }}>
      <header
        style={{
          background: 'white',
          borderBottom: '1px solid var(--border)',
          padding: '0.75rem 1.25rem',
          display: 'flex',
          alignItems: 'center',
          gap: '1rem',
          flexWrap: 'wrap',
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          <div
            style={{
              width: 30,
              height: 30,
              borderRadius: 7,
              background: 'linear-gradient(135deg, var(--teal), var(--navy))',
            }}
          />
          <span className="title" style={{ fontSize: '1.15rem' }}>
            Rabbi Consult
          </span>
        </div>
        {user && (
          <nav style={{ display: 'flex', gap: '0.25rem', flex: 1, flexWrap: 'wrap' }}>
            {user.role === 'officer' && (
              <>
                <NavItem to="/">
                  Home {redCellCount ? <span className="pill pill-expired" style={{ marginLeft: 6 }}>{redCellCount}</span> : null}
                </NavItem>
                <NavItem to="/companies">Companies</NavItem>
                <NavItem to="/principal">Principal view</NavItem>
              </>
            )}
            {user.role === 'principal' && (
              <>
                <NavItem to="/">
                  Overview {redCellCount ? <span className="pill pill-expired" style={{ marginLeft: 6 }}>{redCellCount}</span> : null}
                </NavItem>
                <NavItem to="/companies">Companies</NavItem>
              </>
            )}
            {user.role === 'client' && <NavItem to="/">My company</NavItem>}
          </nav>
        )}
        {user && (
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
            <span style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>
              {user.fullName} · <strong style={{ color: 'var(--navy)' }}>{user.role}</strong>
            </span>
            <button
              className="btn secondary"
              onClick={() => {
                logout();
                navigate('/login');
              }}
            >
              Log out
            </button>
          </div>
        )}
      </header>
      <main style={{ flex: 1, padding: '1.25rem', maxWidth: 1200, width: '100%', margin: '0 auto' }}>{children}</main>
    </div>
  );
}

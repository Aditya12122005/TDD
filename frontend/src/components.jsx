import { Link, NavLink, Outlet, Navigate } from 'react-router-dom'
import { CalendarDays, Compass, LayoutDashboard, LogOut, Menu, Ticket, X } from 'lucide-react'
import { useState } from 'react'
import { useAuth } from './AuthContext'

export function Layout() {
  const { user, logout } = useAuth()
  const [open, setOpen] = useState(false)
  return <>
    <header className="topbar">
      <div className="nav-wrap">
        <Link to="/" className="brand"><span className="brand-mark"><Ticket size={19} /></span>eventide<span className="brand-dot">.</span></Link>
        <button className="mobile-menu icon-button" onClick={() => setOpen(!open)} aria-label="Toggle navigation">{open ? <X /> : <Menu />}</button>
        <nav className={open ? 'nav-links nav-open' : 'nav-links'}>
          <NavLink to="/events"><Compass size={16} /> Discover</NavLink>
          {user && user.role === 'customer' && <NavLink to="/my-bookings"><Ticket size={16} /> My tickets</NavLink>}
          {user?.role === 'admin' && <NavLink to="/admin"><LayoutDashboard size={16} /> Admin</NavLink>}
        </nav>
        <div className="nav-actions">
          {user ? <>
            <Link className="nav-user" to={user.role === 'admin' ? '/admin' : '/dashboard'}><span className="avatar">{user.full_name?.[0]?.toUpperCase()}</span><span>{user.full_name?.split(' ')[0]}</span></Link>
            <button className="button button-quiet button-small" onClick={logout}><LogOut size={15} /> Sign out</button>
          </> : <><Link className="button button-quiet button-small" to="/login">Sign in</Link><Link className="button button-dark button-small" to="/register">Create account</Link></>}
        </div>
      </div>
    </header>
    <main className="page-shell"><Outlet /></main>
    <footer className="footer"><Link to="/" className="brand"><span className="brand-mark"><Ticket size={17} /></span>eventide<span className="brand-dot">.</span></Link><span>Find your next favorite night out.</span><span>© 2026 Eventide</span></footer>
  </>
}

export function ProtectedRoute({ admin = false }) {
  const { user, loading } = useAuth()
  if (loading) return <div className="page-loader"><span className="spinner" />Checking your account…</div>
  if (!user) return <Navigate to="/login" replace />
  if (admin && user.role !== 'admin') return <Navigate to="/dashboard" replace />
  return <Outlet />
}

export function Loading({ label = 'Loading…' }) {
  return <div className="loading-block"><span className="spinner" />{label}</div>
}

export function EmptyState({ icon: Icon = CalendarDays, title, body, action }) {
  return <div className="empty-state"><span className="empty-icon"><Icon size={24} /></span><h3>{title}</h3><p>{body}</p>{action}</div>
}

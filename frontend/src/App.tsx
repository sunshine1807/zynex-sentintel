import { BrowserRouter, Routes, Route, NavLink } from 'react-router-dom'
import { useState, useEffect } from 'react'
import {
  LayoutDashboard,
  Send,
  Eye,
  Bell,
  Activity,
} from 'lucide-react'
import Dashboard from './pages/Dashboard'
import ArticleDetail from './pages/ArticleDetail'
import SubmitArticle from './pages/SubmitArticle'
import Watchlist from './pages/Watchlist'
import Alerts from './pages/Alerts'
import { fetchAlerts } from './services/api'

const navItems = [
  { to: '/', label: 'Overview', icon: LayoutDashboard },
  { to: '/submit', label: 'Analyze', icon: Send },
  { to: '/watchlist', label: 'Watchlist', icon: Eye },
  { to: '/alerts', label: 'Alerts', icon: Bell },
]

function App() {
  const [unreadCount, setUnreadCount] = useState(0)

  useEffect(() => {
    fetchAlerts()
      .then((data: any[]) => setUnreadCount(data.filter((a: any) => !a.is_read).length))
      .catch(() => {})
    const interval = setInterval(() => {
      fetchAlerts()
        .then((data: any[]) => setUnreadCount(data.filter((a: any) => !a.is_read).length))
        .catch(() => {})
    }, 15000)
    return () => clearInterval(interval)
  }, [])

  return (
    <BrowserRouter>
      <div className="flex h-screen" style={{ background: 'var(--ink-900)' }}>
        {/* Sidebar */}
        <aside
          className="w-[220px] flex flex-col border-r"
          style={{
            background: 'var(--ink-800)',
            borderColor: 'var(--ink-600)',
          }}
        >
          {/* Logo */}
          <div className="p-5 border-b" style={{ borderColor: 'var(--ink-600)' }}>
            <div className="flex items-center gap-2.5">
              <div
                className="w-8 h-8 rounded-lg flex items-center justify-center"
                style={{ background: 'var(--accent-glow)', border: '1px solid var(--accent-dim)' }}
              >
                <Activity size={16} style={{ color: 'var(--accent)' }} />
              </div>
              <div>
                <h1
                  className="font-headline text-[18px] leading-tight"
                  style={{ color: 'white' }}
                >
                  Sentinel
                </h1>
                <p className="text-[10px] font-mono-data tracking-widest uppercase" style={{ color: 'var(--ink-400)' }}>
                  News Intel
                </p>
              </div>
            </div>
          </div>

          {/* Navigation */}
          <nav className="flex-1 p-3 space-y-1">
            {navItems.map(({ to, label, icon: Icon }) => (
              <NavLink
                key={to}
                to={to}
                end={to === '/'}
                className={({ isActive }) =>
                  `flex items-center gap-3 px-3 py-2.5 rounded-lg text-[13px] font-medium transition-all duration-200 relative ${
                    isActive ? '' : ''
                  }`
                }
                style={({ isActive }) => ({
                  background: isActive ? 'var(--accent-glow)' : 'transparent',
                  color: isActive ? 'var(--accent)' : 'var(--ink-200)',
                  borderLeft: isActive ? '2px solid var(--accent)' : '2px solid transparent',
                })}
              >
                <Icon size={16} />
                {label}
                {to === '/alerts' && unreadCount > 0 && (
                  <span
                    className="ml-auto text-[10px] font-mono-data px-1.5 py-0.5 rounded-full"
                    style={{
                      background: 'var(--negative)',
                      color: 'white',
                      minWidth: '18px',
                      textAlign: 'center',
                    }}
                  >
                    {unreadCount}
                  </span>
                )}
              </NavLink>
            ))}
          </nav>

          {/* Footer */}
          <div className="p-4 border-t" style={{ borderColor: 'var(--ink-600)' }}>
            <p className="text-[10px] font-mono-data" style={{ color: 'var(--ink-400)' }}>
              FinBERT Sentiment Engine
            </p>
            <p className="text-[9px] font-mono-data mt-0.5" style={{ color: 'var(--ink-500)' }}>
              Hackathon MVP v1.0
            </p>
          </div>
        </aside>

        {/* Main content */}
        <main className="flex-1 overflow-y-auto bg-mesh">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/article/:id" element={<ArticleDetail />} />
            <Route path="/submit" element={<SubmitArticle />} />
            <Route path="/watchlist" element={<Watchlist />} />
            <Route path="/alerts" element={<Alerts />} />
          </Routes>
        </main>
      </div>
    </BrowserRouter>
  )
}

export default App

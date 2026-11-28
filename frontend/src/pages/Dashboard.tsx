import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import {
  PieChart, Pie, Cell, Tooltip, ResponsiveContainer,
} from 'recharts'
import {
  Newspaper, Building2, TrendingUp, Minus, TrendingDown, AlertTriangle,
  Search, Activity,
} from 'lucide-react'
import { fetchDashboard, fetchNews, fetchCompanies } from '../services/api'

/* ── colour maps ────────────────────────────────────────────── */

const SENTIMENT_PILL: Record<string, { bg: string; border: string; text: string; dot: string }> = {
  positive: { bg: 'rgba(52,211,153,.12)', border: 'var(--positive)', text: 'var(--positive)', dot: 'var(--positive)' },
  neutral:  { bg: 'rgba(148,163,184,.12)', border: 'var(--neutral)',  text: 'var(--neutral)',  dot: 'var(--neutral)' },
  negative: { bg: 'rgba(248,113,113,.12)', border: 'var(--negative)', text: 'var(--negative)', dot: 'var(--negative)' },
}

const BAND_DOT: Record<string, string> = {
  low:    'var(--band-low)',
  medium: 'var(--band-medium)',
  high:   'var(--band-high)',
}

/* ── tiny components ────────────────────────────────────────── */

function SentimentBadge({ sentiment }: { sentiment: string }) {
  const s = SENTIMENT_PILL[sentiment] || SENTIMENT_PILL.neutral
  return (
    <span
      className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-medium capitalize"
      style={{ background: s.bg, color: s.text, border: `1px solid ${s.border}` }}
    >
      <span className="w-1.5 h-1.5 rounded-full" style={{ background: s.dot }} />
      {sentiment}
    </span>
  )
}

function AttentionDot({ band, score }: { band: string; score: number }) {
  const color = BAND_DOT[band] || BAND_DOT.medium
  return (
    <span className="inline-flex items-center gap-1.5 font-mono-data text-xs" style={{ color }}>
      <span className="w-2 h-2 rounded-full" style={{ background: color }} />
      {score?.toFixed(1)}
    </span>
  )
}

/* ── page ───────────────────────────────────────────────────── */

export default function Dashboard() {
  const [dashboard, setDashboard] = useState<any>(null)
  const [articles, setArticles]   = useState<any[]>([])
  const [companies, setCompanies] = useState<any[]>([])
  const [loading, setLoading]     = useState<boolean>(true)
  const [error, setError]         = useState<any>(null)
  const [search, setSearch]               = useState<string>('')
  const [sentimentFilter, setSentimentFilter] = useState<string>('')
  const [companyFilter, setCompanyFilter]     = useState<string>('')
  const [watchlistOnly, setWatchlistOnly]     = useState<boolean>(false)

  /* initial load */
  useEffect(() => {
    Promise.all([fetchDashboard(), fetchCompanies()])
      .then(([d, c]: any) => { setDashboard(d); setCompanies(c) })
      .catch((e: any) => setError(e.message))
      .finally(() => setLoading(false))
  }, [])

  /* news reload on filter change */
  useEffect(() => {
    const params: any = {}
    if (search)          params.search        = search
    if (sentimentFilter) params.sentiment      = sentimentFilter
    if (companyFilter)   params.company_id     = companyFilter
    if (watchlistOnly)   params.watchlist_only = true
    fetchNews(params).then(setArticles).catch(() => {})
  }, [search, sentimentFilter, companyFilter, watchlistOnly])

  /* ── loading state ─────────────────────────────────── */
  if (loading) {
    return (
      <div className="flex items-center justify-center h-full" style={{ background: 'var(--ink-900)' }}>
        <Activity className="animate-pulse" size={36} style={{ color: 'var(--accent)' }} />
      </div>
    )
  }

  /* ── error state ───────────────────────────────────── */
  if (error) {
    return (
      <div className="p-6" style={{ background: 'var(--ink-900)' }}>
        <div
          className="rounded-lg p-4 text-sm"
          style={{ background: 'rgba(248,113,113,.08)', border: '1px solid var(--negative)', color: 'var(--negative)' }}
        >
          Failed to load dashboard: {error}
        </div>
      </div>
    )
  }

  /* ── data ───────────────────────────────────────────── */
  const pieData = [
    { name: 'Positive', value: dashboard?.positive_count || 0 },
    { name: 'Neutral',  value: dashboard?.neutral_count  || 0 },
    { name: 'Negative', value: dashboard?.negative_count || 0 },
  ]
  const PIE_COLORS = ['#34d399', '#94a3b8', '#f87171']

  const statCards = [
    { label: 'Total Articles',    value: dashboard?.total_articles    ?? 0, icon: Newspaper,      glow: 'var(--accent)' },
    { label: 'Companies Matched', value: dashboard?.companies_matched ?? 0, icon: Building2,       glow: 'var(--accent)' },
    { label: 'Positive',          value: dashboard?.positive_count    ?? 0, icon: TrendingUp,      glow: 'var(--positive)' },
    { label: 'Neutral',           value: dashboard?.neutral_count     ?? 0, icon: Minus,           glow: 'var(--neutral)' },
    { label: 'Negative',          value: dashboard?.negative_count    ?? 0, icon: TrendingDown,    glow: 'var(--negative)' },
    { label: 'High Attention',    value: dashboard?.high_attention_count ?? 0, icon: AlertTriangle, glow: '#fbbf24' },
  ]

  const highestAttention = (matches: any[]) => {
    if (!matches || matches.length === 0) return null
    return matches.reduce((best: any, m: any) => (m.attention_score > (best?.attention_score ?? -1) ? m : best), null)
  }

  /* ── render ─────────────────────────────────────────── */
  return (
    <div className="p-6 md:p-8 space-y-8" style={{ background: 'var(--ink-900)', color: 'var(--ink-100)', minHeight: '100vh' }}>

      {/* ── header ──────────────────────────────────────── */}
      <div>
        <h1 className="font-headline italic text-4xl" style={{ color: 'var(--ink-100)' }}>
          Market Pulse
        </h1>
        <p className="font-mono-data text-xs mt-1" style={{ color: 'var(--ink-400, #64748b)' }}>
          LIVE INTELLIGENCE FEED &bull; {new Date().toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric', year: 'numeric' })}
        </p>
      </div>

      {/* ── stat cards ──────────────────────────────────── */}
      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4 stagger-children">
        {statCards.map(({ label, value, icon: Icon, glow }: any) => (
          <div key={label} className="card animate-reveal" style={{ position: 'relative', overflow: 'hidden' }}>
            <div className="flex items-start gap-3 p-4">
              <div
                className="p-2 rounded-lg"
                style={{ background: `${glow}18` }}
              >
                <Icon size={18} style={{ color: glow, filter: `drop-shadow(0 0 6px ${glow})` }} />
              </div>
              <div>
                <p className="font-mono-data text-3xl font-bold" style={{ color: 'var(--ink-100)' }}>{value}</p>
                <p className="text-xs mt-0.5" style={{ color: 'var(--ink-400, #64748b)' }}>{label}</p>
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* ── chart + alerts row ──────────────────────────── */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">

        {/* pie chart */}
        <div className="card p-5">
          <h2 className="text-sm font-semibold mb-4" style={{ color: 'var(--ink-200, #cbd5e1)' }}>Sentiment Distribution</h2>
          {pieData.every((d: any) => d.value === 0) ? (
            <p className="text-sm text-center py-10" style={{ color: 'var(--ink-500, #475569)' }}>No data yet</p>
          ) : (
            <ResponsiveContainer width="100%" height={220}>
              <PieChart>
                <Pie data={pieData} cx="50%" cy="50%" innerRadius={50} outerRadius={80} paddingAngle={3} dataKey="value" stroke="none">
                  {pieData.map((_: any, i: number) => (
                    <Cell key={i} fill={PIE_COLORS[i]} />
                  ))}
                </Pie>
                <Tooltip
                  contentStyle={{
                    background: 'var(--ink-800, #1e293b)',
                    border: '1px solid var(--ink-600, #334155)',
                    borderRadius: 8,
                    color: 'var(--ink-100)',
                    fontSize: 12,
                  }}
                  itemStyle={{ color: 'var(--ink-100)' }}
                />
              </PieChart>
            </ResponsiveContainer>
          )}
          <div className="flex justify-center gap-5 mt-3">
            {pieData.map((d: any, i: number) => (
              <div key={d.name} className="flex items-center gap-1.5 text-xs" style={{ color: 'var(--ink-300, #94a3b8)' }}>
                <span className="w-2.5 h-2.5 rounded-full" style={{ backgroundColor: PIE_COLORS[i] }} />
                {d.name} ({d.value})
              </div>
            ))}
          </div>
        </div>

        {/* recent alerts */}
        <div className="lg:col-span-2 card p-5">
          <div className="flex items-center gap-2 mb-4">
            <AlertTriangle size={16} style={{ color: '#fbbf24' }} />
            <h2 className="text-sm font-semibold" style={{ color: 'var(--ink-200, #cbd5e1)' }}>Recent Alerts</h2>
          </div>
          {(!dashboard?.recent_alerts || dashboard.recent_alerts.length === 0) ? (
            <p className="text-sm text-center py-10" style={{ color: 'var(--ink-500, #475569)' }}>No recent alerts</p>
          ) : (
            <div className="space-y-2">
              {dashboard.recent_alerts.slice(0, 5).map((alert: any) => (
                <div
                  key={alert.id}
                  className="rounded-lg p-3 flex gap-3"
                  style={{
                    background: 'var(--ink-800, #1e293b)',
                    borderLeft: alert.is_read ? '3px solid transparent' : '3px solid #fbbf24',
                  }}
                >
                  <div className="min-w-0 flex-1">
                    <div className="flex items-center gap-2 mb-0.5">
                      <span className="font-medium text-sm" style={{ color: 'var(--ink-100)' }}>{alert.company_name}</span>
                      <span
                        className="font-mono-data text-xs px-1.5 py-0.5 rounded"
                        style={{ background: 'var(--ink-700, #334155)', color: 'var(--accent)' }}
                      >
                        {alert.ticker}
                      </span>
                    </div>
                    <Link
                      to={`/article/${alert.article_id}`}
                      className="text-sm hover:underline truncate block"
                      style={{ color: 'var(--accent)' }}
                    >
                      {alert.article_title}
                    </Link>
                    <p className="text-xs mt-0.5" style={{ color: 'var(--ink-400, #64748b)' }}>{alert.message}</p>
                  </div>
                  <span className="font-mono-data text-xs whitespace-nowrap" style={{ color: 'var(--ink-500, #475569)' }}>
                    {new Date(alert.created_at).toLocaleDateString()}
                  </span>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* ── news feed ───────────────────────────────────── */}
      <div>
        <h2 className="text-sm font-semibold mb-4" style={{ color: 'var(--ink-200, #cbd5e1)' }}>News Feed</h2>

        {/* filters */}
        <div className="flex flex-wrap items-center gap-3 mb-5">
          <div className="relative flex-1 min-w-[200px]">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2" size={16} style={{ color: 'var(--ink-500, #475569)' }} />
            <input
              type="text"
              placeholder="Search articles…"
              value={search}
              onChange={(e: any) => setSearch(e.target.value)}
              className="input-dark w-full pl-9 pr-3 py-2 text-sm rounded-lg"
            />
          </div>
          <select
            value={sentimentFilter}
            onChange={(e: any) => setSentimentFilter(e.target.value)}
            className="input-dark px-3 py-2 text-sm rounded-lg"
          >
            <option value="">All Sentiments</option>
            <option value="positive">Positive</option>
            <option value="neutral">Neutral</option>
            <option value="negative">Negative</option>
          </select>
          <select
            value={companyFilter}
            onChange={(e: any) => setCompanyFilter(e.target.value)}
            className="input-dark px-3 py-2 text-sm rounded-lg"
          >
            <option value="">All Companies</option>
            {companies.map((c: any) => (
              <option key={c.id} value={c.id}>{c.name} ({c.ticker})</option>
            ))}
          </select>
          <label className="flex items-center gap-2 text-sm cursor-pointer" style={{ color: 'var(--ink-300, #94a3b8)' }}>
            <input
              type="checkbox"
              checked={watchlistOnly}
              onChange={(e: any) => setWatchlistOnly(e.target.checked)}
              className="rounded"
              style={{ accentColor: 'var(--accent)' }}
            />
            Watchlist only
          </label>
        </div>

        {/* article list */}
        {articles.length === 0 ? (
          <p className="text-sm text-center py-10" style={{ color: 'var(--ink-500, #475569)' }}>No articles found</p>
        ) : (
          <div className="space-y-3 stagger-children">
            {articles.map((article: any) => {
              const best = highestAttention(article.matches)
              return (
                <div
                  key={article.id}
                  className="card card-glow animate-reveal p-4"
                >
                  <div className="flex items-start justify-between gap-3">
                    <div className="min-w-0 flex-1">
                      <Link
                        to={`/article/${article.id}`}
                        className="text-base font-medium hover:underline"
                        style={{ color: 'var(--ink-100)' }}
                      >
                        {article.title}
                      </Link>
                      <div className="flex items-center gap-2 mt-1.5">
                        <span className="font-mono-data text-xs" style={{ color: 'var(--ink-400, #64748b)' }}>
                          {article.source_name || 'Unknown'}
                        </span>
                        {article.is_demo && (
                          <span
                            className="font-mono-data px-1.5 py-0.5 rounded text-xs font-medium"
                            style={{ background: 'rgba(0,229,195,.12)', color: 'var(--accent)', border: '1px solid var(--accent)' }}
                          >
                            DEMO
                          </span>
                        )}
                        <span className="font-mono-data text-xs" style={{ color: 'var(--ink-500, #475569)' }}>
                          {new Date(article.published_at || article.created_at).toLocaleDateString()}
                        </span>
                      </div>

                      {/* company match tags */}
                      {article.matches && article.matches.length > 0 && (
                        <div className="flex flex-wrap gap-1.5 mt-2.5">
                          {article.matches.map((m: any) => (
                            <span
                              key={m.id}
                              className="px-2 py-0.5 rounded text-xs"
                              style={{
                                border: '1px solid var(--accent)',
                                color: 'var(--accent)',
                                background: 'rgba(0,229,195,.06)',
                              }}
                            >
                              {m.company_name} ({m.ticker})
                            </span>
                          ))}
                        </div>
                      )}
                    </div>

                    <div className="flex items-center gap-3 shrink-0">
                      {article.sentiment && <SentimentBadge sentiment={article.sentiment} />}
                      {best && <AttentionDot band={best.attention_band} score={best.attention_score} />}
                    </div>
                  </div>
                </div>
              )
            })}
          </div>
        )}
      </div>
    </div>
  )
}

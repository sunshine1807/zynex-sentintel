import { useState, useEffect } from 'react'
import { Eye, EyeOff, Loader2, Save, Building2 } from 'lucide-react'
import {
  fetchCompanies, addToWatchlist, removeFromWatchlist,
  fetchSettings, updateSettings,
} from '../services/api'

export default function Watchlist() {
  const [companies, setCompanies] = useState<any[]>([])
  const [, setSettings] = useState<any[]>([])
  const [loading, setLoading] = useState<boolean>(true)
  const [error, setError] = useState<any>(null)
  const [togglingId, setTogglingId] = useState<any>(null)
  const [threshold, setThreshold] = useState<number>(50)
  const [savingThreshold, setSavingThreshold] = useState<boolean>(false)
  const [saveSuccess, setSaveSuccess] = useState<boolean>(false)

  useEffect(() => {
    Promise.all([fetchCompanies(), fetchSettings()])
      .then(([c, s]: any) => {
        setCompanies(c)
        setSettings(s)
        const th = s.find((x: any) => x.key === 'attention_threshold')
        if (th) setThreshold(Number(th.value))
      })
      .catch((e: any) => setError(e.message))
      .finally(() => setLoading(false))
  }, [])

  async function toggleWatch(company: any) {
    setTogglingId(company.id)
    try {
      if (company.is_watched) {
        await removeFromWatchlist(company.id)
      } else {
        await addToWatchlist(company.id)
      }
      setCompanies((prev: any[]) =>
        prev.map((c: any) => c.id === company.id ? { ...c, is_watched: !c.is_watched } : c)
      )
    } catch (e: any) {
      setError(e.message)
    } finally {
      setTogglingId(null)
    }
  }

  async function saveThreshold() {
    setSavingThreshold(true)
    setSaveSuccess(false)
    try {
      await updateSettings('attention_threshold', String(threshold))
      setSaveSuccess(true)
      setTimeout(() => setSaveSuccess(false), 2000)
    } catch (e: any) {
      setError(e.message)
    } finally {
      setSavingThreshold(false)
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-full">
        <Loader2 className="animate-spin" size={32} style={{ color: 'var(--accent, #00e5c3)' }} />
      </div>
    )
  }

  const watched = companies.filter((c: any) => c.is_watched)

  return (
    <div className="p-6 space-y-8">
      {/* Header */}
      <div>
        <h1
          className="font-headline text-3xl italic"
          style={{ color: 'var(--ink-100, #f1f5f9)' }}
        >
          Radar
        </h1>
        <p
          className="font-mono-data text-sm mt-1"
          style={{ color: 'var(--ink-300, #94a3b8)' }}
        >
          Track companies and configure alert sensitivity
        </p>
      </div>

      {error && (
        <div
          className="rounded-lg p-4 text-sm"
          style={{
            backgroundColor: 'rgba(248, 113, 113, 0.08)',
            border: '1px solid rgba(248, 113, 113, 0.25)',
            color: 'var(--negative, #f87171)',
          }}
        >
          {error}
        </div>
      )}

      {/* Settings */}
      <div className="card p-6">
        <h2
          className="font-mono-data text-xs uppercase tracking-wider mb-5"
          style={{ color: 'var(--ink-300, #94a3b8)' }}
        >
          Alert Threshold
        </h2>
        <div className="max-w-lg">
          <div className="flex items-end gap-6 mb-3">
            <div className="flex-1">
              <input
                type="range"
                min={0}
                max={100}
                value={threshold}
                onChange={(e: any) => setThreshold(Number(e.target.value))}
                className="w-full h-2 rounded-full appearance-none cursor-pointer"
                style={{
                  background: `linear-gradient(to right, var(--accent, #00e5c3) 0%, var(--accent, #00e5c3) ${threshold}%, var(--ink-600, #334155) ${threshold}%, var(--ink-600, #334155) 100%)`,
                  accentColor: 'var(--accent, #00e5c3)',
                }}
              />
            </div>
            <span
              className="font-mono-data text-3xl font-bold tabular-nums"
              style={{ color: 'var(--accent, #00e5c3)', minWidth: '3ch', textAlign: 'right' }}
            >
              {threshold}
            </span>
          </div>
          <p
            className="font-mono-data text-xs"
            style={{ color: 'var(--ink-400, #64748b)' }}
          >
            Alerts trigger when a company&apos;s attention score meets or exceeds this value.
          </p>
          <div className="flex items-center gap-3 mt-4">
            <button
              onClick={saveThreshold}
              disabled={savingThreshold}
              className="btn-primary inline-flex items-center gap-2"
            >
              {savingThreshold ? <Loader2 size={14} className="animate-spin" /> : <Save size={14} />}
              Save
            </button>
            {saveSuccess && (
              <span
                className="font-mono-data text-sm font-medium animate-fade"
                style={{ color: 'var(--accent, #00e5c3)' }}
              >
                Saved
              </span>
            )}
          </div>
        </div>
      </div>

      {/* Watched companies */}
      <div>
        <div className="flex items-center gap-2 mb-4">
          <Eye size={16} style={{ color: 'var(--accent, #00e5c3)' }} />
          <h2
            className="text-sm font-semibold"
            style={{ color: 'var(--ink-200, #cbd5e1)' }}
          >
            Watched Companies
          </h2>
          <span
            className="font-mono-data text-xs px-2 py-0.5 rounded-full"
            style={{
              color: 'var(--accent, #00e5c3)',
              backgroundColor: 'rgba(0, 229, 195, 0.1)',
            }}
          >
            {watched.length}
          </span>
        </div>

        {watched.length === 0 ? (
          <div
            className="card p-8 text-center"
            style={{ borderStyle: 'dashed' }}
          >
            <EyeOff
              size={32}
              className="mx-auto mb-2"
              style={{ color: 'var(--ink-500, #475569)' }}
            />
            <p
              className="font-mono-data text-sm"
              style={{ color: 'var(--ink-400, #64748b)' }}
            >
              No companies on your radar yet. Add some below.
            </p>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3 stagger-children">
            {watched.map((company: any) => (
              <CompanyCard
                key={company.id}
                company={company}
                togglingId={togglingId}
                onToggle={toggleWatch}
              />
            ))}
          </div>
        )}
      </div>

      {/* All companies */}
      <div>
        <div className="flex items-center gap-2 mb-4">
          <Building2 size={16} style={{ color: 'var(--ink-400, #64748b)' }} />
          <h2
            className="text-sm font-semibold"
            style={{ color: 'var(--ink-200, #cbd5e1)' }}
          >
            All Companies
          </h2>
          <span
            className="font-mono-data text-xs px-2 py-0.5 rounded-full"
            style={{
              color: 'var(--ink-300, #94a3b8)',
              backgroundColor: 'var(--ink-700, #1e293b)',
            }}
          >
            {companies.length}
          </span>
        </div>

        {companies.length === 0 ? (
          <div className="card p-8 text-center">
            <p
              className="font-mono-data text-sm"
              style={{ color: 'var(--ink-400, #64748b)' }}
            >
              No companies in the system
            </p>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3 stagger-children">
            {companies.map((company: any) => (
              <CompanyCard
                key={company.id}
                company={company}
                togglingId={togglingId}
                onToggle={toggleWatch}
              />
            ))}
          </div>
        )}
      </div>
    </div>
  )
}

function CompanyCard({
  company,
  togglingId,
  onToggle,
}: {
  company: any
  togglingId: any
  onToggle: any
}) {
  const isToggling = togglingId === company.id

  return (
    <div
      className="card p-4 flex items-center justify-between transition-all"
      style={{
        backgroundColor: company.is_watched
          ? 'var(--ink-700, #1e293b)'
          : 'var(--ink-800, #0f172a)',
      }}
    >
      <div className="min-w-0">
        <div className="flex items-center gap-2">
          <span
            className="font-medium text-sm"
            style={{ color: 'var(--ink-100, #f1f5f9)' }}
          >
            {company.name}
          </span>
          <span
            className="font-mono-data text-xs px-1.5 py-0.5 rounded"
            style={{
              color: 'var(--ink-300, #94a3b8)',
              backgroundColor: 'var(--ink-600, #334155)',
            }}
          >
            {company.ticker}
          </span>
        </div>
        <div className="flex items-center gap-2 mt-1">
          {company.sector && (
            <span className="font-mono-data text-xs" style={{ color: 'var(--ink-400, #64748b)' }}>
              {company.sector}
            </span>
          )}
          {company.sector && company.exchange && (
            <span style={{ color: 'var(--ink-600, #334155)' }}>&middot;</span>
          )}
          {company.exchange && (
            <span className="font-mono-data text-xs" style={{ color: 'var(--ink-400, #64748b)' }}>
              {company.exchange}
            </span>
          )}
        </div>
      </div>
      <button
        onClick={() => onToggle(company)}
        disabled={isToggling}
        className={company.is_watched ? 'btn-primary' : 'btn-ghost'}
        style={{
          display: 'inline-flex',
          alignItems: 'center',
          gap: '0.375rem',
          fontSize: '0.75rem',
          padding: '0.375rem 0.75rem',
          flexShrink: 0,
          ...(company.is_watched
            ? {}
            : {}),
        }}
      >
        {isToggling ? (
          <Loader2 size={12} className="animate-spin" />
        ) : company.is_watched ? (
          <Eye size={12} />
        ) : (
          <EyeOff size={12} />
        )}
        {company.is_watched ? 'Watching' : 'Watch'}
      </button>
    </div>
  )
}

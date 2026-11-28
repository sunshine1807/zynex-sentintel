import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { Loader2, Mail, MailOpen, Inbox } from 'lucide-react'
import { fetchAlerts, markAlertRead, markAlertUnread } from '../services/api'

const BAND_COLOR: Record<string, string> = {
  low: 'var(--band-low, #34d399)',
  medium: 'var(--band-medium, #fbbf24)',
  high: 'var(--band-high, #f87171)',
}

export default function Alerts() {
  const [alerts, setAlerts] = useState<any[]>([])
  const [loading, setLoading] = useState<boolean>(true)
  const [error, setError] = useState<any>(null)
  const [togglingId, setTogglingId] = useState<any>(null)

  useEffect(() => {
    fetchAlerts()
      .then((data: any) => {
        const sorted = [...data].sort(
          (a: any, b: any) =>
            new Date(b.created_at).getTime() - new Date(a.created_at).getTime()
        )
        setAlerts(sorted)
      })
      .catch((e: any) => setError(e.message))
      .finally(() => setLoading(false))
  }, [])

  async function toggleRead(alert: any) {
    setTogglingId(alert.id)
    try {
      if (alert.is_read) {
        await markAlertUnread(alert.id)
        setAlerts((prev: any[]) =>
          prev.map((a: any) => (a.id === alert.id ? { ...a, is_read: false } : a))
        )
      } else {
        await markAlertRead(alert.id)
        setAlerts((prev: any[]) =>
          prev.map((a: any) => (a.id === alert.id ? { ...a, is_read: true } : a))
        )
      }
    } catch (e: any) {
      setError(e.message)
    } finally {
      setTogglingId(null)
    }
  }

  const unreadCount = alerts.filter((a: any) => !a.is_read).length

  if (loading) {
    return (
      <div className="flex items-center justify-center h-full">
        <Loader2 className="animate-spin" size={32} style={{ color: 'var(--accent, #00e5c3)' }} />
      </div>
    )
  }

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div className="flex items-center gap-4">
        <h1
          className="font-headline text-3xl italic"
          style={{ color: 'var(--ink-100, #f1f5f9)' }}
        >
          Signal Alerts
        </h1>
        {unreadCount > 0 && (
          <span
            className="inline-flex items-center justify-center min-w-[1.75rem] h-7 px-2 rounded-full text-sm font-bold font-mono-data"
            style={{
              color: '#fff',
              backgroundColor: 'var(--negative, #f87171)',
            }}
          >
            {unreadCount}
          </span>
        )}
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

      {/* Alert list or empty state */}
      {alerts.length === 0 ? (
        <div className="card p-16 text-center">
          <Inbox
            size={56}
            className="mx-auto mb-4"
            style={{ color: 'var(--ink-400, #64748b)' }}
          />
          <h2
            className="font-headline text-xl italic mb-2"
            style={{ color: 'var(--ink-300, #94a3b8)' }}
          >
            No signals detected
          </h2>
          <p
            className="font-mono-data text-sm"
            style={{ color: 'var(--ink-400, #64748b)' }}
          >
            Alerts appear when watched companies are mentioned with high attention scores.
          </p>
        </div>
      ) : (
        <div className="space-y-3 stagger-children">
          {alerts.map((alert: any) => {
            const bandColor = BAND_COLOR[alert.attention_band] || BAND_COLOR.medium
            const isToggling = togglingId === alert.id
            const isUnread = !alert.is_read

            return (
              <div
                key={alert.id}
                className="card p-4 transition-all"
                style={{
                  borderLeftWidth: '3px',
                  borderLeftColor: isUnread
                    ? 'var(--accent, #00e5c3)'
                    : 'var(--ink-600, #334155)',
                  backgroundColor: isUnread
                    ? 'var(--ink-700, #1e293b)'
                    : 'var(--ink-800, #0f172a)',
                }}
              >
                <div className="flex items-start justify-between gap-4">
                  <div className="min-w-0 flex-1">
                    {/* Company + ticker + score */}
                    <div className="flex items-center gap-2 mb-1.5 flex-wrap">
                      <span
                        className="font-medium"
                        style={{ color: 'var(--ink-100, #f1f5f9)' }}
                      >
                        {alert.company_name}
                      </span>
                      <span
                        className="font-mono-data text-xs px-1.5 py-0.5 rounded"
                        style={{
                          color: 'var(--ink-300, #94a3b8)',
                          backgroundColor: 'var(--ink-600, #334155)',
                        }}
                      >
                        {alert.ticker}
                      </span>
                      {alert.attention_score != null && (
                        <span className="inline-flex items-center gap-1.5">
                          <span
                            className="w-2 h-2 rounded-full"
                            style={{ backgroundColor: bandColor }}
                          />
                          <span
                            className="font-mono-data text-xs font-semibold"
                            style={{ color: bandColor }}
                          >
                            {alert.attention_score?.toFixed(1)}
                          </span>
                        </span>
                      )}
                    </div>

                    {/* Article title link */}
                    <Link
                      to={`/article/${alert.article_id}`}
                      className="text-sm font-medium block mb-1 transition-colors"
                      style={{ color: 'var(--ink-200, #cbd5e1)' }}
                      onMouseEnter={(e: any) => {
                        e.currentTarget.style.color = 'var(--accent, #00e5c3)'
                      }}
                      onMouseLeave={(e: any) => {
                        e.currentTarget.style.color = 'var(--ink-200, #cbd5e1)'
                      }}
                    >
                      {alert.article_title}
                    </Link>

                    {/* Message */}
                    <p
                      className="text-sm mb-2"
                      style={{ color: 'var(--ink-300, #94a3b8)' }}
                    >
                      {alert.message}
                    </p>

                    {/* Timestamp */}
                    <span
                      className="font-mono-data text-xs"
                      style={{ color: 'var(--ink-500, #475569)' }}
                    >
                      {new Date(alert.created_at).toLocaleString()}
                    </span>
                  </div>

                  {/* Read/Unread toggle */}
                  <button
                    onClick={() => toggleRead(alert)}
                    disabled={isToggling}
                    className="btn-ghost inline-flex items-center gap-1.5 shrink-0"
                    style={{ fontSize: '0.75rem', padding: '0.375rem 0.75rem' }}
                    title={alert.is_read ? 'Mark as unread' : 'Mark as read'}
                  >
                    {isToggling ? (
                      <Loader2 size={12} className="animate-spin" />
                    ) : alert.is_read ? (
                      <Mail size={12} />
                    ) : (
                      <MailOpen size={12} />
                    )}
                    {alert.is_read ? 'Unread' : 'Read'}
                  </button>
                </div>
              </div>
            )
          })}
        </div>
      )}
    </div>
  )
}

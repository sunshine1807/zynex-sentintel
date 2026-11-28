import { useState, useEffect } from 'react'
import { useParams, Link } from 'react-router-dom'
import { ArrowLeft, ExternalLink, Activity, Cpu, FlaskConical } from 'lucide-react'
import { fetchArticle } from '../services/api'

/* ── colour maps ────────────────────────────────────────────── */

const SENTIMENT_STYLE: Record<string, { bg: string; border: string; color: string; shadow: string }> = {
  positive: {
    bg: 'rgba(52,211,153,.12)',
    border: 'var(--positive)',
    color: 'var(--positive)',
    shadow: '0 0 12px rgba(52,211,153,.25)',
  },
  neutral: {
    bg: 'rgba(148,163,184,.12)',
    border: 'var(--neutral)',
    color: 'var(--neutral)',
    shadow: 'none',
  },
  negative: {
    bg: 'rgba(248,113,113,.12)',
    border: 'var(--negative)',
    color: 'var(--negative)',
    shadow: '0 0 16px rgba(248,113,113,.35)',
  },
}

const BAR_COLOR: Record<string, string> = {
  positive: 'var(--positive)',
  neutral:  'var(--neutral)',
  negative: 'var(--negative)',
}

const BAND_COLOR: Record<string, string> = {
  low:    'var(--band-low)',
  medium: 'var(--band-medium)',
  high:   'var(--band-high)',
}

const MATCH_BORDER: Record<string, string> = {
  name:    'var(--accent)',
  alias:   '#38bdf8',
  ticker:  '#a78bfa',
}

/* ── small components ───────────────────────────────────────── */

function ProbBar({ label, value, colorKey }: { label: string; value: number; colorKey: string }) {
  const pct = ((value || 0) * 100).toFixed(1)
  const fill = BAR_COLOR[colorKey] || BAR_COLOR.neutral
  return (
    <div className="flex items-center gap-3">
      <span className="font-mono-data text-xs w-16 text-right capitalize" style={{ color: 'var(--ink-400, #64748b)' }}>
        {label}
      </span>
      <div className="prob-track flex-1">
        <div
          className="prob-fill"
          style={{ width: `${pct}%`, background: fill }}
        />
      </div>
      <span className="font-mono-data text-xs w-14 font-medium" style={{ color: 'var(--ink-200, #cbd5e1)' }}>
        {pct}%
      </span>
    </div>
  )
}

/* ── page ───────────────────────────────────────────────────── */

export default function ArticleDetail() {
  const { id } = useParams()
  const [article, setArticle] = useState<any>(null)
  const [loading, setLoading] = useState<boolean>(true)
  const [error, setError]     = useState<any>(null)

  useEffect(() => {
    fetchArticle(id!)
      .then(setArticle)
      .catch((e: any) => setError(e.response?.data?.detail || e.message))
      .finally(() => setLoading(false))
  }, [id])

  /* ── loading ───────────────────────────────────── */
  if (loading) {
    return (
      <div className="flex items-center justify-center h-full" style={{ background: 'var(--ink-900)' }}>
        <Activity className="animate-pulse" size={36} style={{ color: 'var(--accent)' }} />
      </div>
    )
  }

  /* ── error ─────────────────────────────────────── */
  if (error) {
    return (
      <div className="p-6 md:p-8" style={{ background: 'var(--ink-900)', minHeight: '100vh' }}>
        <Link
          to="/"
          className="inline-flex items-center gap-1.5 text-sm mb-4"
          style={{ color: 'var(--accent)' }}
        >
          <ArrowLeft size={16} /> Back to Dashboard
        </Link>
        <div
          className="rounded-lg p-4 text-sm"
          style={{ background: 'rgba(248,113,113,.08)', border: '1px solid var(--negative)', color: 'var(--negative)' }}
        >
          {error}
        </div>
      </div>
    )
  }

  if (!article) return null

  const sentStyle = SENTIMENT_STYLE[article.sentiment] || SENTIMENT_STYLE.neutral

  /* ── render ─────────────────────────────────────── */
  return (
    <div
      className="p-6 md:p-8 max-w-4xl mx-auto space-y-6 animate-reveal"
      style={{ background: 'var(--ink-900)', color: 'var(--ink-100)', minHeight: '100vh' }}
    >

      {/* ── back link ───────────────────────────────── */}
      <Link
        to="/"
        className="inline-flex items-center gap-1.5 text-sm hover:underline"
        style={{ color: 'var(--accent)' }}
      >
        <ArrowLeft size={16} /> Back to Dashboard
      </Link>

      {/* ── article header card ─────────────────────── */}
      <div className="card p-6">
        <div className="flex items-start gap-3 mb-3">
          <h1 className="font-headline text-2xl flex-1" style={{ color: 'var(--ink-100)' }}>
            {article.title}
          </h1>
          {article.is_demo && (
            <span
              className="font-mono-data px-2 py-0.5 rounded text-xs font-medium shrink-0"
              style={{ background: 'rgba(0,229,195,.12)', color: 'var(--accent)', border: '1px solid var(--accent)' }}
            >
              DEMO
            </span>
          )}
        </div>
        <div className="flex flex-wrap items-center gap-3 font-mono-data text-xs" style={{ color: 'var(--ink-400, #64748b)' }}>
          <span>{article.source_name || 'Unknown source'}</span>
          {article.source_url && (
            <a
              href={article.source_url}
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center gap-1 hover:underline"
              style={{ color: 'var(--accent)' }}
            >
              Visit source <ExternalLink size={12} />
            </a>
          )}
          <span>
            {new Date(article.published_at || article.created_at).toLocaleDateString('en-US', {
              year: 'numeric', month: 'long', day: 'numeric',
            })}
          </span>
        </div>
      </div>

      {/* ── content ─────────────────────────────────── */}
      <div
        className="card p-6 whitespace-pre-wrap text-sm"
        style={{ lineHeight: 1.8, color: 'var(--ink-200, #cbd5e1)' }}
      >
        {article.content}
      </div>

      {/* ── sentiment analysis ──────────────────────── */}
      <div className="card p-6">
        <h2 className="text-sm font-semibold mb-5 flex items-center gap-2" style={{ color: 'var(--ink-200, #cbd5e1)' }}>
          <FlaskConical size={16} style={{ color: 'var(--accent)' }} />
          Sentiment Analysis
        </h2>

        {/* large sentiment label */}
        <div className="mb-5">
          <span
            className="inline-block px-4 py-1.5 rounded-full text-sm font-semibold capitalize"
            style={{
              background: sentStyle.bg,
              color: sentStyle.color,
              border: `1px solid ${sentStyle.border}`,
              boxShadow: sentStyle.shadow,
            }}
          >
            {article.sentiment || 'Unknown'}
          </span>
        </div>

        {/* probability bars */}
        <div className="space-y-3 max-w-lg">
          <ProbBar label="Positive" value={article.positive_prob} colorKey="positive" />
          <ProbBar label="Neutral"  value={article.neutral_prob}  colorKey="neutral" />
          <ProbBar label="Negative" value={article.negative_prob} colorKey="negative" />
        </div>

        {/* model footer */}
        {article.model_name && (
          <div className="flex items-center gap-1.5 mt-5 font-mono-data text-xs" style={{ color: 'var(--ink-500, #475569)' }}>
            <Cpu size={12} /> Model: {article.model_name}
          </div>
        )}
      </div>

      {/* ── company matches ─────────────────────────── */}
      <div>
        <h2 className="text-sm font-semibold mb-4" style={{ color: 'var(--ink-200, #cbd5e1)' }}>
          Company Matches
        </h2>

        {(!article.matches || article.matches.length === 0) ? (
          <p className="text-sm text-center py-8" style={{ color: 'var(--ink-500, #475569)' }}>
            No company matches found
          </p>
        ) : (
          <div className="space-y-4">
            {article.matches.map((match: any) => {
              const leftBorder = MATCH_BORDER[match.match_type] || MATCH_BORDER.name
              const bandColor  = BAND_COLOR[match.attention_band] || BAND_COLOR.medium

              return (
                <div
                  key={match.id}
                  className="card p-4"
                  style={{ borderLeft: `3px solid ${leftBorder}` }}
                >
                  {/* top row */}
                  <div className="flex items-center justify-between mb-3">
                    <div className="flex items-center gap-2">
                      <span className="font-medium" style={{ color: 'var(--ink-100)' }}>{match.company_name}</span>
                      <span
                        className="font-mono-data text-xs px-1.5 py-0.5 rounded"
                        style={{ background: 'var(--ink-700, #334155)', color: 'var(--accent)' }}
                      >
                        {match.ticker}
                      </span>
                    </div>

                    {/* attention score */}
                    <span
                      className="font-mono-data text-lg font-bold"
                      style={{ color: bandColor }}
                    >
                      {match.attention_score?.toFixed(1)}
                      <span className="text-xs font-normal ml-1" style={{ color: 'var(--ink-400, #64748b)' }}>
                        ({match.attention_band})
                      </span>
                    </span>
                  </div>

                  {/* matched text */}
                  <p className="text-sm italic mb-3" style={{ color: 'var(--ink-300, #94a3b8)' }}>
                    &ldquo;{match.matched_text}&rdquo;
                  </p>

                  {/* meta row */}
                  <div className="flex flex-wrap gap-4 font-mono-data text-xs mb-3" style={{ color: 'var(--ink-400, #64748b)' }}>
                    <span>
                      TYPE{' '}
                      <span className="capitalize" style={{ color: 'var(--ink-200, #cbd5e1)' }}>
                        {match.match_type}
                      </span>
                    </span>
                    <span>
                      CONF{' '}
                      <span style={{ color: 'var(--ink-200, #cbd5e1)' }}>
                        {((match.match_confidence || 0) * 100).toFixed(0)}%
                      </span>
                    </span>
                  </div>

                  {/* explanation */}
                  {match.explanation && (
                    <div
                      className="rounded-lg p-3 text-sm"
                      style={{ background: 'var(--ink-800, #1e293b)', color: 'var(--ink-300, #94a3b8)' }}
                    >
                      {match.explanation}
                    </div>
                  )}
                </div>
              )
            })}
          </div>
        )}
      </div>
    </div>
  )
}

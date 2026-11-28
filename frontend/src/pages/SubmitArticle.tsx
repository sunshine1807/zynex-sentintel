import { useState } from 'react'
import { Link } from 'react-router-dom'
import { Send, Loader2, CheckCircle2, AlertCircle, ArrowRight } from 'lucide-react'
import { submitArticle } from '../services/api'

const SENTIMENT_COLOR: Record<string, string> = {
  positive: 'var(--positive, #34d399)',
  neutral: 'var(--neutral, #94a3b8)',
  negative: 'var(--negative, #f87171)',
}

const BAND_COLOR: Record<string, string> = {
  low: 'var(--band-low, #34d399)',
  medium: 'var(--band-medium, #fbbf24)',
  high: 'var(--band-high, #f87171)',
}

export default function SubmitArticle() {
  const [title, setTitle] = useState<string>('')
  const [content, setContent] = useState<string>('')
  const [sourceName, setSourceName] = useState<string>('')
  const [sourceUrl, setSourceUrl] = useState<string>('')
  const [publishedAt, setPublishedAt] = useState<string>('')
  const [submitting, setSubmitting] = useState<boolean>(false)
  const [result, setResult] = useState<any>(null)
  const [error, setError] = useState<any>(null)
  const [validationErrors, setValidationErrors] = useState<any>({})

  function validate() {
    const errs: any = {}
    if (!title.trim()) errs.title = 'Title is required'
    if (!content.trim()) errs.content = 'Article content is required'
    setValidationErrors(errs)
    return Object.keys(errs).length === 0
  }

  async function handleSubmit(e: any) {
    e.preventDefault()
    if (!validate()) return

    setSubmitting(true)
    setError(null)
    setResult(null)

    const payload: any = { title: title.trim(), content: content.trim() }
    if (sourceName.trim()) payload.source_name = sourceName.trim()
    if (sourceUrl.trim()) payload.source_url = sourceUrl.trim()
    if (publishedAt) payload.published_at = publishedAt

    try {
      const data = await submitArticle(payload)
      setResult(data)
    } catch (err: any) {
      if (err.response?.status === 409) {
        setError('Duplicate signal detected — this article has already been submitted.')
      } else {
        setError(err.response?.data?.detail || err.message)
      }
    } finally {
      setSubmitting(false)
    }
  }

  function resetForm() {
    setTitle('')
    setContent('')
    setSourceName('')
    setSourceUrl('')
    setPublishedAt('')
    setResult(null)
    setError(null)
    setValidationErrors({})
  }

  const sentimentLabel: string = result?.sentiment?.label || result?.sentiment || ''
  const sentimentColor = SENTIMENT_COLOR[sentimentLabel] || SENTIMENT_COLOR.neutral

  return (
    <div className="p-6 max-w-3xl mx-auto space-y-6">
      {/* Header */}
      <div>
        <h1
          className="font-headline text-3xl italic"
          style={{ color: 'var(--ink-100, #f1f5f9)' }}
        >
          Signal Analysis
        </h1>
        <p
          className="font-mono-data text-sm mt-1"
          style={{ color: 'var(--ink-300, #94a3b8)' }}
        >
          Submit financial news for AI-powered sentiment analysis
        </p>
      </div>

      {/* Form */}
      <form onSubmit={handleSubmit} className="card p-6 space-y-5">
        <div>
          <label
            className="block text-sm font-medium mb-1"
            style={{ color: 'var(--ink-200, #cbd5e1)' }}
          >
            Title <span style={{ color: 'var(--negative, #f87171)' }}>*</span>
          </label>
          <input
            type="text"
            value={title}
            onChange={(e: any) => setTitle(e.target.value)}
            className={`input-dark w-full ${validationErrors.title ? 'ring-1' : ''}`}
            style={validationErrors.title ? { ringColor: 'var(--negative, #f87171)', borderColor: 'var(--negative, #f87171)' } as any : undefined}
            placeholder="Article title"
          />
          {validationErrors.title && (
            <p className="text-xs mt-1" style={{ color: 'var(--negative, #f87171)' }}>
              {validationErrors.title}
            </p>
          )}
        </div>

        <div>
          <label
            className="block text-sm font-medium mb-1"
            style={{ color: 'var(--ink-200, #cbd5e1)' }}
          >
            Content <span style={{ color: 'var(--negative, #f87171)' }}>*</span>
          </label>
          <textarea
            value={content}
            onChange={(e: any) => setContent(e.target.value)}
            rows={8}
            className={`input-dark w-full resize-y ${validationErrors.content ? 'ring-1' : ''}`}
            style={validationErrors.content ? { ringColor: 'var(--negative, #f87171)', borderColor: 'var(--negative, #f87171)' } as any : undefined}
            placeholder="Paste the article text here..."
          />
          {validationErrors.content && (
            <p className="text-xs mt-1" style={{ color: 'var(--negative, #f87171)' }}>
              {validationErrors.content}
            </p>
          )}
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label
              className="block text-sm font-medium mb-1"
              style={{ color: 'var(--ink-200, #cbd5e1)' }}
            >
              Source Name
            </label>
            <input
              type="text"
              value={sourceName}
              onChange={(e: any) => setSourceName(e.target.value)}
              className="input-dark w-full"
              placeholder="e.g. Reuters"
            />
          </div>
          <div>
            <label
              className="block text-sm font-medium mb-1"
              style={{ color: 'var(--ink-200, #cbd5e1)' }}
            >
              Source URL
            </label>
            <input
              type="url"
              value={sourceUrl}
              onChange={(e: any) => setSourceUrl(e.target.value)}
              className="input-dark w-full"
              placeholder="https://..."
            />
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label
              className="block text-sm font-medium mb-1"
              style={{ color: 'var(--ink-200, #cbd5e1)' }}
            >
              Published Date
            </label>
            <input
              type="date"
              value={publishedAt}
              onChange={(e: any) => setPublishedAt(e.target.value)}
              className="input-dark w-full"
            />
          </div>
        </div>

        {/* Error display */}
        {error && (
          <div
            className="flex items-start gap-3 rounded-lg p-4"
            style={{
              backgroundColor: 'rgba(248, 113, 113, 0.08)',
              border: '1px solid rgba(248, 113, 113, 0.25)',
            }}
          >
            <AlertCircle size={16} style={{ color: 'var(--negative, #f87171)', marginTop: 2, flexShrink: 0 }} />
            <p className="text-sm" style={{ color: 'var(--negative, #f87171)' }}>{error}</p>
          </div>
        )}

        {/* Actions */}
        <div className="flex items-center gap-3 pt-2">
          <button
            type="submit"
            disabled={submitting}
            className="btn-primary inline-flex items-center gap-2"
          >
            {submitting ? <Loader2 size={16} className="animate-spin" /> : <Send size={16} />}
            {submitting ? 'Processing Signal...' : 'Submit & Analyze'}
          </button>
          {result && (
            <button
              type="button"
              onClick={resetForm}
              className="btn-ghost inline-flex items-center gap-2"
            >
              Submit Another
            </button>
          )}
        </div>
      </form>

      {/* Results */}
      {result && (
        <div className="space-y-4 animate-reveal">
          {/* Success header */}
          <div className="flex items-center gap-2">
            <CheckCircle2 size={20} style={{ color: 'var(--accent, #00e5c3)' }} />
            <h2
              className="text-lg font-semibold"
              style={{ color: 'var(--accent, #00e5c3)' }}
            >
              Analysis Complete
            </h2>
          </div>

          {/* Sentiment pill */}
          {sentimentLabel && (
            <div className="card p-5">
              <h3
                className="font-mono-data text-xs uppercase tracking-wider mb-3"
                style={{ color: 'var(--ink-300, #94a3b8)' }}
              >
                Sentiment
              </h3>
              <span
                className="inline-flex items-center gap-2 px-4 py-2 rounded-full text-sm font-semibold capitalize"
                style={{
                  color: sentimentColor,
                  backgroundColor: `color-mix(in srgb, ${sentimentColor} 12%, transparent)`,
                  boxShadow: `0 0 20px color-mix(in srgb, ${sentimentColor} 15%, transparent)`,
                }}
              >
                <span
                  className="w-2 h-2 rounded-full"
                  style={{ backgroundColor: sentimentColor }}
                />
                {sentimentLabel}
              </span>
            </div>
          )}

          {/* Company matches */}
          <div className="card p-5">
            <h3
              className="font-mono-data text-xs uppercase tracking-wider mb-3"
              style={{ color: 'var(--ink-300, #94a3b8)' }}
            >
              Company Matches
            </h3>
            {(!result.matches || result.matches.length === 0) ? (
              <p className="font-mono-data text-sm" style={{ color: 'var(--ink-400, #64748b)' }}>
                No companies matched
              </p>
            ) : (
              <div className="space-y-2">
                {result.matches.map((m: any, i: number) => {
                  const bandColor = BAND_COLOR[m.attention_band] || BAND_COLOR.medium
                  return (
                    <div
                      key={i}
                      className="card flex items-center justify-between p-3"
                      style={{ backgroundColor: 'var(--ink-700, #1e293b)' }}
                    >
                      <div className="flex items-center gap-2">
                        <span className="font-medium" style={{ color: 'var(--ink-100, #f1f5f9)' }}>
                          {m.company_name}
                        </span>
                        <span
                          className="font-mono-data text-xs px-1.5 py-0.5 rounded"
                          style={{
                            color: 'var(--ink-300, #94a3b8)',
                            backgroundColor: 'var(--ink-600, #334155)',
                          }}
                        >
                          {m.ticker}
                        </span>
                      </div>
                      <div className="flex items-center gap-2">
                        <span
                          className="w-2 h-2 rounded-full"
                          style={{ backgroundColor: bandColor }}
                        />
                        <span
                          className="font-mono-data text-sm font-semibold"
                          style={{ color: bandColor }}
                        >
                          {m.attention_score?.toFixed(1)}
                        </span>
                        <span
                          className="font-mono-data text-xs"
                          style={{ color: 'var(--ink-400, #64748b)' }}
                        >
                          {m.attention_band}
                        </span>
                      </div>
                    </div>
                  )
                })}
              </div>
            )}
          </div>

          {/* Alerts generated */}
          {result.alerts && result.alerts.length > 0 && (
            <div className="card p-5">
              <h3
                className="font-mono-data text-xs uppercase tracking-wider mb-3"
                style={{ color: 'var(--ink-300, #94a3b8)' }}
              >
                Alerts Generated
              </h3>
              <div className="space-y-2">
                {result.alerts.map((a: any, i: number) => (
                  <div
                    key={i}
                    className="rounded-lg p-3 text-sm"
                    style={{
                      backgroundColor: 'rgba(251, 191, 36, 0.08)',
                      border: '1px solid rgba(251, 191, 36, 0.25)',
                      color: 'var(--band-medium, #fbbf24)',
                    }}
                  >
                    {a.message}
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Link to full article */}
          {result.article && (
            <Link
              to={`/article/${result.article.id}`}
              className="inline-flex items-center gap-2 text-sm font-medium transition-colors"
              style={{ color: 'var(--accent, #00e5c3)' }}
            >
              View full article detail <ArrowRight size={14} />
            </Link>
          )}
        </div>
      )}
    </div>
  )
}

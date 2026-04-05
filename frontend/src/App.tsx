import { useState } from 'react'
import { Icon } from '@iconify/react'

import { triageComplaint } from './api'
import type { Category, TriageResponse, Urgency } from './types'

const urgencyStyles: Record<Urgency, string> = {
  low: 'bg-emerald-100 text-emerald-800 ring-emerald-200',
  medium: 'bg-amber-100 text-amber-900 ring-amber-200',
  high: 'bg-orange-100 text-orange-900 ring-orange-200',
  critical: 'bg-red-100 text-red-800 ring-red-200',
}

const categoryStyles: Record<Category, string> = {
  support: 'bg-cyan-100 text-cyan-900 ring-cyan-200',
  sales: 'bg-blue-100 text-blue-900 ring-blue-200',
  finance: 'bg-violet-100 text-violet-900 ring-violet-200',
  unknown: 'bg-slate-100 text-slate-800 ring-slate-200',
}

function sentenceCase(value: string): string {
  return value.charAt(0).toUpperCase() + value.slice(1)
}

function currencyUsd(amount: number): string {
  return `$${amount.toFixed(6)}`
}

function App() {
  const [message, setMessage] = useState(
    'Item CHRG_9999 deducted my money but I did not receive the item. Please help now.'
  )
  const [result, setResult] = useState<TriageResponse | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault()

    if (!message.trim()) {
      setError('Please enter a customer message before submitting.')
      return
    }

    setError(null)
    setLoading(true)

    try {
      const data = await triageComplaint(message.trim())
      setResult(data)
    } catch (submitError) {
      const nextError = submitError instanceof Error ? submitError.message : 'Unknown request failure'
      setError(nextError)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="relative min-h-screen overflow-hidden px-4 py-6 sm:px-6 lg:px-10 lg:py-10">
      <div className="pointer-events-none absolute -top-24 left-8 h-52 w-52 rounded-full bg-cyan-200/40 blur-3xl" />
      <div className="pointer-events-none absolute -right-18 top-20 h-64 w-64 rounded-full bg-orange-200/45 blur-3xl" />

      <div className="mx-auto grid w-full max-w-6xl gap-6 lg:grid-cols-[1.2fr_0.8fr]">
        <section className="glass-card animate-rise p-5 sm:p-7">
          <div className="mb-5 flex items-center gap-3">
            <div className="grid h-12 w-12 place-items-center rounded-2xl bg-cyan-600 text-white shadow-lg shadow-cyan-700/30">
              <Icon icon="mdi:robot-outline" width="24" />
            </div>
            <div>
              <h1 className="text-2xl font-bold tracking-tight text-slate-900 sm:text-3xl">
                CX Triage Agent
              </h1>
              <p className="text-sm text-slate-600">
                Front-desk AI for sentiment, urgency, and routing in milliseconds.
              </p>
            </div>
          </div>

          <form className="space-y-4" onSubmit={handleSubmit}>
            <label className="block text-sm font-semibold text-slate-700" htmlFor="customer-message">
              Customer complaint
            </label>
            <textarea
              id="customer-message"
              className="h-52 w-full rounded-2xl border border-slate-200 bg-white/85 px-4 py-3 font-mono text-sm text-slate-900 outline-none ring-0 transition placeholder:text-slate-400 focus:border-cyan-500"
              value={message}
              onChange={(event) => setMessage(event.target.value)}
              placeholder="Paste a customer message or ticket thread here"
            />

            <div className="flex flex-wrap items-center gap-3">
              <button
                type="submit"
                disabled={loading}
                className="inline-flex items-center gap-2 rounded-xl bg-slate-900 px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-slate-700 disabled:cursor-not-allowed disabled:opacity-60"
              >
                <Icon icon={loading ? 'line-md:loading-twotone-loop' : 'lucide:send'} width="16" />
                {loading ? 'Triaging...' : 'Run triage'}
              </button>
              <p className="text-xs text-slate-500">
                Routes to Zendesk, Salesforce, or Omise based on LangGraph conditions.
              </p>
            </div>
          </form>

          {error ? (
            <div className="mt-4 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
              {error}
            </div>
          ) : null}

          {result ? (
            <article className="mt-6 rounded-2xl border border-slate-200 bg-white/90 p-5 animate-rise-delayed">
              <div className="flex flex-wrap items-center gap-2">
                <span
                  className={`rounded-full px-3 py-1 text-xs font-semibold ring-1 ${categoryStyles[result.category]}`}
                >
                  {sentenceCase(result.category)}
                </span>
                <span
                  className={`rounded-full px-3 py-1 text-xs font-semibold ring-1 ${urgencyStyles[result.urgency]}`}
                >
                  {sentenceCase(result.urgency)} urgency
                </span>
                <span className="rounded-full bg-slate-100 px-3 py-1 text-xs font-semibold text-slate-700 ring-1 ring-slate-200">
                  {sentenceCase(result.sentiment)}
                </span>
              </div>

              <p className="mt-4 text-sm leading-relaxed text-slate-700">{result.summary}</p>

              <div className="mt-5 grid gap-3 rounded-xl bg-slate-50 p-4 text-sm text-slate-700">
                <div className="flex items-center justify-between gap-3">
                  <span className="font-semibold text-slate-900">External system</span>
                  <span className="uppercase tracking-wide text-slate-600">{result.integration.system}</span>
                </div>

                <div className="flex items-center justify-between gap-3">
                  <span className="font-semibold text-slate-900">Reference ID</span>
                  {result.integration.url ? (
                    <a
                      className="text-cyan-700 underline decoration-cyan-400 underline-offset-4 hover:text-cyan-900"
                      href={result.integration.url}
                      target="_blank"
                      rel="noreferrer"
                    >
                      {result.integration.reference_id}
                    </a>
                  ) : (
                    <span>{result.integration.reference_id}</span>
                  )}
                </div>

                <div className="rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm text-slate-600">
                  {result.integration.note}
                </div>
              </div>

              <div className="mt-4 flex flex-wrap gap-2">
                {result.route.map((step) => (
                  <span key={step} className="route-chip">
                    {step}
                  </span>
                ))}
              </div>
            </article>
          ) : null}
        </section>

        <aside className="glass-card animate-rise-delayed p-5 sm:p-7">
          <h2 className="text-lg font-bold text-slate-900">Live telemetry</h2>
          <p className="mt-1 text-sm text-slate-600">
            Structured output is enforced server-side with LangChain + Groq + Pydantic.
          </p>

          <div className="mt-5 space-y-3">
            <div className="metric-card">
              <span>Trace ID</span>
              <strong>{result?.trace_id ?? '-'}</strong>
            </div>
            <div className="metric-card">
              <span>Model</span>
              <strong>{result?.model_name ?? 'Awaiting request'}</strong>
            </div>
            <div className="metric-card">
              <span>Input tokens (est.)</span>
              <strong>{result?.estimated_input_tokens ?? 0}</strong>
            </div>
            <div className="metric-card">
              <span>Output tokens (est.)</span>
              <strong>{result?.estimated_output_tokens ?? 0}</strong>
            </div>
            <div className="metric-card">
              <span>Estimated cost (USD)</span>
              <strong>{result ? currencyUsd(result.estimated_cost_usd) : '$0.000000'}</strong>
            </div>
          </div>

          <div className="mt-6 rounded-2xl border border-cyan-200 bg-cyan-50/70 p-4 text-sm text-cyan-900">
            <div className="mb-2 flex items-center gap-2 font-semibold">
              <Icon icon="lucide:route" width="16" />
              Routing policy
            </div>
            <ul className="space-y-1.5 text-cyan-900/90">
              <li>Support -&gt; Zendesk ticket creation</li>
              <li>Sales -&gt; Salesforce lead creation</li>
              <li>Finance -&gt; Omise charge enrichment</li>
            </ul>
          </div>
        </aside>
      </div>
    </div>
  )
}

export default App

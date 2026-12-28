import { useEffect, useState } from 'react'
import { api } from './api'
import { ApprovalPanel } from './components/ApprovalPanel'
import { BreakList } from './components/BreakList'
import type { Decision, Run, TradeBreak } from './types'

export default function App() {
  const [breaks, setBreaks] = useState<TradeBreak[]>([])
  const [selected, setSelected] = useState<TradeBreak>()
  const [run, setRun] = useState<Run>()
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<string>()

  useEffect(() => {
    api.listBreaks().then(setBreaks).catch((e: Error) => setError(e.message))
  }, [])

  async function guarded(fn: () => Promise<Run>) {
    setBusy(true)
    setError(undefined)
    try {
      setRun(await fn())
    } catch (e) {
      setError((e as Error).message)
    } finally {
      setBusy(false)
    }
  }

  const select = (b: TradeBreak) => {
    setSelected(b)
    setRun(undefined)
  }

  return (
    <main>
      <header>
        <h1>Settlement Desk Copilot</h1>
        <p className="muted">Northbridge Securities · Ops console</p>
      </header>
      {error && <p role="alert">{error}</p>}
      <div className="layout">
        <BreakList breaks={breaks} selectedId={selected?.break_id} onSelect={select} />
        <section aria-label="Break detail">
          {!selected && <p>Select a break to triage.</p>}
          {selected && (
            <>
              <h2>{selected.break_id}</h2>
              <p>{selected.description}</p>
              {!run && (
                <button type="button" disabled={busy} onClick={() => guarded(() => api.startRun(selected.break_id))}>
                  Run copilot
                </button>
              )}
              {run && (
                <>
                  <p>
                    Status: <strong data-testid="run-status">{run.status}</strong>
                    {run.triage && ` · ${run.triage.break_type} (confidence ${run.triage.confidence})`}
                  </p>
                  {run.status === 'awaiting_approval' && (
                    <ApprovalPanel
                      key={run.thread_id}
                      run={run}
                      busy={busy}
                      onDecide={(d: Decision) => guarded(() => api.decide(run.thread_id, d))}
                    />
                  )}
                </>
              )}
            </>
          )}
        </section>
      </div>
    </main>
  )
}

import { useState } from 'react'
import type { Decision, Run } from '../types'

interface Props {
  run: Run
  onDecide: (d: Decision) => void
  busy?: boolean
}

/** Four-eyes control: nothing goes to a counterparty until an analyst approves it. */
export function ApprovalPanel({ run, onDecide, busy }: Props) {
  const [draft, setDraft] = useState(run.draft_message ?? '')
  const [reviewer, setReviewer] = useState('')
  const edited = draft !== (run.draft_message ?? '')
  const canDecide = reviewer.trim().length > 0 && !busy

  return (
    <section aria-label="Approval">
      <h3>Proposal</h3>
      <p>{run.proposal}</p>
      {run.citations.length > 0 && (
        <ul aria-label="Citations">
          {run.citations.map((c) => (
            <li key={`${c.document}-${c.section}`}>
              {c.document} § {c.section}
            </li>
          ))}
        </ul>
      )}
      <label>
        Draft counterparty message
        <textarea rows={8} value={draft} onChange={(e) => setDraft(e.target.value)} />
      </label>
      <label>
        Reviewer
        <input value={reviewer} onChange={(e) => setReviewer(e.target.value)} />
      </label>
      <div className="actions">
        <button
          type="button"
          disabled={!canDecide}
          onClick={() =>
            onDecide(
              edited
                ? { decision: 'edit', reviewer, edited_message: draft }
                : { decision: 'approve', reviewer },
            )
          }
        >
          {edited ? 'Approve edited' : 'Approve'}
        </button>
        <button type="button" disabled={!canDecide} onClick={() => onDecide({ decision: 'reject', reviewer })}>
          Reject
        </button>
      </div>
    </section>
  )
}

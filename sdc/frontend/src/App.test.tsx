import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it, vi } from 'vitest'
import App from './App'
import { api } from './api'
import type { Run, TradeBreak } from './types'

const brk: TradeBreak = {
  break_id: 'BRK-0001',
  trade_id: 'T-100001',
  counterparty_id: 'CP-001',
  description: 'BIC differs',
  source: 'break_file',
  break_type_hint: 'ssi_mismatch',
}

const pending: Run = {
  thread_id: 't1',
  status: 'awaiting_approval',
  break_id: 'BRK-0001',
  triage: { break_type: 'ssi_mismatch', severity: 'medium', next_step: 'Check', confidence: 0.8 },
  proposal: 'Fix the SSI',
  draft_message: 'Dear counterparty',
  citations: [],
  audit: [],
}

describe('App', () => {
  it('runs the copilot and approves the draft', async () => {
    vi.spyOn(api, 'listBreaks').mockResolvedValue([brk])
    vi.spyOn(api, 'startRun').mockResolvedValue(pending)
    const decide = vi.spyOn(api, 'decide').mockResolvedValue({ ...pending, status: 'done' })

    render(<App />)
    await userEvent.click(await screen.findByRole('button', { name: /BRK-0001/ }))
    await userEvent.click(screen.getByRole('button', { name: 'Run copilot' }))
    expect(screen.getByTestId('run-status')).toHaveTextContent('awaiting_approval')

    await userEvent.type(screen.getByLabelText('Reviewer'), 'analyst-2')
    await userEvent.click(screen.getByRole('button', { name: 'Approve' }))
    expect(decide).toHaveBeenCalledWith('t1', { decision: 'approve', reviewer: 'analyst-2' })
    expect(screen.getByTestId('run-status')).toHaveTextContent('done')
  })

  it('shows an error when the backend is down', async () => {
    vi.spyOn(api, 'listBreaks').mockRejectedValue(new Error('Network down'))
    render(<App />)
    expect(await screen.findByRole('alert')).toHaveTextContent('Network down')
  })
})

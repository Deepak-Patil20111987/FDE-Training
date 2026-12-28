import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it, vi } from 'vitest'
import type { Run } from '../types'
import { ApprovalPanel } from './ApprovalPanel'

const run: Run = {
  thread_id: 't1',
  status: 'awaiting_approval',
  break_id: 'BRK-0001',
  triage: null,
  proposal: 'Fix the SSI',
  draft_message: 'Dear counterparty',
  citations: [{ document: 'SOP-01.md', section: 'Resolve', snippet: '' }],
  audit: [],
}

describe('ApprovalPanel', () => {
  it('requires a reviewer before deciding', () => {
    render(<ApprovalPanel run={run} onDecide={vi.fn()} />)
    expect(screen.getByRole('button', { name: 'Approve' })).toBeDisabled()
    expect(screen.getByRole('button', { name: 'Reject' })).toBeDisabled()
  })

  it('shows citations', () => {
    render(<ApprovalPanel run={run} onDecide={vi.fn()} />)
    expect(screen.getByText('SOP-01.md § Resolve')).toBeInTheDocument()
  })

  it('approves unchanged draft', async () => {
    const onDecide = vi.fn()
    render(<ApprovalPanel run={run} onDecide={onDecide} />)
    await userEvent.type(screen.getByLabelText('Reviewer'), 'analyst-2')
    await userEvent.click(screen.getByRole('button', { name: 'Approve' }))
    expect(onDecide).toHaveBeenCalledWith({ decision: 'approve', reviewer: 'analyst-2' })
  })

  it('sends an edit when the draft changed', async () => {
    const onDecide = vi.fn()
    render(<ApprovalPanel run={run} onDecide={onDecide} />)
    await userEvent.type(screen.getByLabelText('Draft counterparty message'), '!')
    await userEvent.type(screen.getByLabelText('Reviewer'), 'analyst-2')
    await userEvent.click(screen.getByRole('button', { name: 'Approve edited' }))
    expect(onDecide).toHaveBeenCalledWith({
      decision: 'edit',
      reviewer: 'analyst-2',
      edited_message: 'Dear counterparty!',
    })
  })

  it('rejects', async () => {
    const onDecide = vi.fn()
    render(<ApprovalPanel run={run} onDecide={onDecide} />)
    await userEvent.type(screen.getByLabelText('Reviewer'), 'analyst-2')
    await userEvent.click(screen.getByRole('button', { name: 'Reject' }))
    expect(onDecide).toHaveBeenCalledWith({ decision: 'reject', reviewer: 'analyst-2' })
  })
})

export type BreakType =
  | 'ssi_mismatch'
  | 'missing_or_wrong_allocation'
  | 'price_or_quantity_mismatch'
  | 'unmatched_confirmation'
  | 'corporate_action_impact'
  | 'insufficient_securities'

export interface TradeBreak {
  break_id: string
  trade_id: string
  counterparty_id: string
  description: string
  source: string
  break_type_hint: BreakType | null
}

export interface Citation {
  document: string
  section: string
  snippet: string
}

export type RunStatus =
  | 'running'
  | 'awaiting_approval'
  | 'approved'
  | 'rejected'
  | 'escalated'
  | 'budget_exceeded'
  | 'done'

export interface Run {
  thread_id: string
  status: RunStatus
  break_id: string
  triage: { break_type: BreakType; severity: string; next_step: string; confidence: number } | null
  proposal: string | null
  draft_message: string | null
  citations: Citation[]
  audit: Record<string, unknown>[]
}

export interface Decision {
  decision: 'approve' | 'edit' | 'reject'
  reviewer: string
  edited_message?: string
  comment?: string
}

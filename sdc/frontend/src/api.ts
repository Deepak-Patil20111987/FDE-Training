import type { Decision, Run, TradeBreak } from './types'

const API = `${import.meta.env.BASE_URL}api`

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...init,
  })
  if (!res.ok) throw new Error(`${res.status} ${res.statusText}: ${await res.text()}`)
  return (await res.json()) as T
}

export const api = {
  listBreaks: () => request<TradeBreak[]>('/breaks'),
  startRun: (breakId: string) => request<Run>(`/breaks/${breakId}/runs`, { method: 'POST' }),
  decide: (threadId: string, decision: Decision) =>
    request<Run>(`/runs/${threadId}/decision`, { method: 'POST', body: JSON.stringify(decision) }),
}

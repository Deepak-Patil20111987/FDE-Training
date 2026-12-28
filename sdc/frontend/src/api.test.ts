import { describe, expect, it, vi } from 'vitest'
import { api } from './api'

function mockFetch(body: unknown, ok = true) {
  return vi.spyOn(globalThis, 'fetch').mockResolvedValue({
    ok,
    status: ok ? 200 : 500,
    statusText: ok ? 'OK' : 'Server Error',
    json: async () => body,
    text: async () => JSON.stringify(body),
  } as Response)
}

describe('api', () => {
  it('lists breaks', async () => {
    const spy = mockFetch([{ break_id: 'BRK-1' }])
    await expect(api.listBreaks()).resolves.toEqual([{ break_id: 'BRK-1' }])
    expect(spy).toHaveBeenCalledWith('/api/breaks', expect.any(Object))
  })

  it('posts a decision as JSON', async () => {
    const spy = mockFetch({ status: 'done' })
    await api.decide('t1', { decision: 'approve', reviewer: 'a2' })
    const [url, init] = spy.mock.calls[0]
    expect(url).toBe('/api/runs/t1/decision')
    expect(init?.method).toBe('POST')
    expect(JSON.parse(init?.body as string)).toEqual({ decision: 'approve', reviewer: 'a2' })
  })

  it('throws on HTTP errors', async () => {
    mockFetch({ detail: 'boom' }, false)
    await expect(api.listBreaks()).rejects.toThrow('500')
  })
})

const API_BASE = '/api/v1'
const GET_TIMEOUT_MS = 5000
const POST_TIMEOUT_MS = 300000

async function request<T>(
  path: string,
  init: RequestInit,
  timeoutMs: number,
  signal?: AbortSignal,
): Promise<T> {
  const headers = new Headers(init.headers)
  headers.set('Accept', 'application/json')
  const timeout = AbortSignal.timeout(timeoutMs)
  let response: Response
  try {
    response = await fetch(`${API_BASE}${path}`, {
      ...init,
      headers,
      signal: signal ? AbortSignal.any([signal, timeout]) : timeout,
    })
  } catch (error) {
    if (timeout.aborted && !signal?.aborted) {
      throw new Error('The request timed out. Please try again.')
    }
    throw error
  }
  if (!response.ok) {
    let detail = `The API returned HTTP ${response.status}`
    try {
      const body = (await response.json()) as { detail?: unknown }
      if (typeof body.detail === 'string') detail = body.detail
    } catch {
      // Keep the status-based message when the response has no JSON body.
    }
    throw new Error(detail)
  }
  return response.json() as Promise<T>
}

export function apiGet<T>(path: string, signal?: AbortSignal): Promise<T> {
  return request<T>(path, { method: 'GET' }, GET_TIMEOUT_MS, signal)
}

export function apiPost<T>(
  path: string,
  body: unknown,
  signal?: AbortSignal,
): Promise<T> {
  return request<T>(
    path,
    {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
    },
    POST_TIMEOUT_MS,
    signal,
  )
}

export async function apiPostStream(
  path: string,
  body: unknown,
  onEvent: (event: unknown) => void,
  signal?: AbortSignal,
): Promise<void> {
  const timeout = AbortSignal.timeout(POST_TIMEOUT_MS)
  const controller = new AbortController()
  const combined = AbortSignal.any([controller.signal, timeout, ...(signal ? [signal] : [])])
  let reader: ReadableStreamDefaultReader<Uint8Array> | undefined
  try {
    const response = await fetch(`${API_BASE}${path}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Accept: 'application/x-ndjson' },
      body: JSON.stringify(body),
      signal: combined,
    })
    if (!response.ok) throw new Error(`The API returned HTTP ${response.status}`)
    if (!response.body) throw new Error('The API did not provide a response stream.')
    reader = response.body.getReader()
    const decoder = new TextDecoder()
    let buffer = ''
    while (true) {
      const { value, done } = await reader.read()
      buffer += decoder.decode(value, { stream: !done })
      const lines = buffer.split('\n')
      buffer = lines.pop() ?? ''
      for (const line of lines) {
        if (line.trim()) onEvent(JSON.parse(line))
      }
      if (done) {
        if (buffer.trim()) onEvent(JSON.parse(buffer))
        break
      }
    }
  } catch (error) {
    if (timeout.aborted && !signal?.aborted) {
      throw new Error('The request timed out. Please try again.')
    }
    throw error
  } finally {
    controller.abort()
    reader?.releaseLock()
  }
}

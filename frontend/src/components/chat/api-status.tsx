import { useEffect, useState } from 'react'
import { getApiHealth } from '@/api/health'
import { cn } from '@/lib/utils'

export function ApiStatus() {
  const [status, setStatus] = useState<'checking' | 'online' | 'offline'>('checking')
  const [attempt, setAttempt] = useState(0)

  useEffect(() => {
    const controller = new AbortController()
    getApiHealth(controller.signal)
      .then(() => { if (!controller.signal.aborted) setStatus('online') })
      .catch(() => { if (!controller.signal.aborted) setStatus('offline') })
    return () => controller.abort()
  }, [attempt])

  return (
    <button
      type="button"
      onClick={() => { setStatus('checking'); setAttempt((value) => value + 1) }}
      className="flex items-center gap-2 rounded px-1 py-2 text-xs text-muted-foreground outline-none focus-visible:ring-2 focus-visible:ring-ring"
      title="Check the FastAPI connection again"
      aria-label="Check API connection"
    >
      <span className={cn('size-1.5 rounded-full', status === 'online' ? 'bg-emerald-400' : status === 'offline' ? 'bg-amber-400' : 'bg-muted-foreground')} />
      <span role="status">{status === 'online' ? 'API connected' : status === 'offline' ? 'API offline' : 'Connecting to API…'}</span>
    </button>
  )
}

import { cn } from '@/lib/utils'
import type { Message } from '@/types/chat'

export function ChatMessage({ message, onReveal }: { message: Message; onReveal?: () => void }) {
  const isUser = message.role === 'user'
  const characters = useMemo(() => Array.from(message.content), [message.content])
  const [visible, setVisible] = useState(characters.length)
  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches
  const animate = !isUser && !reducedMotion
  const displayed = animate ? characters.slice(0, visible).join('') : message.content
  const writing = Boolean(message.streaming) || (animate && visible < characters.length)

  useEffect(() => {
    if (!animate || visible >= characters.length) return
    const timer = window.setInterval(() => {
      setVisible((current) => Math.min(characters.length, current + Math.max(1, Math.ceil((characters.length - current) / 25))))
    }, 16)
    return () => window.clearInterval(timer)
  }, [animate, characters.length, visible])

  useEffect(() => { onReveal?.() }, [displayed, onReveal])

  return (
    <article aria-label={isUser ? 'You' : 'Bubble Lab'} className={cn('message-enter w-fit max-w-full rounded-[16px] px-4 py-3 text-base leading-relaxed md:px-5 md:py-4 md:text-[17px]', isUser ? 'ml-auto bg-secondary md:max-w-[85%]' : 'border border-[#42677f] bg-card/20 md:max-w-[78%]')}>
      <p aria-busy={writing} className="whitespace-pre-wrap break-words [overflow-wrap:anywhere]">
        {displayed || (message.streaming ? 'Searching the corpus…' : '')}
        {writing && <span aria-hidden="true" className="ml-1 inline-block h-4 w-0.5 animate-pulse bg-primary align-middle motion-reduce:animate-none" />}
      </p>
      {message.error && <p role="alert" className="mt-3 text-sm text-destructive">{message.error}</p>}
      {message.source && <p className="mt-4 font-mono text-sm tracking-wide text-muted-foreground">Source: {message.source}</p>}
      {message.timestamp && !writing && (
        <time dateTime={message.timestamp} className="mt-2 block text-right text-xs text-muted-foreground">
          {new Date(message.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
        </time>
      )}
    </article>
  )
}
import { useEffect, useMemo, useState } from 'react'

import { cn } from '@/lib/utils'
import type { Message } from '@/types/chat'

export function ChatMessage({ message }: { message: Message }) {
  const isUser = message.role === 'user'
  return (
    <article aria-label={isUser ? 'You' : 'Bubble Lab'} className={cn('message-enter w-fit max-w-full rounded-[16px] px-4 py-3 text-base leading-relaxed md:px-5 md:py-4 md:text-[17px]', isUser ? 'ml-auto bg-secondary md:max-w-[85%]' : 'border border-[#42677f] bg-card/20 md:max-w-[78%]')}>
      <p className="whitespace-pre-wrap break-words [overflow-wrap:anywhere]">{message.content}</p>
      {message.source && <p className="mt-4 font-mono text-sm tracking-wide text-muted-foreground">Source: {message.source}</p>}
      {message.timestamp && (
        <time dateTime={message.timestamp} className="mt-2 block text-right text-xs text-muted-foreground">
          {new Date(message.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
        </time>
      )}
    </article>
  )
}

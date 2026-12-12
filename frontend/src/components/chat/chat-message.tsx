import { cn } from '@/lib/utils'
import type { Message } from '@/types/chat'

export function ChatMessage({ message }: { message: Message }) {
  const isUser = message.role === 'user'
  return (
    <article aria-label={isUser ? 'You' : 'Bubble Lab'} className={cn('message-enter w-fit max-w-full rounded-[18px] px-5 py-4 text-[18px] leading-[1.35] md:px-6 md:py-5 md:text-[clamp(1.25rem,1.9vw,1.75rem)]', isUser ? 'ml-auto bg-secondary md:max-w-[85%]' : 'border border-[#42677f] bg-card/20 md:max-w-[72%]')}>
      <p className="whitespace-pre-wrap break-words [overflow-wrap:anywhere]">{message.content}</p>
      {message.source && <p className="mt-6 font-mono text-sm tracking-wide text-muted-foreground md:text-xl">Source: {message.source}</p>}
    </article>
  )
}

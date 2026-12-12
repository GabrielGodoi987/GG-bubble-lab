import { Menu, Plus } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { ApiStatus } from './api-status'
import { cn } from '@/lib/utils'
import type { Conversation } from '@/types/chat'

type Props = {
  conversations: Conversation[]
  activeId: string
  onSelect: (id: string) => void
  onNew: () => void
  onCollapse?: () => void
}

export function ChatSidebar({ conversations, activeId, onSelect, onNew, onCollapse }: Props) {
  return (
    <div className="sidebar-surface flex h-full min-h-0 flex-col px-5 pb-5 pt-6 md:pt-7">
      {onCollapse && (
        <Button variant="ghost" size="icon" className="mb-6 ml-1 size-12 justify-start hover:bg-transparent hover:text-primary" aria-label="Collapse history" aria-expanded={true} onClick={onCollapse}>
          <Menu className="size-8" strokeWidth={1.8} />
        </Button>
      )}
      <h2 className="mb-6 px-3 text-[27px] font-medium tracking-tight">History</h2>
      <nav aria-label="Conversation history" className="flex min-h-0 flex-col gap-1 overflow-y-auto">
        {conversations.map((conversation) => (
          <Button
            key={conversation.id}
            variant="ghost"
            aria-current={activeId === conversation.id ? 'page' : undefined}
            onClick={() => onSelect(conversation.id)}
            className={cn('h-auto min-h-14 w-full justify-start rounded-xl px-4 py-3 text-left text-[18px] font-normal xl:text-[21px]', activeId === conversation.id && 'bg-accent')}
          >
            <span className="truncate">{conversation.title}</span>
          </Button>
        ))}
      </nav>
      <Button variant="outline" className="mt-10 h-14 w-full shrink-0 gap-1 rounded-xl border-input bg-transparent text-xl font-medium text-muted-foreground hover:bg-accent hover:text-foreground" onClick={onNew}>
        <Plus className="size-5" /> New chat
      </Button>
      <div className="mt-auto px-3 pt-8">
        <p className="text-xs leading-5 text-muted-foreground/80">Preview · local conversations</p>
        <ApiStatus />
      </div>
    </div>
  )
}

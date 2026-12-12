import { useEffect, useRef, useState } from 'react'
import { Menu } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Sheet, SheetContent, SheetDescription, SheetTitle, SheetTrigger } from '@/components/ui/sheet'
import { Brand } from '@/components/chat/brand'
import { ChatSidebar } from '@/components/chat/chat-sidebar'
import { ChatMessage } from '@/components/chat/chat-message'
import { ChatComposer } from '@/components/chat/chat-composer'
import { demoConversations } from '@/data/demo-conversations'
import type { Conversation } from '@/types/chat'

function App() {
  const [conversations, setConversations] = useState<Conversation[]>(demoConversations)
  const [activeId, setActiveId] = useState('bubble')
  const [sidebarOpen, setSidebarOpen] = useState(true)
  const [mobileOpen, setMobileOpen] = useState(false)
  const messagesEnd = useRef<HTMLDivElement>(null)
  const active = conversations.find((conversation) => conversation.id === activeId)!

  useEffect(() => {
    messagesEnd.current?.scrollIntoView({ block: 'end' })
  }, [activeId, active.messages.length])

  function selectConversation(id: string) {
    setActiveId(id)
    setMobileOpen(false)
  }

  function newConversation() {
    const id = crypto.randomUUID()
    setConversations((current) => [{ id, title: 'New chat', messages: [] }, ...current])
    selectConversation(id)
  }

  function sendMessage(content: string) {
    setConversations((current) => current.map((conversation) => conversation.id !== activeId ? conversation : {
      ...conversation,
      title: conversation.messages.length === 0 ? content : conversation.title,
      messages: [...conversation.messages,
        { id: crypto.randomUUID(), role: 'user', content },
        { id: crypto.randomUUID(), role: 'assistant', content: 'Message received in this preview. Once RAG is connected, answers and their sources will appear here.' },
      ],
    }))
  }

  const sidebarProps = { conversations, activeId, onSelect: selectConversation, onNew: newConversation }

  return (
    <div className="lab-surface flex h-dvh min-h-0 overflow-hidden">
      {sidebarOpen && (
        <aside aria-label="Sidebar" className="hidden h-full w-[min(21.25vw,326px)] min-w-[260px] shrink-0 border-r border-border md:block">
          <ChatSidebar {...sidebarProps} onCollapse={() => setSidebarOpen(false)} />
        </aside>
      )}
      <main className="flex min-w-0 flex-1 flex-col">
        <header className="flex h-20 shrink-0 items-center gap-4 border-b border-border px-4 md:h-[106px] md:px-10">
          <div className="md:hidden">
            <Sheet open={mobileOpen} onOpenChange={setMobileOpen}>
              <SheetTrigger asChild>
                <Button variant="ghost" size="icon" aria-label="Open history"><Menu className="size-6" /></Button>
              </SheetTrigger>
              <SheetContent side="left" className="w-[min(88vw,326px)] gap-0 border-border p-0 pt-9">
                <SheetTitle className="sr-only">Conversation history</SheetTitle>
                <SheetDescription className="sr-only">Choose a demo conversation or start a new chat.</SheetDescription>
                <ChatSidebar {...sidebarProps} />
              </SheetContent>
            </Sheet>
          </div>
          {!sidebarOpen && <Button variant="ghost" size="icon" className="hidden md:inline-flex" aria-label="Open history" aria-expanded={false} onClick={() => setSidebarOpen(true)}><Menu className="size-7" /></Button>}
          <Brand />
        </header>
        <section aria-label="Conversation" className="min-h-0 flex-1 overflow-y-auto px-4 py-7 md:px-9 md:py-12">
          {active.messages.length === 0 ? (
            <div className="flex min-h-full flex-col items-center justify-center gap-3 px-4 text-center">
              <p className="text-2xl font-medium tracking-tight md:text-3xl">Every discovery starts with a question.</p>
              <p className="max-w-sm text-sm leading-6 text-muted-foreground">A space to explore ideas, connect sources, and learn. Start a test conversation.</p>
            </div>
          ) : (
            <div role="log" aria-label="Conversation messages" aria-live="polite" className="flex flex-col gap-7 md:gap-11">
              {active.messages.map((message) => <ChatMessage key={message.id} message={message} />)}
            </div>
          )}
          <div ref={messagesEnd} />
        </section>
        <div className="shrink-0 px-4 pb-5 pt-3 md:px-9 md:pb-10">
          <ChatComposer key={activeId} onSend={sendMessage} />
        </div>
      </main>
    </div>
  )
}

export default App

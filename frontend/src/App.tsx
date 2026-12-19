import { useCallback, useEffect, useRef, useState } from 'react'
import { Menu } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Sheet, SheetContent, SheetDescription, SheetTitle, SheetTrigger } from '@/components/ui/sheet'
import { Brand } from '@/components/chat/brand'
import { ChatSidebar } from '@/components/chat/chat-sidebar'
import { ChatMessage } from '@/components/chat/chat-message'
import { ChatComposer } from '@/components/chat/chat-composer'
import { streamChatMessage } from '@/api/chat'
import type { Conversation, Message } from '@/types/chat'

function App() {
  const [conversations, setConversations] = useState<Conversation[]>([{ id: 'initial', title: 'New chat', messages: [] }])
  const [activeId, setActiveId] = useState('initial')
  const [pendingIds, setPendingIds] = useState<string[]>([])
  const [sidebarOpen, setSidebarOpen] = useState(true)
  const [mobileOpen, setMobileOpen] = useState(false)
  const messagesEnd = useRef<HTMLDivElement>(null)
  const active = conversations.find((conversation) => conversation.id === activeId)!
  const scrollToLatest = useCallback(() => {
    messagesEnd.current?.scrollIntoView({ block: 'end' })
  }, [])

  useEffect(() => {
    messagesEnd.current?.scrollIntoView({ block: 'end' })
  }, [activeId, active.messages])

  function selectConversation(id: string) {
    setActiveId(id)
    setMobileOpen(false)
  }

  function newConversation() {
    const id = crypto.randomUUID()
    setConversations((current) => [{ id, title: 'New chat', messages: [] }, ...current])
    selectConversation(id)
  }

  async function sendMessage(content: string) {
    const conversationId = activeId
    if (pendingIds.includes(conversationId)) return
    const assistantId = crypto.randomUUID()
    const userMessage: Message = { id: crypto.randomUUID(), role: 'user', content, timestamp: new Date().toISOString() }
    const assistantMessage: Message = {
      id: assistantId,
      role: 'assistant',
      content: '',
      streaming: true,
    }

    setPendingIds((current) => [...current, conversationId])
    setConversations((current) => current.map((conversation) => conversation.id !== conversationId ? conversation : {
      ...conversation,
      title: conversation.messages.length === 0 ? content : conversation.title,
      messages: [...conversation.messages, userMessage, assistantMessage],
    }))

    try {
      const response = await streamChatMessage(content, (text) => {
        setConversations((current) => current.map((conversation) => conversation.id !== conversationId ? conversation : {
          ...conversation,
          messages: conversation.messages.map((message) => message.id !== assistantId ? message : {
            ...message,
            content: message.content + text,
          }),
        }))
      })
      const timestamp = new Date().toISOString()
      setConversations((current) => current.map((conversation) => conversation.id !== conversationId ? conversation : {
        ...conversation,
        messages: conversation.messages.map((message) => message.id !== assistantId ? message : {
          ...message,
          content: response.answer,
          streaming: false,
          timestamp,
        }),
      }))
    } catch (error) {
      const message = error instanceof Error ? error.message : 'Could not reach the API.'
      const timestamp = new Date().toISOString()
      setConversations((current) => current.map((conversation) => conversation.id !== conversationId ? conversation : {
        ...conversation,
        messages: conversation.messages.map((item) => item.id !== assistantId ? item : {
          ...item,
          error: message,
          streaming: false,
          timestamp,
        }),
      }))
    } finally {
      setPendingIds((current) => current.filter((id) => id !== conversationId))
    }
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
        <header className="flex h-16 shrink-0 items-center gap-4 border-b border-border px-4 md:h-20 md:px-8">
          <div className="md:hidden">
            <Sheet open={mobileOpen} onOpenChange={setMobileOpen}>
              <SheetTrigger asChild>
                <Button variant="ghost" size="icon" aria-label="Open history"><Menu className="size-6" /></Button>
              </SheetTrigger>
              <SheetContent side="left" className="w-[min(88vw,326px)] gap-0 border-border p-0 pt-9">
                <SheetTitle className="sr-only">Conversation history</SheetTitle>
                <SheetDescription className="sr-only">Choose a conversation or start a new chat.</SheetDescription>
                <ChatSidebar {...sidebarProps} />
              </SheetContent>
            </Sheet>
          </div>
          {!sidebarOpen && <Button variant="ghost" size="icon" className="hidden md:inline-flex" aria-label="Open history" aria-expanded={false} onClick={() => setSidebarOpen(true)}><Menu className="size-7" /></Button>}
          <Brand />
        </header>
        <section aria-label="Conversation" className="min-h-0 flex-1 overflow-y-auto px-4 py-6 md:px-8 md:py-8">
          {active.messages.length === 0 ? (
            <div className="flex min-h-full flex-col items-center justify-center gap-3 px-4 text-center">
              <p className="text-2xl font-medium tracking-tight md:text-3xl">Every discovery starts with a question.</p>
              <p className="max-w-sm text-sm leading-6 text-muted-foreground">Explore economics and finance using the document collection.</p>
            </div>
          ) : (
            <div role="log" aria-label="Conversation messages" aria-live="polite" className="flex flex-col gap-5 md:gap-7">
              {active.messages.map((message, index) => <ChatMessage key={message.id} message={message} onReveal={index === active.messages.length - 1 ? scrollToLatest : undefined} />)}
            </div>
          )}
          <div ref={messagesEnd} />
        </section>
        <div className="shrink-0 px-4 pb-5 pt-3 md:px-8 md:pb-7">
          <ChatComposer key={activeId} onSend={sendMessage} disabled={pendingIds.includes(activeId)} />
        </div>
      </main>
    </div>
  )
}

export default App

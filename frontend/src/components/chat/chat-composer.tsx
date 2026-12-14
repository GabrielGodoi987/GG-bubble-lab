import { useState, type FormEvent } from 'react'
import { ArrowUp } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Textarea } from '@/components/ui/textarea'

export function ChatComposer({ onSend, disabled = false }: { onSend: (content: string) => void, disabled?: boolean }) {
  const [value, setValue] = useState('')

  function submit(event?: FormEvent) {
    event?.preventDefault()
    const content = value.trim()
    if (!content || disabled) return
    onSend(content)
    setValue('')
  }

  return (
    <form onSubmit={submit} className="flex items-end gap-3 rounded-[18px] border border-input bg-card/40 p-3 shadow-[0_0_0_1px_#40617a22] focus-within:ring-2 focus-within:ring-ring/50 md:p-3.5">
      <label htmlFor="chat-message" className="sr-only">Type your question</label>
      <Textarea
        id="chat-message"
        value={value}
        disabled={disabled}
        onChange={(event) => setValue(event.target.value)}
        onKeyDown={(event) => {
          if (event.key === 'Enter' && !event.shiftKey && !event.nativeEvent.isComposing) {
            event.preventDefault()
            submit()
          }
        }}
        placeholder="Type your question..."
        maxLength={4000}
        rows={1}
        className="max-h-40 min-h-11 resize-none rounded-none border-0 bg-transparent px-2 py-2 text-base leading-7 shadow-none placeholder:text-[#7793ac] focus-visible:ring-0 md:px-3 dark:bg-transparent"
      />
      <Button type="submit" size="icon" disabled={disabled || !value.trim()} aria-label="Send message" className="size-10 shrink-0 rounded-[10px] bg-primary shadow-[inset_0_1px_5px_#ffffff26] disabled:opacity-60 md:size-11">
        <ArrowUp className="size-6" strokeWidth={1.8} />
      </Button>
    </form>
  )
}

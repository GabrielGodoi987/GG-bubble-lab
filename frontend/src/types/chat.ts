export type Message = {
  id: string
  role: 'user' | 'assistant'
  content: string
  timestamp?: string
  source?: string
  streaming?: boolean
  error?: string
}

export type Conversation = {
  id: string
  title: string
  messages: Message[]
}

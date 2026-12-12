import type { Conversation } from '@/types/chat'

// Static content that reproduces the visual reference. It does not come from a RAG.
export const demoConversations: Conversation[] = [
  {
    id: 'bubble',
    title: 'What is a bubble?',
    messages: [
      { id: 'bubble-user', role: 'user', content: 'What is an economic bubble?' },
      {
        id: 'bubble-assistant',
        role: 'assistant',
        content: 'A bubble occurs when an asset price rises far above what its fundamentals justify.',
        source: 'St. Louis Fed',
      },
    ],
  },
  {
    id: 'tulips',
    title: 'The tulip bubble',
    messages: [
      { id: 'tulips-user', role: 'user', content: 'How will we study the tulip bubble?' },
      { id: 'tulips-assistant', role: 'assistant', content: 'This will be one of our lab topics. For now, this conversation is just an interface example.' },
    ],
  },
  {
    id: 'value',
    title: 'Price and intrinsic value',
    messages: [
      { id: 'value-user', role: 'user', content: 'What is the difference between price and intrinsic value?' },
      { id: 'value-assistant', role: 'assistant', content: 'We will explore this question once the knowledge base is connected. This is a demo conversation.' },
    ],
  },
]

import { apiPost } from './client'

export type ChatResponse = {
  answer: string
}

export function sendChatMessage(question: string, signal?: AbortSignal) {
  return apiPost<ChatResponse>('/chat', { question }, signal)
}

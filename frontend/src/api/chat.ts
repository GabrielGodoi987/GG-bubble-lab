import { apiPost, apiPostStream } from './client'

export type ChatResponse = {
  answer: string
}

export function sendChatMessage(question: string, signal?: AbortSignal) {
  return apiPost<ChatResponse>('/chat', { question }, signal)
}

export async function streamChatMessage(
  question: string,
  onToken: (text: string) => void,
  signal?: AbortSignal,
): Promise<ChatResponse> {
  let answer: string | undefined
  await apiPostStream('/chat/stream', { question }, (event) => {
    if (!event || typeof event !== 'object' || !('type' in event)) {
      throw new Error('The API returned an invalid stream event.')
    }
    if (answer !== undefined) throw new Error('The API returned data after completing the answer.')
    if (event.type === 'token' && 'text' in event && typeof event.text === 'string') {
      onToken(event.text)
    } else if (event.type === 'done' && 'answer' in event && typeof event.answer === 'string') {
      answer = event.answer
    } else if (event.type === 'error' && 'message' in event && typeof event.message === 'string') {
      throw new Error(event.message)
    } else if (event.type !== 'ping') {
      throw new Error('The API returned an invalid stream event.')
    }
  }, signal)
  if (answer === undefined) throw new Error('The response was interrupted. Please try again.')
  return { answer }
}

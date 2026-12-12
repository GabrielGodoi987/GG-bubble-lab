import { apiGet } from './client'

type Health = { status: 'ok' }

export function getApiHealth(signal?: AbortSignal) {
  return apiGet<Health>('/health', signal)
}

export function getChromaHealth(signal?: AbortSignal) {
  return apiGet<Health>('/health/chroma', signal)
}

export function getRedisHealth(signal?: AbortSignal) {
  return apiGet<Health>('/health/redis', signal)
}

import axios from 'axios'

import type { TriageResponse } from './types'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8080',
  timeout: 20000,
})

export async function triageComplaint(message: string): Promise<TriageResponse> {
  const response = await api.post<TriageResponse>('/api/triage', { message })
  return response.data
}

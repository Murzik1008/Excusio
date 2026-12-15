import client from './client'
import type { GroupedExplanations, ExplanationCheckRequest } from '../types'

export const adminApi = {
  getExplanations: () =>
    client.get<GroupedExplanations[]>('/admin/explanations').then((r) => r.data),

  checkExplanation: (id: number, data: ExplanationCheckRequest) =>
    client.post(`/check-explanation/${id}`, data).then((r) => r.data),

  downloadFile: (id: number) =>
    client.get(`/download-file/${id}`, { responseType: 'blob' }).then((r) => r.data),

  triggerSync: () => client.post('/sync').then((r) => r.data),
}

export const authApi = {
  login: (username: string, password: string) =>
    client.post('/head/login', { username, password }).then((r) => r.data),
}

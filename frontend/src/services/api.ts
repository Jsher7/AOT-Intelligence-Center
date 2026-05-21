import axios from 'axios'

const API_BASE_URL = (import.meta as any).env?.VITE_API_URL || ''

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: { 'Content-Type': 'application/json' },
})

export const chatApi = {
  sendMessage: async (message: string, sessionId?: string) => {
    const response = await api.post('/api/chat/', { message, session_id: sessionId })
    return response.data
  },

  uploadAndChat: async (formData: FormData) => {
    const uploadResponse = await api.post('/api/upload/', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
    const fileId = uploadResponse.data.file_id
    const query = formData.get('query') as string

    const formData2 = new FormData()
    formData2.append('file_id', fileId)
    formData2.append('query', query || 'Analyze this document')

    const analysisResponse = await api.post('/api/upload/analyze', formData2, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
    return { response: analysisResponse.data.analysis, file_id: fileId, sources: [] }
  },

  streamMessage: async (message: string, onChunk: (chunk: string) => void) => {
    const response = await fetch(`${API_BASE_URL}/api/chat/stream`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message }),
    })
    const reader = response.body?.getReader()
    const decoder = new TextDecoder()
    if (reader) {
      while (true) {
        const { done, value } = await reader.read()
        if (done) break
        const chunk = decoder.decode(value)
        for (const line of chunk.split('\n')) {
          if (line.startsWith('data: ')) {
            const data = JSON.parse(line.slice(6))
            if (data.chunk) onChunk(data.chunk)
            if (data.is_final) return data
          }
        }
      }
    }
  },
}

export const voiceApi = {
  transcribe: async (audioBlob: Blob, language?: 'en' | 'hi' | 'bn') => {
    const formData = new FormData()
    formData.append('audio', audioBlob, 'recording.webm')
    if (language) formData.append('language', language)
    const response = await api.post('/api/voice/transcribe', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
    return response.data as {
      text: string
      language: string
      confidence: number
      duration_seconds: number
    }
  },
}

export const healthApi = {
  checkHealth: async () => {
    const response = await api.get('/health')
    return response.data
  },
}

export default api

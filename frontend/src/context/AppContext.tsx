import { createContext, useContext, useState, useCallback, ReactNode } from 'react'

export interface Source {
  title: string
  url: string
  relevance_score: number
  excerpt?: string
}

export interface Message {
  id: string
  role: 'user' | 'assistant' | 'system'
  content: string
  timestamp: Date
  sources?: Source[]
  fileAttached?: string
}

export interface UploadedFile {
  id: string
  name: string
  type: string
  path: string
}

interface AppState {
  messages: Message[]
  sessionId: string | null
  isTyping: boolean
  uploadedFile: UploadedFile | null
  addMessage: (message: Omit<Message, 'id' | 'timestamp'>) => void
  clearMessages: () => void
  setTyping: (isTyping: boolean) => void
  setUploadedFile: (file: UploadedFile | null) => void
  setSessionId: (id: string) => void
}

const AppContext = createContext<AppState | null>(null)

export function AppProvider({ children }: { children: ReactNode }) {
  const [messages, setMessages] = useState<Message[]>([])
  const [sessionId, setSessionId] = useState<string | null>(null)
  const [isTyping, setIsTypingState] = useState(false)
  const [uploadedFile, setUploadedFile] = useState<UploadedFile | null>(null)

  const addMessage = useCallback((message: Omit<Message, 'id' | 'timestamp'>) => {
    setMessages(prev => [...prev, {
      ...message,
      id: `msg-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`,
      timestamp: new Date(),
    }])
  }, [])

  const clearMessages = useCallback(() => setMessages([]), [])
  const setTyping = useCallback((typing: boolean) => setIsTypingState(typing), [])

  return (
    <AppContext.Provider value={{
      messages, sessionId, isTyping, uploadedFile,
      addMessage, clearMessages, setTyping, setUploadedFile, setSessionId,
    }}>
      {children}
    </AppContext.Provider>
  )
}

export function useAppState() {
  const context = useContext(AppContext)
  if (!context) throw new Error('useAppState must be used within AppProvider')
  return context
}

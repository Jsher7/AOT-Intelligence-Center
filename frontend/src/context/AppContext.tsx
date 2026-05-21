import { createContext, useContext, useState, useCallback, useEffect, ReactNode } from 'react'
import { t } from '../i18n/strings'

export type Lang = 'en' | 'hi' | 'bn'
const LANG_KEY = 'aot-lang'

function loadInitialLang(): Lang {
  if (typeof window === 'undefined') return 'en'
  const v = window.localStorage.getItem(LANG_KEY)
  return v === 'hi' || v === 'bn' ? v : 'en'
}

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
  language: Lang
  addMessage: (message: Omit<Message, 'id' | 'timestamp'>) => void
  clearMessages: () => void
  setTyping: (isTyping: boolean) => void
  setUploadedFile: (file: UploadedFile | null) => void
  setSessionId: (id: string) => void
  setLanguage: (lang: Lang) => void
}

const AppContext = createContext<AppState | null>(null)

export function AppProvider({ children }: { children: ReactNode }) {
  const [messages, setMessages] = useState<Message[]>([])
  const [sessionId, setSessionId] = useState<string | null>(null)
  const [isTyping, setIsTypingState] = useState(false)
  const [uploadedFile, setUploadedFile] = useState<UploadedFile | null>(null)
  const [language, setLanguageState] = useState<Lang>(loadInitialLang)

  useEffect(() => {
    try { window.localStorage.setItem(LANG_KEY, language) } catch {}
  }, [language])

  // Switch language and, if a conversation is already in progress,
  // append a system banner so the change is visible in the timeline.
  // Using functional state for both reads avoids stale-closure bugs and lets
  // us keep an empty deps array — consumers never need a fresh reference.
  const setLanguage = useCallback((lang: Lang) => {
    setLanguageState(prev => {
      if (prev !== lang) {
        setMessages(msgs => msgs.length === 0 ? msgs : [...msgs, {
          id: `msg-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`,
          role: 'system',
          content: t[lang].switchedTo,
          timestamp: new Date(),
        }])
      }
      return lang
    })
  }, [])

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
      messages, sessionId, isTyping, uploadedFile, language,
      addMessage, clearMessages, setTyping, setUploadedFile, setSessionId, setLanguage,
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

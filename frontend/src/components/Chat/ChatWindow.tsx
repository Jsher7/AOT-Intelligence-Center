import { useRef, useEffect, useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { FiArrowLeft, FiTrash2 } from 'react-icons/fi'
import GlassButton from '../Landing/GlassButton'
import MessageList from './MessageList'
import ChatInput from './ChatInput'
import LiquidBackground from '../Landing/LiquidBackground'
import { useAppState } from '../../context/AppContext'
import { chatApi } from '../../services/api'
import LanguageSelector from './LanguageSelector'
import { t } from '../../i18n/strings'

interface ChatWindowProps {
  onBack: () => void
}

export default function ChatWindow({ onBack }: ChatWindowProps) {
  const { messages, addMessage, clearMessages, setTyping, isTyping, language } = useAppState()
  const ui = t[language]
  const messagesEndRef = useRef<HTMLDivElement>(null)
  const [streamingContent, setStreamingContent] = useState('')
  const [isStreaming, setIsStreaming] = useState(false)

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, streamingContent, isStreaming])

  const handleSendMessage = async (content: string, file?: File) => {
    addMessage({ role: 'user', content, fileAttached: file?.name })
    setTyping(true)
    setStreamingContent('')
    setIsStreaming(true)
    
    try {
      if (file) {
        const formData = new FormData()
        formData.append('file', file)
        formData.append('query', content)
        const result = await chatApi.uploadAndChat(formData)
        addMessage({ role: 'assistant', content: result.response, sources: result.sources || [] })
      } else {
        // Use streaming for instant feedback
        let accumulated = ''
        await chatApi.streamMessage(content, (chunk: string) => {
          accumulated += chunk
          setStreamingContent(accumulated)
        })
        // Add the complete message after streaming finishes
        addMessage({ role: 'assistant', content: accumulated, sources: [] })
        setStreamingContent('')
      }
    } catch (error: any) {
      addMessage({
        role: 'assistant',
        content: `${ui.errorPrefix} ${error.message || ''}`.trim(),
      })
    } finally {
      setTyping(false)
      setIsStreaming(false)
    }
  }

  // Combine stored messages with streaming content for display
  const allMessages = isStreaming && streamingContent
    ? [...messages, { 
        id: 'streaming', 
        role: 'assistant' as const, 
        content: streamingContent, 
        sources: [],
        timestamp: new Date()
      }]
    : messages

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -20 }}
      transition={{ duration: 0.3 }}
      className="relative w-full h-full flex flex-col"
    >
      <LiquidBackground />

      <motion.header
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.1 }}
        className="relative z-20 flex items-center justify-between px-4 py-3 glass-dark"
      >
        <div className="flex items-center gap-4">
          <GlassButton variant="ghost" size="sm" onClick={onBack}>
            <FiArrowLeft className="w-5 h-5" />
          </GlassButton>
          <div>
            <h1 className="text-lg font-semibold text-white">{ui.appTitle}</h1>
            <p className="text-xs text-white/50">{ui.appSubtitle}</p>
          </div>
        </div>
        <div className="flex items-center gap-2">
          <LanguageSelector />
          <GlassButton variant="ghost" size="sm" onClick={clearMessages} title={ui.clearChat}>
            <FiTrash2 className="w-4 h-4" />
          </GlassButton>
        </div>
      </motion.header>

      <div className="relative z-10 flex-1 overflow-y-auto px-4 py-4">
        <AnimatePresence>
          {messages.length === 0 && !isTyping && (
            <motion.div
              initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}
              className="flex flex-col items-center justify-center h-full text-center"
            >
              <div className="glass-panel p-8 max-w-md">
                <h2 className="text-xl font-semibold text-white mb-4">
                  {ui.welcomeTitle}
                </h2>
                <p className="text-white/60 mb-4">{ui.welcomeBody}</p>
                <div className="flex flex-wrap gap-2 justify-center">
                  {ui.topics.map(topic => (
                    <span key={topic}
                      className="px-3 py-1 rounded-full bg-violet-500/20 text-violet-300 text-sm">
                      {topic}
                    </span>
                  ))}
                </div>
              </div>
            </motion.div>
          )}
        </AnimatePresence>

        <MessageList messages={allMessages} isTyping={isTyping || isStreaming} />
        <div ref={messagesEndRef} />
      </div>

      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.2 }}
        className="relative z-20 px-4 py-3"
      >
        <ChatInput onSendMessage={handleSendMessage} isTyping={isTyping} />
      </motion.div>
    </motion.div>
  )
}

import { motion, AnimatePresence } from 'framer-motion'
import MessageBubble from './MessageBubble'
import { Message } from '../../context/AppContext'

interface MessageListProps {
  messages: Message[]
  isTyping: boolean
}

export default function MessageList({ messages, isTyping }: MessageListProps) {
  return (
    <div className="space-y-4 max-w-4xl mx-auto">
      <AnimatePresence mode="popLayout">
        {messages.map((msg) => (
          <motion.div key={msg.id}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, scale: 0.95 }}
            transition={{ duration: 0.3 }}>
            <MessageBubble message={msg} />
          </motion.div>
        ))}
      </AnimatePresence>

      {isTyping && (
        <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }}
          className="flex justify-start">
          <div className="glass-panel p-4">
            <div className="flex items-center gap-3">
              <div className="flex space-x-1">
                <div className="w-2 h-2 bg-violet-400 rounded-full animate-bounce" />
                <div className="w-2 h-2 bg-violet-400 rounded-full animate-bounce animation-delay-100" />
                <div className="w-2 h-2 bg-violet-400 rounded-full animate-bounce animation-delay-200" />
              </div>
              <span className="text-sm text-white/60">Thinking...</span>
            </div>
          </div>
        </motion.div>
      )}
    </div>
  )
}

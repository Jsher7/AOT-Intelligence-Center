import { useState, useRef, useCallback } from 'react'
import { FiSend, FiMic, FiPaperclip, FiX, FiFile } from 'react-icons/fi'
import { motion } from 'framer-motion'
import GlassButton from '../Landing/GlassButton'

interface ChatInputProps {
  onSendMessage: (content: string, file?: File) => void
  isTyping: boolean
}

export default function ChatInput({ onSendMessage, isTyping }: ChatInputProps) {
  const [input, setInput] = useState('')
  const [attachedFile, setAttachedFile] = useState<File | null>(null)
  const [isRecording, setIsRecording] = useState(false)
  const fileInputRef = useRef<HTMLInputElement>(null)
  const textareaRef = useRef<HTMLTextAreaElement>(null)
  const mediaRecorderRef = useRef<MediaRecorder | null>(null)
  const chunksRef = useRef<Blob[]>([])

  const handleSubmit = () => {
    if (isTyping || (!input.trim() && !attachedFile)) return
    onSendMessage(input, attachedFile || undefined)
    setInput('')
    setAttachedFile(null)
    if (textareaRef.current) textareaRef.current.style.height = 'auto'
  }

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSubmit()
    }
  }

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file) return
    const validTypes = ['image/jpeg', 'image/png', 'image/gif', 'image/webp',
      'application/pdf', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document']
    if (!validTypes.includes(file.type)) {
      alert('Invalid file type. Please upload an image, PDF, or DOCX.')
      return
    }
    if (file.size > 20 * 1024 * 1024) {
      alert('File too large. Maximum size is 20MB.')
      return
    }
    setAttachedFile(file)
  }

  const handleVoiceRecord = useCallback(async () => {
    if (isRecording) {
      setIsRecording(false)
      mediaRecorderRef.current?.stop()
    } else {
      try {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
        const mediaRecorder = new MediaRecorder(stream)
        mediaRecorderRef.current = mediaRecorder
        chunksRef.current = []

        mediaRecorder.ondataavailable = (e) => chunksRef.current.push(e.data)
        mediaRecorder.onstop = async () => {
          const blob = new Blob(chunksRef.current, { type: 'audio/webm' })
          stream.getTracks().forEach(t => t.stop())
          try {
            const formData = new FormData()
            formData.append('audio', blob, 'recording.webm')
            const res = await fetch('/api/voice/transcribe', { method: 'POST', body: formData })
            const data = await res.json()
            if (data.text) setInput(prev => prev + (prev ? ' ' : '') + data.text)
          } catch (err) {
            console.error('Transcription failed:', err)
          }
        }

        mediaRecorder.start()
        setIsRecording(true)
      } catch (err) {
        alert('Microphone access denied.')
      }
    }
  }, [isRecording])

  const handleTextareaChange = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
    setInput(e.target.value)
    e.target.style.height = 'auto'
    e.target.style.height = `${Math.min(e.target.scrollHeight, 150)}px`
  }

  return (
    <div className="glass-panel p-3 sm:p-4">
      {attachedFile && (
        <motion.div initial={{ opacity: 0, y: -10 }} animate={{ opacity: 1, y: 0 }}
          className="flex items-center gap-2 mb-2 bg-white/5 rounded-lg px-3 py-2">
          <FiFile className="w-4 h-4 text-violet-400" />
          <span className="text-sm text-white/70 truncate flex-1">{attachedFile.name}</span>
          <button onClick={() => setAttachedFile(null)} className="p-1 hover:bg-white/10 rounded">
            <FiX className="w-4 h-4 text-white/50" />
          </button>
        </motion.div>
      )}

      <div className="flex items-end gap-2">
        <input type="file" ref={fileInputRef} onChange={handleFileSelect}
          accept="image/*,.pdf,.docx,.doc" className="hidden" />
        <GlassButton variant="ghost" size="sm" onClick={() => fileInputRef.current?.click()}
          disabled={isTyping} title="Attach file">
          <FiPaperclip className="w-5 h-5" />
        </GlassButton>

        <textarea ref={textareaRef} value={input} onChange={handleTextareaChange}
          onKeyDown={handleKeyDown} placeholder="Ask anything about AOT..." disabled={isTyping}
          rows={1}
          className="flex-1 px-4 py-3 bg-white/5 backdrop-blur-sm border border-white/20 rounded-xl text-white placeholder-white/40 resize-none focus:outline-none focus:border-violet-500/50 focus:ring-2 focus:ring-violet-500/20 transition-all" />

        <GlassButton variant="ghost" size="sm" onClick={handleVoiceRecord} disabled={isTyping}
          className={isRecording ? 'bg-red-500/20 border-red-500/50' : ''} title="Record voice">
          <FiMic className={`w-5 h-5 ${isRecording ? 'text-red-400 animate-pulse' : ''}`} />
        </GlassButton>

        <GlassButton variant="primary" size="sm" onClick={handleSubmit}
          disabled={isTyping || (!input.trim() && !attachedFile)}>
          {isTyping
            ? <div className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin" />
            : <FiSend className="w-5 h-5" />}
        </GlassButton>
      </div>

      <p className="text-center text-xs text-white/30 mt-2">
        Press Enter to send • Shift+Enter for new line
      </p>
    </div>
  )
}

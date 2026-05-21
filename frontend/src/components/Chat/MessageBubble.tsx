import { useState } from 'react'
import { FiUser, FiCpu, FiExternalLink, FiCopy, FiCheck } from 'react-icons/fi'
import ReactMarkdown from 'react-markdown'
import { Message } from '../../context/AppContext'

interface MessageBubbleProps {
  message: Message
}

export default function MessageBubble({ message }: MessageBubbleProps) {
  const [copied, setCopied] = useState(false)

  if (message.role === 'system') {
    return (
      <div className="flex justify-center my-2">
        <span className="text-xs text-white/50 italic bg-white/5 border border-white/10 rounded-full px-3 py-1">
          {message.content}
        </span>
      </div>
    )
  }

  const isUser = message.role === 'user'

  const handleCopy = () => {
    navigator.clipboard.writeText(message.content)
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  return (
    <div className={`flex items-start gap-3 ${isUser ? 'flex-row-reverse' : ''}`}>
      <div className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center
        ${isUser ? 'bg-violet-500/20' : 'bg-white/10'}`}>
        {isUser
          ? <FiUser className="w-4 h-4 text-violet-400" />
          : <FiCpu className="w-4 h-4 text-white/70" />}
      </div>

      <div className={`flex-1 max-w-[85%] sm:max-w-[75%] ${isUser ? 'text-right' : 'text-left'}`}>
        {message.fileAttached && (
          <div className="mb-2 inline-block">
            <div className="glass-light px-3 py-1.5 rounded-lg text-xs text-white/70">
              📎 {message.fileAttached}
            </div>
          </div>
        )}

        <div className={`relative group glass-panel p-4 ${isUser ? 'bg-violet-500/10 border-violet-500/30' : ''}`}>
          <div className="prose prose-invert prose-sm max-w-none">
            <ReactMarkdown
              components={{
                a: ({ ...props }) => (
                  <a {...props} target="_blank" rel="noopener noreferrer"
                    className="text-violet-400 hover:text-violet-300 underline inline-flex items-center gap-1">
                    {props.children}
                    <FiExternalLink className="w-3 h-3" />
                  </a>
                ),
                table: ({ ...props }) => (
                  <div className="overflow-x-auto my-2">
                    <table {...props} className="min-w-full divide-y divide-white/10" />
                  </div>
                ),
                th: ({ ...props }) => (
                  <th {...props} className="px-3 py-2 text-left text-xs font-medium text-white/70 uppercase bg-white/5" />
                ),
                td: ({ ...props }) => (
                  <td {...props} className="px-3 py-2 text-sm text-white/80" />
                ),
              }}
            >
              {message.content}
            </ReactMarkdown>
          </div>

          {!isUser && (
            <button onClick={handleCopy}
              className="absolute top-2 right-2 opacity-0 group-hover:opacity-100 transition-opacity p-1 hover:bg-white/10 rounded">
              {copied
                ? <FiCheck className="w-3.5 h-3.5 text-green-400" />
                : <FiCopy className="w-3.5 h-3.5 text-white/50" />}
            </button>
          )}
        </div>

        {!isUser && message.sources && message.sources.length > 0 && (
          <div className="mt-2 flex flex-wrap gap-2">
            <span className="text-xs text-white/40">Sources:</span>
            {message.sources.slice(0, 3).map((source, idx) => (
              <a key={idx} href={source.url} target="_blank" rel="noopener noreferrer"
                className="text-xs text-violet-400 hover:text-violet-300 underline inline-flex items-center gap-1">
                {source.title || `Source ${idx + 1}`}
                <FiExternalLink className="w-3 h-3" />
              </a>
            ))}
          </div>
        )}

        <div className={`mt-1 text-xs text-white/30 ${isUser ? 'text-right' : ''}`}>
          {message.timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
        </div>
      </div>
    </div>
  )
}

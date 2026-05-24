import { useEffect, useRef } from 'react'
import { Brain } from 'lucide-react'
import MessageBubble from './MessageBubble'
import useStore from '../../store/useStore'

function TypingIndicator() {
  return (
    <div className="flex gap-3">
      <div className="w-8 h-8 rounded-full bg-gray-700 shrink-0 flex items-center justify-center">
        <Brain className="w-4 h-4 text-blue-400" />
      </div>
      <div className="bg-gray-800 rounded-2xl rounded-tl-sm px-4 py-3 flex items-center gap-1">
        <span className="w-2 h-2 bg-gray-400 rounded-full animate-bounce [animation-delay:0ms]" />
        <span className="w-2 h-2 bg-gray-400 rounded-full animate-bounce [animation-delay:150ms]" />
        <span className="w-2 h-2 bg-gray-400 rounded-full animate-bounce [animation-delay:300ms]" />
      </div>
    </div>
  )
}

function EmptyState() {
  return (
    <div className="flex-1 flex flex-col items-center justify-center gap-4 text-center px-8">
      <div className="w-16 h-16 rounded-2xl bg-blue-600/20 flex items-center justify-center">
        <Brain className="w-8 h-8 text-blue-400" />
      </div>
      <div>
        <h2 className="text-xl font-semibold text-white mb-1">OmniMind</h2>
        <p className="text-gray-400 text-sm max-w-xs">
          Ask anything — insurance policies, user data, current news, research papers, or general knowledge.
        </p>
      </div>
      <p className="text-xs text-gray-600">Click a tool on the left to get started.</p>
    </div>
  )
}

export default function ChatWindow() {
  const messages = useStore((s) => s.messages)
  const isLoading = useStore((s) => s.isLoading)
  const bottomRef = useRef(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, isLoading])

  return (
    <div className="flex-1 overflow-y-auto px-6 py-6 flex flex-col gap-4">
      {messages.length === 0 && !isLoading ? (
        <EmptyState />
      ) : (
        <>
          {messages.map((msg) => (
            <MessageBubble key={msg.id} message={msg} />
          ))}
          {isLoading && <TypingIndicator />}
        </>
      )}
      <div ref={bottomRef} />
    </div>
  )
}

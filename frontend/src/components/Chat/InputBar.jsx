import { useEffect, useRef, useState } from 'react'
import { SendHorizonal, Trash2 } from 'lucide-react'
import useStore from '../../store/useStore'
import { sendQuestion } from '../../api/client'

export default function InputBar() {
  const [text, setText] = useState('')
  const [error, setError] = useState(null)
  const inputRef = useRef(null)

  const isLoading = useStore((s) => s.isLoading)
  const pendingInput = useStore((s) => s.pendingInput)
  const setPendingInput = useStore((s) => s.setPendingInput)
  const addMessage = useStore((s) => s.addMessage)
  const setLoading = useStore((s) => s.setLoading)
  const clearChat = useStore((s) => s.clearChat)

  useEffect(() => {
    if (pendingInput) {
      setText(pendingInput)
      setPendingInput('')
      inputRef.current?.focus()
    }
  }, [pendingInput, setPendingInput])

  async function handleSend() {
    const q = text.trim()
    if (!q || isLoading) return
    setError(null)
    setText('')

    addMessage({
      id: crypto.randomUUID(),
      role: 'user',
      content: q,
      timestamp: new Date().toISOString(),
    })

    setLoading(true)
    try {
      const data = await sendQuestion(q)
      addMessage({
        id: data.query_id,
        role: 'agent',
        content: data.answer,
        source: data.source,
        timestamp: data.timestamp,
      })
    } catch (err) {
      const status = err?.response?.status
      if (status === 429) {
        setError("You're sending messages too quickly. Please wait a moment.")
      } else {
        setError('Could not reach the server. Please try again.')
      }
    } finally {
      setLoading(false)
    }
  }

  function handleKeyDown(e) {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  return (
    <div className="shrink-0 px-6 pb-6 pt-3">
      {error && (
        <div className="mb-2 px-4 py-2 bg-red-900/50 border border-red-800 rounded-lg text-red-300 text-sm">
          {error}
        </div>
      )}
      <div className="flex items-end gap-2 bg-gray-900 border border-gray-700 rounded-2xl p-2 focus-within:border-blue-600 transition-colors">
        <textarea
          ref={inputRef}
          value={text}
          onChange={(e) => setText(e.target.value)}
          onKeyDown={handleKeyDown}
          disabled={isLoading}
          placeholder="Ask OmniMind anything…"
          rows={1}
          className="flex-1 bg-transparent text-gray-100 placeholder-gray-500 text-sm resize-none outline-none px-2 py-1.5 max-h-36 overflow-y-auto disabled:opacity-50"
          style={{ fieldSizing: 'content' }}
        />
        <div className="flex items-center gap-1 pb-0.5">
          <button
            onClick={clearChat}
            className="p-2 text-gray-500 hover:text-gray-300 rounded-xl transition-colors"
            title="Clear chat"
          >
            <Trash2 className="w-4 h-4" />
          </button>
          <button
            onClick={handleSend}
            disabled={!text.trim() || isLoading}
            className="p-2 bg-blue-600 hover:bg-blue-500 disabled:opacity-40 disabled:cursor-not-allowed text-white rounded-xl transition-colors"
          >
            <SendHorizonal className="w-4 h-4" />
          </button>
        </div>
      </div>
      <p className="text-xs text-gray-600 text-center mt-2">
        Press Enter to send · Shift+Enter for new line
      </p>
    </div>
  )
}

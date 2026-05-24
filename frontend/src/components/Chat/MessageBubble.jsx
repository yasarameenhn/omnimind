import ReactMarkdown from 'react-markdown'
import { Brain, User } from 'lucide-react'

const SOURCE_STYLES = {
  'Policy Documents': 'bg-purple-900/60 text-purple-300 border-purple-800',
  'Database':         'bg-blue-900/60   text-blue-300   border-blue-800',
  'Web Search':       'bg-orange-900/60 text-orange-300 border-orange-800',
  'Wikipedia':        'bg-green-900/60  text-green-300  border-green-800',
  'Research Papers':  'bg-red-900/60    text-red-300    border-red-800',
}

const mdComponents = {
  p:      ({ children }) => <p className="mb-1 last:mb-0">{children}</p>,
  strong: ({ children }) => <strong className="font-semibold text-white">{children}</strong>,
  em:     ({ children }) => <em className="italic">{children}</em>,
  ul:     ({ children }) => <ul className="list-disc pl-4 mb-1 space-y-0.5">{children}</ul>,
  ol:     ({ children }) => <ol className="list-decimal pl-4 mb-1 space-y-0.5">{children}</ol>,
  li:     ({ children }) => <li className="leading-snug">{children}</li>,
  code:   ({ children }) => <code className="bg-gray-700 px-1 py-0.5 rounded text-xs font-mono">{children}</code>,
  h1:     ({ children }) => <h1 className="font-bold text-base mb-1">{children}</h1>,
  h2:     ({ children }) => <h2 className="font-semibold text-sm mb-1">{children}</h2>,
  h3:     ({ children }) => <h3 className="font-semibold text-sm mb-0.5">{children}</h3>,
}

export default function MessageBubble({ message }) {
  const isUser = message.role === 'user'

  return (
    <div className={`flex gap-3 ${isUser ? 'flex-row-reverse' : 'flex-row'}`}>
      <div
        className={`w-8 h-8 rounded-full shrink-0 flex items-center justify-center ${
          isUser ? 'bg-blue-600' : 'bg-gray-700'
        }`}
      >
        {isUser ? (
          <User className="w-4 h-4 text-white" />
        ) : (
          <Brain className="w-4 h-4 text-blue-400" />
        )}
      </div>

      <div className={`flex flex-col gap-1.5 max-w-[75%] ${isUser ? 'items-end' : 'items-start'}`}>
        {message.source && !isUser && (
          <span
            className={`text-xs px-2 py-0.5 rounded-full border font-medium ${
              SOURCE_STYLES[message.source] ?? 'bg-gray-800 text-gray-400 border-gray-700'
            }`}
          >
            {message.source}
          </span>
        )}

        <div
          className={`px-4 py-3 rounded-2xl text-sm leading-relaxed ${
            isUser
              ? 'bg-blue-600 text-white rounded-tr-sm'
              : 'bg-gray-800 text-gray-100 rounded-tl-sm'
          }`}
        >
          {isUser ? (
            message.content
          ) : (
            <ReactMarkdown components={mdComponents}>
              {message.content}
            </ReactMarkdown>
          )}
        </div>

        <span className="text-xs text-gray-600">
          {new Date(message.timestamp).toLocaleTimeString([], {
            hour: '2-digit',
            minute: '2-digit',
          })}
        </span>
      </div>
    </div>
  )
}

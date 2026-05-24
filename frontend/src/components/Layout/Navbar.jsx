import { Brain } from 'lucide-react'

export default function Navbar() {
  return (
    <nav className="h-14 bg-gray-900 border-b border-gray-800 flex items-center px-6 shrink-0">
      <div className="flex items-center gap-2">
        <Brain className="text-blue-400 w-6 h-6" />
        <span className="text-white font-semibold text-lg tracking-tight">OmniMind</span>
      </div>
    </nav>
  )
}

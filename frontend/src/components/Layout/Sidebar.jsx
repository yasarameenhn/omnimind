import { FileText, Database, Globe, BookOpen, FlaskConical } from 'lucide-react'

const TOOLS = [
  {
    label: 'Policy Documents',
    icon: FileText,
    color: 'text-purple-400',
    dot: 'bg-purple-500',
    hint: 'Insurance coverage, claims, premiums',
  },
  {
    label: 'Database',
    icon: Database,
    color: 'text-blue-400',
    dot: 'bg-blue-500',
    hint: 'Users, music store records',
  },
  {
    label: 'Web Search',
    icon: Globe,
    color: 'text-orange-400',
    dot: 'bg-orange-500',
    hint: 'Current news & events',
  },
  {
    label: 'Wikipedia',
    icon: BookOpen,
    color: 'text-green-400',
    dot: 'bg-green-500',
    hint: 'Definitions & concepts',
  },
  {
    label: 'Research Papers',
    icon: FlaskConical,
    color: 'text-red-400',
    dot: 'bg-red-500',
    hint: 'Academic & scientific papers',
  },
]

export default function Sidebar() {
  return (
    <aside className="w-52 shrink-0 bg-gray-900 border-r border-gray-800 flex flex-col py-4 px-3">
      <p className="text-xs font-semibold text-gray-500 uppercase tracking-widest px-1 mb-3">
        Active Tools
      </p>
      <div className="flex flex-col gap-1">
        {TOOLS.map(({ label, icon: Icon, color, hint }) => (
          <div
            key={label}
            className="flex items-start gap-2.5 px-2 py-2.5 rounded-lg"
          >
            <Icon className={`w-4 h-4 shrink-0 mt-0.5 ${color}`} />
            <div>
              <p className="text-sm font-medium text-gray-200">{label}</p>
              <p className="text-xs text-gray-500 leading-snug">{hint}</p>
            </div>
          </div>
        ))}
      </div>
      <div className="mt-auto pt-4 border-t border-gray-800 px-1">
        <p className="text-xs text-gray-600 leading-relaxed">
          OmniMind automatically picks the right tool based on your question.
        </p>
      </div>
    </aside>
  )
}

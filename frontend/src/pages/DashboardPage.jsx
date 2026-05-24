import Navbar from '../components/Layout/Navbar'

export default function DashboardPage() {
  return (
    <div className="h-screen bg-[#0a0a0f] flex flex-col overflow-hidden">
      <Navbar />
      <div className="flex-1 flex items-center justify-center text-gray-500">
        Dashboard coming in Phase 4…
      </div>
    </div>
  )
}

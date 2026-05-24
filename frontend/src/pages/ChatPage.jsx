import Navbar from '../components/Layout/Navbar'
import Sidebar from '../components/Layout/Sidebar'
import ChatWindow from '../components/Chat/ChatWindow'
import InputBar from '../components/Chat/InputBar'

export default function ChatPage() {
  return (
    <div className="h-screen bg-[#0a0a0f] flex flex-col overflow-hidden">
      <Navbar />
      <div className="flex flex-1 overflow-hidden">
        <Sidebar />
        <main className="flex-1 flex flex-col overflow-hidden">
          <ChatWindow />
          <InputBar />
        </main>
      </div>
    </div>
  )
}

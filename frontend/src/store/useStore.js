import { create } from 'zustand'

const useStore = create((set) => ({
  messages: [],
  isLoading: false,
  pendingInput: '',
  history: [],
  tools: [],
  users: [],
  dashboardLoading: false,

  addMessage: (msg) =>
    set((state) => ({ messages: [...state.messages, msg] })),

  setLoading: (val) => set({ isLoading: val }),

  setPendingInput: (val) => set({ pendingInput: val }),

  clearChat: () => set({ messages: [] }),

  setHistory: (history) => set({ history }),

  setTools: (tools) => set({ tools }),

  setUsers: (users) => set({ users }),

  setDashboardLoading: (val) => set({ dashboardLoading: val }),
}))

export default useStore

import axios from 'axios'

const BASE = '/api'

const http = axios.create({ baseURL: BASE })

export async function sendQuestion(question) {
  const res = await http.post('/chat', { question })
  return res.data
}

export async function fetchHistory() {
  const res = await http.get('/history')
  return res.data
}

export async function fetchTools() {
  const res = await http.get('/tools')
  return res.data
}

export async function fetchUsers(status = null) {
  const params = status ? { status } : {}
  const res = await http.get('/db/users', { params })
  return res.data
}

export async function fetchTables() {
  const res = await http.get('/db/tables')
  return res.data
}

import http from '@/plugins/http'

export const login = async (data) => {
  const res = await http.post('/auth/login', data)
  return res.data
}

export const register = async (data) => {
  const res = await http.post('/auth/register', data)
  return res.data
}

import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 15000
})

let pending = 0

api.interceptors.request.use((config) => {
  pending++
  window.dispatchEvent(new Event('http:start'))
  const token = localStorage.getItem('token')
  if (token) {
    config.headers = config.headers || {}
    config.headers.Authorization = token
  }
  return config
})

api.interceptors.response.use(
  (resp) => {
    pending = Math.max(0, pending - 1)
    if (pending === 0) window.dispatchEvent(new Event('http:end'))
    return resp
  },
  (error) => {
    pending = Math.max(0, pending - 1)
    if (pending === 0) window.dispatchEvent(new Event('http:end'))
    return Promise.reject(error)
  }
)

export default api

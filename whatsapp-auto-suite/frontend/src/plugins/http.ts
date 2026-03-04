import axios from 'axios'
import { ElMessage } from 'element-plus'

const isFileProtocol = typeof window !== 'undefined' && window.location.protocol === 'file:'
const baseURL = isFileProtocol ? 'http://127.0.0.1:5001/api' : '/api'

const http = axios.create({
  baseURL,
  timeout: 15000
})

let pending = 0

http.interceptors.request.use((config) => {
  pending++
  window.dispatchEvent(new Event('http:start'))
  const token = localStorage.getItem('token')
  if (token) {
    config.headers = config.headers || {}
    config.headers.Authorization = token
  }
  return config
})

http.interceptors.response.use(
  (resp) => {
    pending = Math.max(0, pending - 1)
    if (pending === 0) window.dispatchEvent(new Event('http:end'))
    return resp
  },
  (error) => {
    const msg = error?.response?.data?.error || error.message || '请求失败'
    ElMessage.error(msg)
    pending = Math.max(0, pending - 1)
    if (pending === 0) window.dispatchEvent(new Event('http:end'))
    return Promise.reject(error)
  }
)

export default http

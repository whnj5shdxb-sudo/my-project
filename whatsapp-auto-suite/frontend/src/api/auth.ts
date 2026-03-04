import http from '@/plugins/http'

export const login = async (data) => {
  const res = await http.post('/auth/login', data)
  return res.data
}

export const emailLogin = async (data) => {
  const res = await http.post('/auth/email-login', data)
  return res.data
}

export const requestEmailCode = async (data) => {
  const res = await http.post('/auth/request-email-code', data)
  return res.data
}

export const requestPasswordReset = async (data) => {
  const res = await http.post('/auth/request-password-reset', data)
  return res.data
}

export const resetPassword = async (data) => {
  const res = await http.post('/auth/reset-password', data)
  return res.data
}

export const activateLicense = async (data) => {
  const res = await http.post('/auth/license/activate', data)
  return res.data
}

export const getLicenseStatus = async () => {
  const res = await http.get('/auth/license/status')
  return res.data
}

export const getAppStatus = async () => {
  const res = await http.get('/auth/status')
  return res.data
}

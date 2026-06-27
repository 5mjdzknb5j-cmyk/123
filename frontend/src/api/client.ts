import axios from 'axios'
import router from '@/router'

const client = axios.create({
  baseURL: import.meta.env.VITE_API_BASE || '',
  timeout: 15000,
})

const publicAuthPaths = ['/api/auth/sms/send', '/api/auth/sms/verify', '/api/auth/email/send', '/api/auth/email/verify', '/api/auth/google', '/api/auth/apple']

client.interceptors.request.use((config) => {
  const adminToken = localStorage.getItem('admin_token')
  const userToken = localStorage.getItem('user_token')
  const url = config.url || ''

  if (adminToken && (url.startsWith('/api/admin') || url.startsWith('/api/upload'))) {
    config.headers.Authorization = `Bearer ${adminToken}`
  } else if (
    userToken
    && ((url.startsWith('/api/auth') && !publicAuthPaths.includes(url)) || url.startsWith('/api/upload'))
  ) {
    config.headers.Authorization = `Bearer ${userToken}`
  }
  return config
})

client.interceptors.response.use(
  (res) => res,
  (error) => {
    if (error.response?.status === 401) {
      if (window.location.pathname.startsWith('/admin')) {
        localStorage.removeItem('admin_token')
        router.push({ name: 'admin-login' })
      } else if (window.location.pathname.startsWith('/my')) {
        localStorage.removeItem('user_token')
      }
    }
    return Promise.reject(error)
  },
)

export default client

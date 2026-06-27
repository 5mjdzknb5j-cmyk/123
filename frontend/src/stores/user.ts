import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { userAuthApi } from '@/api/userAuth'

export interface UserProfile {
  id: number
  phone: string
  name: string
  email: string | null
  wechat: string | null
  avatar_url: string | null
  suburb: string | null
  address: string | null
  default_note: string | null
  default_placement_image: string | null
  total_orders: number
  total_spent: number
}

export const useUserStore = defineStore('user', () => {
  const token = ref(localStorage.getItem('user_token') || '')
  const userInfo = ref<UserProfile | null>(null)
  const isLoggedIn = computed(() => !!token.value)

  function setSession(t: string, user: UserProfile) {
    token.value = t
    userInfo.value = user
    localStorage.setItem('user_token', t)
  }

  function clearSession() {
    token.value = ''
    userInfo.value = null
    localStorage.removeItem('user_token')
  }

  async function sendSmsCode(phone: string) {
    return userAuthApi.sendSms(phone)
  }

  async function verifySmsCode(phone: string, code: string) {
    const res = await userAuthApi.verifySms(phone, code)
    if (res.ok && res.data) {
      setSession(res.data.token, res.data.user)
    }
    return res
  }

  async function sendEmailCode(email: string) {
    return userAuthApi.sendEmailCode(email)
  }

  async function verifyEmailCode(email: string, code: string) {
    const res = await userAuthApi.verifyEmailCode(email, code)
    if (res.ok && res.data) {
      setSession(res.data.token, res.data.user)
    }
    return res
  }

  async function googleLogin(idToken: string) {
    const res = await userAuthApi.googleLogin(idToken)
    if (res.ok && res.data) {
      setSession(res.data.token, res.data.user)
    }
    return res
  }

  async function appleLogin(idToken: string, authCode?: string) {
    const res = await userAuthApi.appleLogin(idToken, authCode)
    if (res.ok && res.data) {
      setSession(res.data.token, res.data.user)
    }
    return res
  }

  async function fetchProfile() {
    if (!token.value) return
    try {
      const res = await userAuthApi.getProfile()
      if (res.ok) userInfo.value = res.data
    } catch {
      clearSession()
    }
  }

  function logout() {
    clearSession()
  }

  return {
    token, userInfo, isLoggedIn,
    sendSmsCode, verifySmsCode,
    sendEmailCode, verifyEmailCode,
    googleLogin, appleLogin,
    fetchProfile, logout, setSession, clearSession,
  }
})

import { defineStore } from 'pinia'
import { computed, ref } from 'vue'
import { adminApi } from '@/api/admin'
import router from '@/router'

export const useAuthStore = defineStore('auth', () => {
  const token = ref(localStorage.getItem('admin_token') || '')
  const username = ref(localStorage.getItem('admin_username') || '')
  const role = ref(localStorage.getItem('admin_role') || '')
  const isReadonly = computed(() => role.value === 'viewer')

  async function login(user: string, password: string) {
    const res = await adminApi.login(user, password)
    if (res.ok && res.data) {
      token.value = res.data.token
      username.value = res.data.username
      role.value = res.data.role
      localStorage.setItem('admin_token', res.data.token)
      localStorage.setItem('admin_username', res.data.username)
      localStorage.setItem('admin_role', res.data.role)
      return true
    }
    return false
  }

  function logout() {
    token.value = ''
    username.value = ''
    role.value = ''
    localStorage.removeItem('admin_token')
    localStorage.removeItem('admin_username')
    localStorage.removeItem('admin_role')
    router.push({ name: 'admin-login' })
  }

  return { token, username, role, isReadonly, login, logout }
})

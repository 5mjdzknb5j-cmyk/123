<!-- [future-use] Driver login — reserved for driver mobile app -->
<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import client from '@/api/client'

const router = useRouter()
const phone = ref('')
const password = ref('')
const error = ref('')
const loading = ref(false)

async function login() {
  if (!phone.value || !password.value) {
    error.value = '请输入手机号和密码'
    return
  }
  loading.value = true
  error.value = ''
  try {
    const res = await client.post('/api/driver/login', {
      phone: phone.value,
      password: password.value,
    })
    if (res.data.ok) {
      localStorage.setItem('driver_token', res.data.data.token)
      localStorage.setItem('driver_name', res.data.data.driver.name)
      router.push('/driver/tasks')
    } else {
      error.value = res.data.msg || '登录失败'
    }
  } catch {
    error.value = '网络错误'
  }
  loading.value = false
}
</script>

<template>
  <div class="driver-login">
    <div class="login-card">
      <h2>配送员登录</h2>
      <p class="subtitle">饭师傅 · 配送端</p>
      <input v-model="phone" placeholder="手机号" type="tel" @keyup.enter="login" />
      <input v-model="password" placeholder="密码" type="password" @keyup.enter="login" />
      <div v-if="error" class="error">{{ error }}</div>
      <button :disabled="loading" @click="login">{{ loading ? '登录中...' : '登录' }}</button>
    </div>
  </div>
</template>

<style scoped>
.driver-login {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--gray-50);
  padding: 20px;
}
.login-card {
  background: #fff;
  border-radius: var(--radius-lg);
  padding: 40px 32px;
  width: 100%;
  max-width: 380px;
  text-align: center;
  box-shadow: var(--shadow-md);
}
h2 {
  font-size: 22px;
  margin-bottom: 4px;
}
.subtitle {
  font-size: 13px;
  color: var(--gray-400);
  margin-bottom: 28px;
}
input {
  width: 100%;
  padding: 14px 16px;
  border: 1.5px solid var(--gray-200);
  border-radius: var(--radius-sm);
  font-size: 15px;
  margin-bottom: 12px;
  display: block;
  box-sizing: border-box;
}
.error {
  color: #dc2626;
  font-size: 13px;
  margin-bottom: 12px;
}
button {
  width: 100%;
  padding: 14px;
  background: var(--primary);
  color: #fff;
  border: none;
  border-radius: var(--radius-sm);
  font-size: 15px;
  font-weight: 600;
  cursor: pointer;
}
button:disabled {
  opacity: 0.5;
}
</style>

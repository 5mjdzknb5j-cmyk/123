<script setup lang="ts">
import { ref } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { useRouter } from 'vue-router'
import { showCenteredToast } from '@/utils/feedback'

const authStore = useAuthStore()
const router = useRouter()
const username = ref('')
const password = ref('')
const loading = ref(false)

async function handleLogin() {
  if (!username.value.trim() || !password.value.trim()) {
    showCenteredToast('请输入账号和密码', 'warning')
    return
  }
  loading.value = true
  const ok = await authStore.login(username.value, password.value)
  loading.value = false
  if (ok) {
    showCenteredToast('登录成功', 'success')
    router.push('/admin/dashboard')
  } else {
    showCenteredToast('账号或密码错误', 'error')
  }
}
</script>

<template>
  <div class="login-page">
    <div class="login-glow login-glow-blue"></div>
    <div class="login-glow login-glow-warm"></div>
    <div class="login-card">
      <div class="login-brand">
        <img src="/static/logo-chef.png" alt="饭师傅" />
      </div>
      <h2>饭师傅后台</h2>
      <p>确认订单、配送、备餐和收款</p>
      <el-form @submit.prevent="handleLogin">
        <el-form-item>
          <el-input v-model="username" placeholder="用户名" prefix-icon="User" size="large" />
        </el-form-item>
        <el-form-item>
          <el-input v-model="password" type="password" placeholder="密码" prefix-icon="Lock" size="large" show-password />
        </el-form-item>
        <el-button type="primary" size="large" :loading="loading" @click="handleLogin" class="login-btn">登录</el-button>
      </el-form>
    </div>
  </div>
</template>

<style scoped>
.login-page {
  height: 100vh;
  min-height: 620px;
  display: flex;
  align-items: center;
  justify-content: center;
  background:
    radial-gradient(circle at 22% 16%, rgba(37, 99, 235, 0.08), transparent 30%),
    linear-gradient(180deg, #fafbfc 0%, #f6f7f9 100%);
  padding: 22px;
  position: relative;
  overflow: hidden;
}

.login-page::before {
  content: '';
  position: absolute;
  inset: 0;
  background: linear-gradient(180deg, rgba(255, 255, 255, 0.5), transparent 42%);
  pointer-events: none;
}

.login-glow {
  position: absolute;
  width: 280px;
  height: 280px;
  border-radius: 999px;
  filter: blur(42px);
  opacity: 0.22;
  animation: loginGlowFloat 10s ease-in-out infinite alternate;
  pointer-events: none;
}

.login-glow-blue {
  left: max(24px, 12vw);
  top: 10vh;
  background: rgba(0, 113, 227, 0.18);
}

.login-glow-warm {
  right: max(12px, 10vw);
  bottom: 12vh;
  background: rgba(100, 116, 139, 0.11);
  animation-delay: -2s;
}

.login-card {
  position: relative;
  z-index: 1;
  background: rgba(255, 255, 255, 0.94);
  backdrop-filter: saturate(140%) blur(20px);
  -webkit-backdrop-filter: saturate(140%) blur(20px);
  border-radius: 22px;
  padding: 34px 34px 32px;
  width: min(420px, 100%);
  border: 1px solid rgba(15, 23, 42, 0.08);
  box-shadow: 0 16px 60px rgba(16, 24, 40, 0.10);
  animation: adminLoginIn var(--motion) var(--ease-spring) both;
  will-change: transform, opacity;
}

.login-brand {
  width: 124px;
  height: 124px;
  margin: 0 auto 22px;
  background: linear-gradient(180deg, #fff 0%, #fbfbfb 100%);
  border: 1px solid rgba(15, 23, 42, 0.07);
  border-radius: 26px;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 1px 2px rgba(16, 24, 40, 0.05);
  overflow: hidden;
}

.login-brand img {
  width: 110px;
  height: 110px;
  object-fit: contain;
  display: block;
}

.login-card h2 {
  text-align: center;
  margin: 0 0 8px;
  font-size: 26px;
  font-weight: 760;
  color: var(--text);
  letter-spacing: 0;
}

.login-card > p {
  text-align: center;
  color: var(--text-secondary);
  font-size: 14px;
  margin: 0 0 30px;
}

.login-btn {
  width: 100%;
  border-radius: 16px !important;
  height: 48px;
  font-size: 15px;
  font-weight: 700;
  background: #2563eb !important;
  border-color: #2563eb !important;
  transition: transform var(--motion-fast), box-shadow var(--motion-fast), background var(--motion-fast);
}

.login-btn:hover {
  background: #1d4ed8 !important;
  border-color: #1d4ed8 !important;
  transform: translateY(-1px);
  box-shadow: 0 8px 20px rgba(37, 99, 235, 0.18);
}

.login-btn:active {
  transform: translateY(0) scale(0.99);
}

@keyframes adminLoginIn {
  from {
    opacity: 0;
    transform: translate3d(0, 10px, 0) scale(0.985);
  }
  to {
    opacity: 1;
    transform: translate3d(0, 0, 0) scale(1);
  }
}

@keyframes loginGlowFloat {
  from { transform: translate3d(0, 0, 0) scale(1); }
  to { transform: translate3d(14px, -12px, 0) scale(1.06); }
}

@media (max-width: 520px) {
  .login-page {
    min-height: 100vh;
    align-items: flex-start;
    padding-top: 54px;
  }

  .login-card {
    padding: 32px 22px 26px;
    border-radius: 26px;
  }

  .login-brand {
    width: 124px;
    height: 124px;
    border-radius: 28px;
  }

  .login-brand img {
    width: 112px;
    height: 112px;
  }
}
</style>

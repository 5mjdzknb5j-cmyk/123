<script setup lang="ts">
import { computed, ref, onMounted } from 'vue'
import { useUserStore } from '@/stores/user'
import { publicApi } from '@/api/public'
import { usePublicModalMotion } from '@/composables/useGsapMotion'
import { useContactActions } from '@/composables/useContactActions'

const emit = defineEmits<{ close: []; success: [] }>()
const userStore = useUserStore()
const { showAppToast } = useContactActions()

const step = ref<'loading' | 'options' | 'sms' | 'email'>('email')
const enabledMethods = ref<string[]>(['email'])
const phone = ref('')
const emailAddr = ref('')
const code = ref('')
const sending = ref(false)
const verifying = ref(false)
const devLogging = ref(false)
const countdown = ref(0)
const errMsg = ref('')
const allowDevLogin = ref(import.meta.env.DEV)
const modalOverlayRef = ref<HTMLElement | null>(null)
const loginCardRef = ref<HTMLElement | null>(null)
let timer: ReturnType<typeof setInterval> | null = null
const showDevLogin = computed(() => allowDevLogin.value || ['localhost', '127.0.0.1'].includes(window.location.hostname))

usePublicModalMotion(modalOverlayRef, loginCardRef, step)

onMounted(async () => {
  try {
    const res = await publicApi.getAuthConfig()
    if (res.ok) {
      enabledMethods.value = res.data.methods?.length ? res.data.methods : ['email']
      allowDevLogin.value = Boolean(res.data.allow_dev_login)
    }
  } catch { /* fallback */ }

  if (enabledMethods.value.length === 0) enabledMethods.value = ['email']

  if (enabledMethods.value.length === 1) {
    step.value = enabledMethods.value[0] as any
  } else {
    step.value = 'options'
  }
})

function startCountdown() {
  countdown.value = 60
  timer = setInterval(() => {
    countdown.value--
    if (countdown.value <= 0 && timer) { clearInterval(timer); timer = null }
  }, 1000)
}

function resetForm() { code.value = ''; errMsg.value = ''; countdown.value = 0; if (timer) { clearInterval(timer); timer = null } }

function goTo(mode: 'sms' | 'email') { resetForm(); step.value = mode }

function setError(message: string) {
  errMsg.value = message
  showAppToast(message, 'warning')
}

function completeLogin() {
  showAppToast('登录成功', 'success')
  emit('success')
  emit('close')
}

async function sendSmsCode() {
  if (!phone.value.trim()) { setError('请输入手机号'); return }
  sending.value = true; errMsg.value = ''
  try {
    const res = await userStore.sendSmsCode(phone.value.trim())
    if (res.ok) {
      startCountdown()
      showAppToast('验证码已发送', 'success')
    } else {
      setError(res.msg || '发送失败')
    }
  } catch {
    setError('发送失败，请检查网络后重试')
  } finally { sending.value = false }
}

async function sendEmailCodeFn() {
  if (!emailAddr.value.trim()) { setError('请输入邮箱'); return }
  sending.value = true; errMsg.value = ''
  try {
    const res = await userStore.sendEmailCode(emailAddr.value.trim())
    if (res.ok) {
      startCountdown()
      showAppToast('验证码已发送', 'success')
    } else {
      setError(res.msg || '发送失败')
    }
  } catch {
    setError('发送失败，请检查网络后重试')
  } finally { sending.value = false }
}

async function verifySms() {
  if (!code.value.trim()) { setError('请输入验证码'); return }
  verifying.value = true; errMsg.value = ''
  try {
    const res = await userStore.verifySmsCode(phone.value.trim(), code.value.trim())
    if (res.ok) completeLogin()
    else setError(res.msg || '验证码错误，请重新输入')
  } catch {
    setError('登录失败，请检查网络后重试')
  } finally { verifying.value = false }
}

async function verifyEmail() {
  if (!code.value.trim()) { setError('请输入验证码'); return }
  verifying.value = true; errMsg.value = ''
  try {
    const res = await userStore.verifyEmailCode(emailAddr.value.trim(), code.value.trim())
    if (res.ok) completeLogin()
    else setError(res.msg || '验证码错误，请重新输入')
  } catch {
    setError('登录失败，请检查网络后重试')
  } finally { verifying.value = false }
}

async function devLogin() {
  devLogging.value = true
  errMsg.value = ''
  try {
    const res = await userStore.verifyEmailCode('test@fanshifu.com', '000000')
    if (res.ok) completeLogin()
    else setError(res.msg || '体验登录失败')
  } catch {
    setError('体验登录失败，请确认后端已启动')
  } finally {
    devLogging.value = false
  }
}

function has(m: string) { return enabledMethods.value.includes(m) }
</script>

<template>
  <div ref="modalOverlayRef" class="modal-overlay" @click.self="emit('close')">
    <div ref="loginCardRef" class="login-card">
      <button class="close-btn" type="button" @click="emit('close')"><i class="fas fa-times" /></button>

      <div class="login-header">
        <div class="login-icon"><i class="fas fa-utensils"></i></div>
        <h3>登录饭师傅</h3>
        <p>登录后即可下单、管理订阅和配送</p>
      </div>

      <button v-if="showDevLogin" class="dev-login-btn" :disabled="devLogging" @click="devLogin">
        <i class="fas fa-bolt"></i>
        <span>{{ devLogging ? '正在登录...' : '本地体验登录（免验证码）' }}</span>
      </button>
      <div v-if="errMsg && step === 'options'" class="form-err global-err"><i class="fas fa-exclamation-circle" /> {{ errMsg }}</div>

      <!-- Loading -->
      <div v-if="step === 'loading'" class="login-loading">
        <i class="fas fa-spinner fa-spin" />
      </div>

      <!-- Options -->
      <div v-else-if="step === 'options'" class="login-methods">
        <button v-if="has('email')" class="method-btn email-btn" @click="goTo('email')">
          <div class="method-icon"><i class="fas fa-envelope"></i></div>
          <div class="method-info"><div class="method-name">邮箱验证码登录</div><div class="method-desc">输入邮箱，收验证码</div></div>
          <i class="fas fa-chevron-right"></i>
        </button>
        <button v-if="has('sms')" class="method-btn sms-btn" @click="goTo('sms')">
          <div class="method-icon"><i class="fas fa-mobile-alt"></i></div>
          <div class="method-info"><div class="method-name">手机号登录</div><div class="method-desc">澳洲或中国手机号</div></div>
          <i class="fas fa-chevron-right"></i>
        </button>
      </div>

      <!-- SMS form -->
      <div v-else-if="step === 'sms'" class="login-form">
        <button v-if="enabledMethods.length > 1" class="back-link" type="button" @click="step = 'options'"><i class="fas fa-arrow-left" /> 其他方式</button>
        <div class="form-row">
          <label>手机号</label>
          <div class="input-with-btn">
            <input v-model="phone" type="tel" inputmode="numeric" placeholder="04xx xxx xxx 或 +86 ..." @keyup.enter="sendSmsCode" />
            <button :disabled="countdown > 0 || sending" @click="sendSmsCode">{{ countdown > 0 ? `${countdown}s` : '发送' }}</button>
          </div>
        </div>
        <div class="form-row">
          <label>验证码</label>
          <input v-model="code" type="text" maxlength="6" inputmode="numeric" placeholder="6 位验证码" @keyup.enter="verifySms" />
        </div>
        <div v-if="errMsg" class="form-err"><i class="fas fa-exclamation-circle" /> {{ errMsg }}</div>
        <button class="submit-btn" :disabled="verifying" @click="verifySms">{{ verifying ? '验证中...' : '登录' }}</button>
      </div>

      <!-- Email form -->
      <div v-else-if="step === 'email'" class="login-form">
        <button v-if="enabledMethods.length > 1" class="back-link" type="button" @click="step = 'options'"><i class="fas fa-arrow-left" /> 其他方式</button>
        <div class="form-row">
          <label>邮箱地址</label>
          <div class="input-with-btn">
            <input v-model="emailAddr" type="email" placeholder="your@email.com" @keyup.enter="sendEmailCodeFn" />
            <button :disabled="countdown > 0 || sending" @click="sendEmailCodeFn">{{ countdown > 0 ? `${countdown}s` : '发送' }}</button>
          </div>
        </div>
        <div class="form-row">
          <label>验证码</label>
          <input v-model="code" type="text" maxlength="6" inputmode="numeric" placeholder="6 位验证码" @keyup.enter="verifyEmail" />
        </div>
        <div v-if="errMsg" class="form-err"><i class="fas fa-exclamation-circle" /> {{ errMsg }}</div>
        <button class="submit-btn" :disabled="verifying" @click="verifyEmail">{{ verifying ? '验证中...' : '登录' }}</button>
      </div>

      <p class="login-footer">登录即表示同意我们的服务条款与隐私政策</p>
    </div>
  </div>
</template>

<style scoped>
.modal-overlay {
  position: fixed; inset: 0; background: rgba(0,0,0,0.45);
  display: flex; align-items: center; justify-content: center;
  z-index: 2100; backdrop-filter: blur(6px);
}
.login-card {
  background: rgba(255,255,255,0.94); border-radius: 22px;
  padding: 32px 28px; width: 92%; max-width: 420px;
  position: relative;
  border: 1px solid var(--line);
  box-shadow: var(--shadow-lg);
  transform-origin: center bottom;
  will-change: transform, opacity;
  backdrop-filter: saturate(180%) blur(20px);
  -webkit-backdrop-filter: saturate(180%) blur(20px);
}
.close-btn {
  position: absolute; top: 14px; right: 14px;
  width: 32px; height: 32px; border-radius: 50%;
  background: var(--gray-100, #F5F5F7); border: none;
  font-size: 16px; cursor: pointer; color: var(--gray-500);
  display: flex; align-items: center; justify-content: center;
  transition: transform var(--motion-fast) var(--ease-out), background var(--motion-fast);
}
.close-btn:active { transform: scale(0.94); }

.login-header { text-align: center; margin-bottom: 24px; }
.login-icon {
  width: 52px; height: 52px; border-radius: var(--r-md); margin: 0 auto 14px;
  background: var(--brand-tint); color: var(--brand);
  display: flex; align-items: center; justify-content: center; font-size: 24px;
}
.login-header h3 { font-size: 22px; font-weight: 700; margin: 0 0 6px; letter-spacing: 0; }
.login-header p { font-size: 14px; color: var(--text-secondary); margin: 0; }

.login-loading { text-align: center; padding: 40px; font-size: 24px; color: var(--gray-300); }

.dev-login-btn {
  width: 100%;
  min-height: 52px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  margin: -4px 0 18px;
  border-radius: var(--r-full);
  background: linear-gradient(135deg, #2586ff, #106ee8);
  color: #fff;
  font-size: 15px;
  font-weight: 850;
  box-shadow: 0 12px 24px rgba(22,119,255,0.18);
  transition: transform var(--motion-fast), box-shadow var(--motion-fast), opacity var(--motion-fast);
}
.dev-login-btn:hover:not(:disabled) { transform: translateY(-1px); box-shadow: 0 16px 32px rgba(22,119,255,0.22); }
.dev-login-btn:active:not(:disabled) { transform: translateY(0) scale(0.985); }
.dev-login-btn:disabled { opacity: 0.58; cursor: not-allowed; }

.login-methods { display: flex; flex-direction: column; gap: 10px; }
.method-btn {
  display: flex; align-items: center; gap: 14px;
  padding: 16px 18px; border: 1px solid var(--gray-200, #E5E5EA);
  border-radius: var(--r-md); background: #fff; cursor: pointer;
  transition: background var(--motion-fast), border-color var(--motion-fast), transform var(--motion-fast); text-align: left;
}
.method-btn:hover { border-color: var(--brand-light, #58a6ff); background: var(--brand-tint, #eef7ff); transform: translateY(-1px); }
.method-btn:active { transform: translateY(0) scale(0.99); }
.method-icon {
  width: 40px; height: 40px; border-radius: 10px;
  display: flex; align-items: center; justify-content: center;
  font-size: 18px; flex-shrink: 0;
}
.email-btn .method-icon { background: var(--brand-tint); color: var(--brand); }
.sms-btn .method-icon { background: var(--c-kitchen-bg); color: var(--c-kitchen); }
.method-info { flex: 1; }
.method-name { font-weight: 600; font-size: 15px; }
.method-desc { font-size: 12px; color: var(--text-secondary); }
.method-btn > .fa-chevron-right { font-size: 12px; color: var(--gray-400); }

.login-form { }
.back-link {
  background: none; border: none; font-size: 13px;
  color: var(--text-secondary); cursor: pointer; padding: 0;
  display: flex; align-items: center; gap: 6px; margin-bottom: 18px;
}
.back-link:hover { color: var(--brand); }

.form-row { margin-bottom: 14px; }
.form-row label { display: block; font-size: 13px; font-weight: 600; margin-bottom: 6px; }
.form-row input {
	  width: 100%; padding: 14px; border: 1px solid var(--gray-200, #E5E5EA);
	  border-radius: var(--r-md); font-size: 16px; font-family: inherit;
	  transition: border-color var(--motion-fast), box-shadow var(--motion-fast);
}
.form-row input:focus { outline: none; border-color: var(--brand); box-shadow: 0 0 0 3px rgba(10,132,255,0.12); }
.input-with-btn { display: flex; gap: 8px; }
.input-with-btn input { flex: 1; }
.input-with-btn button {
  padding: 14px 18px; white-space: nowrap; min-width: 72px;
  background: var(--text, #1D1D1F); color: #fff;
	  border: none; border-radius: var(--r-md);
  font-weight: 600; font-size: 14px; cursor: pointer;
  transition: transform var(--motion-fast) var(--ease-out);
}
.input-with-btn button:active:not(:disabled) { transform: scale(0.97); }
.input-with-btn button:disabled { opacity: 0.4; cursor: not-allowed; }

.form-err {
  padding: 10px 14px; background: rgba(255,59,48,0.08); color: #dc2626;
	  border-radius: var(--r-md); font-size: 13px; margin-bottom: 14px;
}
.global-err { margin-top: -6px; }

.submit-btn {
  width: 100%; padding: 16px; border: none;
  border-radius: var(--r-full, 999px); font-size: 16px; font-weight: 600;
  background: var(--brand, #0a84ff); color: #fff; cursor: pointer;
	  transition: background var(--motion-fast), transform var(--motion-fast), box-shadow var(--motion-fast);
}
.submit-btn:hover:not(:disabled) { background: var(--brand-dark, #0066d6); transform: translateY(-1px); box-shadow: var(--shadow-sm); }
.submit-btn:active:not(:disabled) { transform: translateY(0) scale(0.985); }
.submit-btn:disabled { opacity: 0.5; cursor: not-allowed; }

.login-footer { font-size: 11px; color: var(--gray-400); text-align: center; margin: 20px 0 0; }

@media (max-width: 640px) {
  .modal-overlay {
    align-items: flex-end;
    backdrop-filter: blur(3px);
    -webkit-backdrop-filter: blur(3px);
  }
  .login-card {
    width: 100%; max-width: 100%;
	    border-radius: 24px 24px 0 0;
    padding: 28px 20px calc(env(safe-area-inset-bottom, 0px) + 20px);
    backdrop-filter: saturate(150%) blur(12px);
    -webkit-backdrop-filter: saturate(150%) blur(12px);
  }
}

</style>

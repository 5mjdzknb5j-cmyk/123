<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { publicApi } from '@/api/public'

const route = useRoute()
const router = useRouter()

const orderNo = ref(route.query.order_no as string || '')
const order = ref<any>(null)
const loading = ref(true)
const paid = ref(false)

let pollTimer: ReturnType<typeof setInterval> | null = null

onMounted(async () => {
  if (!orderNo.value) {
    loading.value = false
    return
  }
  await pollOrderStatus()
})

onUnmounted(() => {
  if (pollTimer) clearInterval(pollTimer)
})

async function pollOrderStatus() {
  let attempts = 0
  const maxAttempts = 10

  async function check() {
    try {
      const res = await publicApi.getPaymentStatus(orderNo.value)
      if (res.ok && res.data) {
        order.value = res.data
        if (res.data.pay_status === 'paid') {
          paid.value = true
          if (pollTimer) clearInterval(pollTimer)
          loading.value = false
          return
        }
      }
    } catch { /* ignore */ }

    attempts++
    if (attempts >= maxAttempts) {
      loading.value = false
      if (pollTimer) clearInterval(pollTimer)
    }
  }

  await check()
  if (!paid.value) {
    pollTimer = setInterval(check, 2000)
    setTimeout(() => {
      loading.value = false
      if (pollTimer) clearInterval(pollTimer)
    }, maxAttempts * 2000)
  }
}
</script>

<template>
  <div class="payment-result-page">
    <div class="result-card">
      <template v-if="loading">
        <div class="loading-icon"><i class="fas fa-spinner fa-spin" /></div>
        <h2>确认支付中...</h2>
        <p>正在确认您的支付状态，请稍候</p>
      </template>

      <template v-else-if="paid">
        <div class="success-icon"><i class="fas fa-check-circle" /></div>
        <h2>支付成功！</h2>
        <p>订单号：<b>{{ orderNo }}</b></p>
        <p v-if="order">金额：${{ order.amount }}</p>
        <p v-if="order">套餐：{{ order.plan_name }}</p>
        <div class="success-note">
          订单信息已保存，可在“我的订单”查看配送进度。
        </div>
      </template>

      <template v-else>
        <div class="pending-icon"><i class="fas fa-clock" /></div>
        <h2>支付处理中</h2>
        <p>订单号：<b>{{ orderNo }}</b></p>
        <p>支付正在处理中，通常几秒内完成。您也可以稍后在订单查询中确认。</p>
      </template>

      <button class="btn-home" @click="router.push('/')">返回首页</button>
    </div>
  </div>
</template>

<style scoped>
.payment-result-page {
  min-height: 100vh; display: flex; align-items: center; justify-content: center;
  background: var(--gray-50); padding: 24px;
}
.result-card {
  background: #fff; border-radius: var(--r-lg); padding: 48px 40px; text-align: center;
  max-width: 480px; width: 100%; border: 1px solid var(--line); box-shadow: var(--shadow-lg);
}
.success-icon { font-size: 56px; color: var(--c-kitchen); margin-bottom: 16px; }
.loading-icon { font-size: 40px; color: var(--primary); margin-bottom: 16px; }
.pending-icon { font-size: 40px; color: #f59e0b; margin-bottom: 16px; }
.result-card h2 { font-size: 24px; margin-bottom: 12px; }
.result-card p { font-size: 15px; color: var(--gray-600); margin: 6px 0; }
.success-note {
  margin-top: 20px;
  padding: 14px 16px;
  border-radius: 14px;
  background: rgba(52, 199, 89, 0.10);
  color: #147a34;
  font-size: 14px;
  font-weight: 700;
}
.btn-home {
  margin-top: 24px; padding: 12px 32px; background: var(--primary); color: #fff;
  border: none; border-radius: 8px; font-size: 15px; font-weight: 600; cursor: pointer;
  transition: background var(--motion-fast), transform var(--motion-fast), box-shadow var(--motion-fast);
}
.btn-home:hover { background: var(--primary-hover); transform: translateY(-1px); box-shadow: var(--shadow-sm); }
</style>

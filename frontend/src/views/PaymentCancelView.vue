<script setup lang="ts">
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { paymentApi } from '@/api/payment'

const route = useRoute()
const router = useRouter()
const orderNo = ref(route.query.order_no as string || '')
const retrying = ref(false)

async function retryPayment() {
  if (!orderNo.value) return
  retrying.value = true
  const res = await paymentApi.createCheckoutSession(orderNo.value)
  retrying.value = false
  if (res.ok) {
    window.location.href = res.data.checkout_url
  }
}
</script>

<template>
  <div class="payment-result-page">
    <div class="result-card">
      <div class="cancel-icon"><i class="fas fa-times-circle" /></div>
      <h2>支付已取消</h2>
      <p v-if="orderNo">订单号：<b>{{ orderNo }}</b></p>
      <p>您已取消支付。订单已保存，您可以随时重新支付。</p>

      <div class="btn-group">
        <button v-if="orderNo" class="btn-retry" :disabled="retrying" @click="retryPayment">
          {{ retrying ? '跳转中...' : '重新支付' }}
        </button>
        <button class="btn-home" @click="router.push('/')">返回首页</button>
      </div>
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
.cancel-icon { font-size: 56px; color: #f59e0b; margin-bottom: 16px; }
.result-card h2 { font-size: 24px; margin-bottom: 12px; }
.result-card p { font-size: 15px; color: var(--gray-600); margin: 6px 0; }
.btn-group { display: flex; gap: 12px; justify-content: center; margin-top: 24px; }
.btn-retry {
  padding: 12px 28px; background: var(--primary); color: #fff;
  border: none; border-radius: 8px; font-size: 15px; font-weight: 600; cursor: pointer;
  transition: background var(--motion-fast), transform var(--motion-fast), box-shadow var(--motion-fast);
}
.btn-retry:hover { background: var(--primary-hover); transform: translateY(-1px); box-shadow: var(--shadow-sm); }
.btn-retry:disabled { opacity: 0.5; }
.btn-home {
  padding: 12px 28px; background: var(--gray-100); color: var(--gray-600);
  border: none; border-radius: 8px; font-size: 15px; cursor: pointer;
}
</style>

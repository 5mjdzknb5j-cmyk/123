<script setup lang="ts">
import { computed, nextTick, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { userAuthApi } from '@/api/userAuth'
import { useContactActions } from '@/composables/useContactActions'
import { smoothScrollToTarget } from '@/composables/useGsapMotion'
import CapsuleNav from '@/components/CapsuleNav.vue'
import SiteFooter from '@/components/SiteFooter.vue'

const benefits = ref<any>(null)
const loading = ref(true)
const checking = ref(false)
const redeemCode = ref('')
const redeemResult = ref<any>(null)
const { copyText, showAppToast } = useContactActions()
const router = useRouter()

const coupons = computed(() => (benefits.value?.coupons || []).filter((c: any) => c.status === 'available'))
const availableCoupons = computed(() => coupons.value)

onMounted(async () => {
  await fetchBenefits()
})

async function fetchBenefits() {
  loading.value = true
  try {
    const res = await userAuthApi.request('GET', '/api/auth/benefits')
    if (res.ok) benefits.value = res.data
  } finally {
    loading.value = false
  }
}

async function claimRedeem() {
  const code = redeemCode.value.trim().toUpperCase()
  if (!code) {
    redeemResult.value = { error: '请输入兑换码' }
    return
  }
  checking.value = true
  try {
    const res = await userAuthApi.claimCoupon(code)
    if (res.ok) {
      redeemResult.value = res.data
      redeemCode.value = ''
      showAppToast(res.msg || '已领取到我的券包', 'success')
      await fetchBenefits()
    } else {
      redeemResult.value = { error: res.msg || '兑换码不可用' }
    }
  } finally {
    checking.value = false
  }
}

async function copyCoupon(code: string) {
  const ok = await copyText(code)
  showAppToast(ok ? '兑换码已复制' : code, ok ? 'success' : 'warning')
}

function couponLabel(coupon: any) {
  if (coupon.type === 'full') return '全额抵扣'
  if (coupon.type === 'cash_paid' || coupon.type === 'cash_due') return '兑换码现金已收'
  return coupon.amount ? `$${Number(coupon.amount)} 抵扣` : '优惠券'
}

function resultLabel(result: any) {
  if (!result || result.error) return ''
  if (result.type === 'full') return '可全额抵扣'
  if (result.type === 'cash_paid' || result.type === 'cash_due') return '已确认收款兑换码'
  return result.amount ? `可抵扣 $${Number(result.amount)}` : '兑换码可用'
}

function goReservePlans() {
  router.push('/').then(() => {
    nextTick(() => {
      window.scrollTo({ top: 0, left: 0, behavior: 'auto' })
      requestAnimationFrame(() => smoothScrollToTarget('plans'))
      window.setTimeout(() => smoothScrollToTarget('plans', 0.32), 360)
      window.setTimeout(() => smoothScrollToTarget('plans', 0.32), 750)
    })
  })
}
</script>

<template>
  <div class="benefits-page">
    <CapsuleNav @order="$router.push('/')" @login="$router.push('/')" />
    <main class="page">
      <div class="container">
        <div class="page-header-row">
          <router-link to="/my/orders" class="back-home"><i class="fas fa-arrow-left" /> 返回我的订单</router-link>
          <span class="brand-mark">我的饭师傅</span>
        </div>

        <section class="benefit-hero">
          <div>
            <p>Coupons</p>
            <h1>我的券</h1>
            <span>兑换码可以先领取到券包，下单支付时再选择使用。</span>
          </div>
          <button type="button" class="reserve-link" @click="goReservePlans">去预约</button>
        </section>

        <section class="redeem-checker">
          <div class="checker-copy">
            <strong>领取兑换码</strong>
            <small>领取后会保存到你的券包，不会立刻消耗。真正使用发生在下单支付页。</small>
          </div>
          <div class="checker-row">
            <input v-model="redeemCode" placeholder="FS-XXXX-XXXX-XXXX" autocomplete="one-time-code" @keyup.enter="claimRedeem" />
            <button type="button" :disabled="checking" @click="claimRedeem">{{ checking ? '领取中' : '领取' }}</button>
          </div>
          <div v-if="redeemResult?.error" class="check-result error">
            <i class="fas fa-circle-exclamation"></i>
            {{ redeemResult.error }}
          </div>
          <div v-else-if="redeemResult" class="check-result ok">
            <i class="fas fa-circle-check"></i>
            已领取到券包，{{ resultLabel(redeemResult) }}
          </div>
        </section>

        <section class="coupon-summary">
          <div>
            <span>可使用</span>
            <strong>{{ availableCoupons.length }}</strong>
          </div>
          <div>
            <span>已生效</span>
            <strong>{{ coupons.length }}</strong>
          </div>
        </section>

        <section v-if="loading" class="loading">加载中...</section>

        <section v-else class="coupon-list">
          <div v-if="!coupons.length" class="empty-card">
            <i class="fas fa-ticket"></i>
            <strong>暂无保存的兑换码</strong>
            <span>如果你已经拿到兑换码，可以先在上方领取；下单时再选择使用。</span>
          </div>

          <article v-for="coupon in coupons" :key="coupon.code" class="coupon-card">
            <div class="coupon-value">
              <span v-if="coupon.type === 'discount'">$</span>
              <strong>{{ coupon.type === 'discount' ? Number(coupon.amount || 0) : coupon.type === 'full' ? '免单' : '已收' }}</strong>
            </div>
            <div class="coupon-main">
              <span>{{ coupon.status_label }} · Coupon</span>
              <h2>{{ couponLabel(coupon) }}</h2>
              <p>{{ coupon.expires_at ? `有效期至 ${String(coupon.expires_at).slice(0, 10)}` : '长期有效' }}</p>
            </div>
            <button type="button" @click="copyCoupon(coupon.code)">
              <span>{{ coupon.code }}</span>
              <i class="far fa-copy"></i>
            </button>
          </article>
        </section>
      </div>
    </main>
    <SiteFooter />
  </div>
</template>

<style scoped>
.benefits-page { min-height: 100vh; }
.page {
  min-height: 80vh;
  padding-top: 100px;
  background:
    radial-gradient(circle at 18% 0%, rgba(0, 113, 227,0.10), transparent 28%),
    linear-gradient(180deg, #fbfdff 0%, #f6f8fb 100%);
}
.container { max-width: 760px; margin: 0 auto; padding: 0 20px 64px; }
.page-header-row {
  display: flex; align-items: center; justify-content: space-between; gap: 12px;
  margin-bottom: 12px; flex-wrap: wrap;
}
.back-home {
  font-size: 13px; color: var(--brand); text-decoration: none; display: inline-flex;
  align-items: center; gap: 6px; font-weight: 640;
}
.brand-mark { font-size: 13px; font-weight: 640; color: var(--text-secondary); }
.benefit-hero,
.redeem-checker,
.coupon-summary,
.coupon-card,
.empty-card {
  border: 1px solid rgba(228,231,238,0.86);
  background: rgba(255,255,255,0.88);
  box-shadow: 0 16px 42px rgba(15,23,42,0.06);
  backdrop-filter: blur(18px);
}
.benefit-hero {
  display: flex; align-items: flex-end; justify-content: space-between; gap: 18px;
  border-radius: 28px; padding: 22px; margin-bottom: 14px;
}
.benefit-hero p {
  margin: 0 0 5px; color: var(--brand); font-size: 13px; font-weight: 680;
  text-transform: uppercase; letter-spacing: 0.08em;
}
.benefit-hero h1 { margin: 0; color: var(--text); font-size: 34px; letter-spacing: 0; }
.benefit-hero span { display: block; margin-top: 8px; color: var(--text-secondary); font-size: 14px; line-height: 1.5; font-weight: 700; }
.benefit-hero a,
.benefit-hero .reserve-link,
.checker-row button,
.coupon-card button {
  flex: 0 0 auto; min-height: 42px; border-radius: var(--r-full);
  display: inline-flex; align-items: center; justify-content: center; gap: 8px;
  padding: 0 16px; background: var(--brand); color: #fff;
  font-size: 14px; font-weight: 680; text-decoration: none;
  border: 0; cursor: pointer; font-family: inherit;
}
.redeem-checker { border-radius: 24px; padding: 16px; margin-bottom: 12px; }
.checker-copy { display: grid; gap: 4px; margin-bottom: 12px; }
.checker-copy strong { color: var(--text); font-size: 17px; font-weight: 680; }
.checker-copy small { color: var(--text-secondary); font-size: 12px; line-height: 1.5; font-weight: 600; }
.checker-row { display: flex; gap: 8px; }
.checker-row input {
  min-width: 0; flex: 1; height: 46px; border-radius: var(--r-full);
  border: 1px solid rgba(228,231,238,0.95); background: #fff;
  padding: 0 15px; color: var(--text); font-size: 15px; font-weight: 640;
  text-transform: uppercase;
}
.checker-row button:disabled { opacity: 0.62; cursor: default; }
.check-result {
  margin-top: 10px; min-height: 38px; border-radius: 18px; padding: 9px 12px;
  display: flex; align-items: center; gap: 8px; font-size: 13px; font-weight: 660;
}
.check-result.ok { background: #ecfdf5; color: #16845b; }
.check-result.error { background: #fff1f2; color: #e11d48; }
.coupon-summary { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; border-radius: 24px; padding: 12px; margin-bottom: 12px; }
.coupon-summary div { padding: 12px; border-radius: 18px; background: #f8fbff; }
.coupon-summary span { display: block; color: var(--text-secondary); font-size: 12px; font-weight: 660; }
.coupon-summary strong { display: block; margin-top: 4px; color: var(--brand); font-size: 24px; font-weight: 680; }
.loading { text-align: center; padding: 60px 0; color: var(--text-tertiary); font-weight: 640; }
.coupon-list { display: grid; gap: 12px; }
.coupon-card {
  border-radius: 24px; padding: 16px; display: flex; align-items: center; justify-content: space-between; gap: 14px;
}
.coupon-card {
  position: relative;
  overflow: hidden;
  padding: 0;
  min-height: 132px;
  background:
    radial-gradient(circle at 0% 0%, rgba(52,199,89,0.10), transparent 32%),
    linear-gradient(135deg, rgba(255,255,255,0.96), rgba(248,252,249,0.94));
}
.coupon-card::before,
.coupon-card::after {
  content: '';
  position: absolute;
  top: 50%;
  width: 24px;
  height: 24px;
  border-radius: 999px;
  background: #f6f8fb;
  border: 1px solid rgba(228,231,238,0.72);
  transform: translateY(-50%);
  z-index: 2;
}
.coupon-card::before { left: -13px; }
.coupon-card::after { right: -13px; }
.coupon-value {
  align-self: stretch;
  flex: 0 0 104px;
  display: grid;
  place-items: center;
  align-content: center;
  gap: 0;
  padding: 16px 12px;
  color: #248a3d;
  background:
    linear-gradient(180deg, rgba(242,251,245,0.96), rgba(255,255,255,0.86));
  border-right: 1px dashed rgba(52,199,89,0.28);
}
.coupon-value span {
  font-size: 18px;
  font-weight: 680;
  line-height: 1;
}
.coupon-value strong {
  font-size: 31px;
  font-weight: 680;
  line-height: 1;
  letter-spacing: 0;
}
.coupon-main { min-width: 0; }
.coupon-card .coupon-main {
  flex: 1;
  padding: 18px 0;
}
.coupon-main span { display: block; color: var(--brand); font-size: 12px; font-weight: 680; }
.coupon-main h2 { margin: 4px 0 4px; color: var(--text); font-size: 22px; letter-spacing: 0; }
.coupon-main p,
.coupon-main small { display: block; margin: 0; color: var(--text-secondary); font-size: 12px; font-weight: 600; line-height: 1.5; }
.coupon-card button {
  margin-right: 16px;
  background: #f8fbff; color: var(--brand); border: 1px solid rgba(0, 113, 227,0.16);
}
.coupon-card button span { max-width: 160px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.empty-card {
  display: grid; justify-items: center; gap: 9px; text-align: center;
  border-radius: 24px; padding: 48px 20px; color: var(--text-secondary);
}
.empty-card i { color: var(--gray-300); font-size: 34px; }
.empty-card strong { color: var(--text); font-size: 17px; font-weight: 680; }
.empty-card span { max-width: 320px; line-height: 1.55; font-size: 13px; font-weight: 600; }

@media (max-width: 560px) {
  .page { padding-top: 92px; }
  .container { padding: 0 14px 54px; }
  .benefit-hero { align-items: stretch; flex-direction: column; padding: 20px; border-radius: 24px; }
  .benefit-hero h1 { font-size: 31px; }
  .benefit-hero a,
  .benefit-hero .reserve-link { width: 100%; }
  .checker-row { flex-direction: column; }
  .checker-row button { width: 100%; }
  .coupon-card { align-items: stretch; flex-direction: column; }
  .coupon-card {
    min-height: 0;
    display: grid;
    grid-template-columns: 86px 1fr;
    gap: 0;
  }
  .coupon-value {
    grid-row: 1 / span 2;
    flex-basis: auto;
  }
  .coupon-value strong { font-size: 25px; }
  .coupon-card .coupon-main {
    padding: 15px 14px 8px;
  }
  .coupon-card button { width: 100%; }
  .coupon-card button {
    width: calc(100% - 28px);
    margin: 0 14px 14px;
    grid-column: 2;
  }
}
</style>

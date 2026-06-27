<script setup lang="ts">
import { nextTick, ref, onMounted, onUnmounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { usePlansStore } from '@/stores/plans'
import { useContentStore } from '@/stores/content'
import { useUserStore } from '@/stores/user'
import { showLoginModal, loginRedirectTo } from '@/router'
import { publicApi } from '@/api/public'
import { initGsapReveals, smoothScrollToTarget } from '@/composables/useGsapMotion'
import CapsuleNav from '@/components/CapsuleNav.vue'
import HeroSection from '@/components/HeroSection.vue'
import PlanCard from '@/components/PlanCard.vue'
import MenuTabs from '@/components/MenuTabs.vue'
import BrandSection from '@/components/BrandSection.vue'
import DeliveryArea from '@/components/DeliveryArea.vue'
import FaqSection from '@/components/FaqSection.vue'
import SiteFooter from '@/components/SiteFooter.vue'
import OrderModal from '@/components/OrderModal.vue'
import LoginModal from '@/components/LoginModal.vue'

const vueRouter = useRouter()
const route = useRoute()
const showOrder = ref(false)
const showLogin = ref(false)
const defaultMonthly = ref(false)
const requireLoginToOrder = ref(true)
const pendingOrderMonthly = ref<boolean | null>(null)
const homeRoot = ref<HTMLElement | null>(null)

const plansStore = usePlansStore()
const contentStore = useContentStore()
const userStore = useUserStore()
let revealCleanup: (() => void) | null = null

function openOrder(monthly: boolean) {
  if (requireLoginToOrder.value && !userStore.isLoggedIn) {
    pendingOrderMonthly.value = monthly
    showLogin.value = true
    return
  }
  defaultMonthly.value = monthly
  showOrder.value = true
}

function openLogin() {
  pendingOrderMonthly.value = null
  showLogin.value = true
}

function scrollToHomeHash(hash = route.hash) {
  const id = String(hash || '').replace(/^#/, '')
  if (!id) return
  nextTick(() => smoothScrollToTarget(id))
}

function handleBookingQuery() {
  if (route.query.book !== 'weekly' && route.query.book !== 'monthly') return false
  const monthly = route.query.book === 'monthly'
  vueRouter.replace({ path: '/', query: {}, hash: '' })
  openOrder(monthly)
  return true
}

function handleFocusQuery() {
  if (route.query.focus !== 'plans') return false
  scrollToHomeHash('#plans')
  return true
}

function onLoginSuccess() {
  showLogin.value = false
  if (pendingOrderMonthly.value !== null) {
    defaultMonthly.value = pendingOrderMonthly.value
    pendingOrderMonthly.value = null
    showOrder.value = true
    return
  }
  if (loginRedirectTo.value) {
    const redirect = loginRedirectTo.value
    loginRedirectTo.value = ''
    vueRouter.push(redirect)
  }
}

watch(
  () => showLoginModal.value,
  (shouldShow) => {
    if (!shouldShow) return
    showLogin.value = true
    showLoginModal.value = false
  },
  { immediate: true },
)

onMounted(() => {
  if (homeRoot.value) {
    revealCleanup = initGsapReveals(homeRoot.value)
  }

  if (route.query.book !== 'weekly' && route.query.book !== 'monthly') {
    const earlyTarget = route.query.focus === 'plans' ? '#plans' : route.hash
    if (earlyTarget) nextTick(() => scrollToHomeHash(earlyTarget))
  }

  Promise.all([
    userStore.isLoggedIn && !userStore.userInfo ? userStore.fetchProfile() : Promise.resolve(),
    plansStore.fetchPlans(),
    plansStore.fetchCycles(),
    contentStore.fetchContent(),
    contentStore.fetchAreas(),
    contentStore.fetchMenus(),
    publicApi.getAuthConfig().then(res => {
      if (res.ok) requireLoginToOrder.value = res.data.require_login_to_order !== false
    }),
  ]).then(() => {
    const openedOrder = handleBookingQuery()
    if (!openedOrder && !handleFocusQuery()) scrollToHomeHash()
  })
})

watch(
  () => route.hash,
  (hash) => {
    if (route.path === '/' && hash) scrollToHomeHash(hash)
  },
)

onUnmounted(() => {
  revealCleanup?.()
  revealCleanup = null
})
</script>

<template>
  <div ref="homeRoot">
    <CapsuleNav :interaction-locked="showOrder || showLogin" @order="openOrder(false)" @login="openLogin" />

    <HeroSection />

    <section class="section section-soft plans-section" id="plans">
      <div class="container">
        <div class="plans-head">
          <div class="plans-copy">
            <span class="section-eyebrow"><i class="fas fa-bowl-food"></i> 套餐选择</span>
            <h2 class="section-title">选择你的吃饭节奏。</h2>
            <p class="section-sub">一周先试，或者连续四周稳定安排。确认后自动生成配送日，到点送到门口。</p>
          </div>

          <div class="plan-system">
            <div class="system-module module-blue">
              <span>开放周期</span>
              <strong>本周 / 下周</strong>
            </div>
            <div class="system-module module-green">
              <span>配送节奏</span>
              <strong>工作日每天</strong>
            </div>
            <div class="system-module module-time">
              <span>送达时间</span>
              <strong>18:00 前</strong>
            </div>
          </div>
        </div>

        <div class="plans-grid" data-scroll-target="plans">
          <PlanCard
            v-for="plan in plansStore.plans"
            :key="plan.code"
            :plan="plan"
            @order="openOrder(plan.code === 'monthly')"
          />
        </div>

        <p class="plans-note">
          <i class="fas fa-circle-info"></i> 已经有兑换码？预约时在支付页面输入即可抵扣。
        </p>
      </div>
    </section>

    <MenuTabs />
    <DeliveryArea />
    <BrandSection />
    <FaqSection />
    <SiteFooter />

    <OrderModal v-if="showOrder" :default-monthly="defaultMonthly" @close="showOrder = false" />
    <LoginModal v-if="showLogin" @close="showLogin = false" @success="onLoginSuccess" />
  </div>
</template>

<style scoped>
.plans-section {
  overflow: hidden;
  background:
    linear-gradient(180deg, #f8fbff 0%, #ffffff 56%, #f7f8fb 100%);
}

.plans-section::before {
  content: '';
  position: absolute;
  inset: 0;
  pointer-events: none;
  background:
    radial-gradient(circle at 18% 18%, rgba(255, 201, 123, 0.10), transparent 26%),
    radial-gradient(circle at 84% 12%, rgba(145, 196, 255, 0.12), transparent 28%);
}

.plans-head {
  position: relative;
  z-index: 1;
  display: grid;
  grid-template-columns: 1fr;
  gap: 24px;
  margin-bottom: 28px;
}

.plans-copy {
  max-width: 760px;
}

.plans-copy .section-sub {
  margin-bottom: 0;
}

.plan-system {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 10px;
  align-items: stretch;
}

.system-module {
  position: relative;
  min-height: 96px;
  padding: 18px;
  border-radius: 24px;
  border: 1px solid rgba(255, 255, 255, 0.62);
  background: rgba(255, 255, 255, 0.48);
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  justify-content: center;
  text-align: left;
  overflow: hidden;
  box-shadow:
    0 24px 70px rgba(15, 23, 42, 0.07),
    0 6px 18px rgba(15, 23, 42, 0.04),
    inset 0 1px 0 rgba(255,255,255,0.78);
  backdrop-filter: blur(24px) saturate(180%);
  -webkit-backdrop-filter: blur(24px) saturate(180%);
  transition:
    transform 320ms cubic-bezier(.22,1,.36,1),
    box-shadow 320ms cubic-bezier(.22,1,.36,1),
    border-color 320ms cubic-bezier(.22,1,.36,1);
}

.system-module::before {
  content: '';
  position: absolute;
  inset: 0;
  background: linear-gradient(135deg, rgba(255,255,255,0.90), transparent 40%);
  opacity: 0.56;
  pointer-events: none;
}

.system-module:hover {
  transform: translateY(-3px);
  border-color: rgba(255, 255, 255, 0.78);
  box-shadow:
    0 32px 88px rgba(15, 23, 42, 0.085),
    0 8px 22px rgba(15, 23, 42, 0.045),
    inset 0 1px 0 rgba(255,255,255,0.86);
}

.system-module span {
  position: relative;
  z-index: 1;
  display: block;
  color: var(--text-secondary);
  font-size: 12px;
  font-weight: 820;
  opacity: 0.72;
}

.system-module strong {
  position: relative;
  z-index: 1;
  display: block;
  margin-top: 8px;
  color: var(--text);
  font-size: 18px;
  line-height: 1.14;
  font-weight: 950;
  letter-spacing: 0;
  white-space: nowrap;
}

.module-time strong {
  font-size: 18px;
  letter-spacing: 0;
}

.plans-grid {
  position: relative;
  z-index: 1;
  display: grid;
  grid-template-columns: 1fr;
  gap: 18px;
  max-width: 980px;
  margin: 0 auto;
  align-items: stretch;
}

.plans-note {
  position: relative;
  z-index: 1;
  text-align: center;
  font-size: 13px;
  color: var(--text-secondary);
  margin: 22px 0 0;
  font-weight: 750;
}

.plans-note i {
  color: var(--brand);
  margin-right: 6px;
}

@media (min-width: 720px) {
  .plans-grid { grid-template-columns: 1fr 1fr; gap: 22px; }
}

@media (min-width: 900px) {
  .plans-head {
    grid-template-columns: minmax(0, 1.1fr) minmax(320px, 0.75fr);
    align-items: end;
    margin-bottom: 34px;
  }
}

@media (max-width: 620px) {
  .plans-section {
    padding-top: 58px;
    padding-bottom: 64px;
  }
  .plans-head {
    gap: 16px;
    margin-bottom: 18px;
  }
  .plans-copy .section-sub {
    margin-bottom: 0;
  }
  .plan-system {
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 7px;
  }

  .system-module {
    min-height: 62px;
    border-radius: 16px;
    padding: 11px 9px;
    box-shadow:
      0 14px 38px rgba(15, 23, 42, 0.055),
      0 4px 12px rgba(15, 23, 42, 0.035),
      inset 0 1px 0 rgba(255,255,255,0.76);
  }

  .system-module span {
    font-size: 10px;
  }

  .system-module strong {
    margin-top: 5px;
    font-size: 13px;
    line-height: 1.18;
  }

  .module-time strong {
    font-size: 13px;
  }

  .plans-grid {
    gap: 14px;
  }

  .plans-note {
    margin-top: 16px;
  }
}
</style>

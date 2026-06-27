<script setup lang="ts">
import { computed, nextTick, ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { userAuthApi } from '@/api/userAuth'
import { useContentStore } from '@/stores/content'
import { useContactActions } from '@/composables/useContactActions'
import { smoothScrollToTarget, smoothScrollToY } from '@/composables/useGsapMotion'
import CapsuleNav from '@/components/CapsuleNav.vue'
import SiteFooter from '@/components/SiteFooter.vue'

const orders = ref<any[]>([])
const addresses = ref<any[]>([])
const benefits = ref<any>(null)
const loading = ref(true)
const activePanel = ref<'active' | 'delivery' | 'addresses' | 'coupons' | 'history'>('active')
const contentStore = useContentStore()
const router = useRouter()
const { copyText, showAppToast } = useContactActions()

const statusMap: Record<string, { label: string; type: string }> = {
  submitted: { label: '待确认', type: 'warning' },
  confirmed: { label: '已确认', type: '' },
  active: { label: '生效中', type: 'success' },
  delivering: { label: '生效中', type: 'success' },
  completed: { label: '已完成', type: 'success' },
  cancelled: { label: '已取消', type: 'danger' },
  exception: { label: '异常待处理', type: 'danger' },
}

const deliveryStatusLabel: Record<string, string> = {
  scheduled: '要送',
  delivered: '完成',
  paused: '暂停',
  cancelled: '取消',
  exception: '异常',
}

const payMethodLabel: Record<string, string> = {
  stripe: 'Stripe 在线支付',
  redeem: '兑换码（现金已收）',
  cash: '现金',
  transfer: '转账',
}

const payStatusLabel: Record<string, string> = {
  paid: '已收款',
  pending: '待支付',
  cash_due: '现金待收',
  refunded: '已退款',
}

const activeOrders = computed(() =>
  orders.value.filter((o) => !['cancelled', 'completed'].includes(o.status) && o.pay_status !== 'refunded'),
)
const historyOrders = computed(() =>
  orders.value.filter((o) => ['cancelled', 'completed'].includes(o.status) || o.pay_status === 'refunded'),
)
const myCoupons = computed(() => (benefits.value?.coupons || []).filter((c: any) => c.status === 'available'))
const nextDeliveryCount = computed(() =>
  activeOrders.value.reduce((sum, o) => sum + Number(o.delivery_days?.filter((d: any) => d.status === 'scheduled').length || 0), 0),
)
const upcomingDeliveries = computed(() =>
  activeOrders.value
    .flatMap((order) => (order.delivery_days || [])
      .filter((day: any) => day.status === 'scheduled')
      .map((day: any) => ({
        ...day,
        order_no: order.order_no,
        plan_name: order.plan_name,
        address: day.address || order.address,
        suburb: day.suburb || order.suburb,
      })))
    .sort((a: any, b: any) => String(a.delivery_date).localeCompare(String(b.delivery_date)))
    .slice(0, 20),
)
const defaultAddress = computed(() => addresses.value.find((a) => a.is_default) || addresses.value[0])

onMounted(async () => {
  window.scrollTo({ top: 0, left: 0, behavior: 'auto' })
  contentStore.fetchContent()
  await nextTick()
  window.scrollTo({ top: 0, left: 0, behavior: 'auto' })
  fetchOrders()
  fetchAddresses()
  fetchBenefits()
})

async function fetchOrders() {
  loading.value = true
  try {
    const res = await userAuthApi.getMyOrders()
    if (res.ok) orders.value = res.data
  } finally {
    loading.value = false
  }
}

async function fetchAddresses() {
  const res = await userAuthApi.getAddresses()
  if (res.ok) addresses.value = res.data
}

async function fetchBenefits() {
  const res = await userAuthApi.request('GET', '/api/auth/benefits')
  if (res.ok) benefits.value = res.data
}

function canManage(status: string) {
  return status === 'submitted' || status === 'confirmed' || status === 'active'
}

function orderStatusMeta(order: any) {
  if (order.pay_status === 'refunded') return { label: '已退款', tone: 'refund' }
  if (order.status === 'cancelled') return { label: '已取消', tone: 'cancelled' }
  const meta = statusMap[order.status] || { label: order.status || '未知', type: 'info' }
  const tone = meta.type === 'success' ? 'success' : meta.type === 'danger' ? 'danger' : meta.type === 'warning' ? 'warning' : 'info'
  return { label: meta.label, tone }
}

function addressLine(order: any) {
  return [order.address, order.suburb].filter(Boolean).join(' · ')
}

async function copyOrderNo(orderNo: string) {
  const ok = await copyText(orderNo)
  showAppToast(ok ? `已复制订单号：${orderNo}` : `订单号：${orderNo}`, ok ? 'success' : 'warning')
}

async function copyCoupon(code: string) {
  const ok = await copyText(code)
  showAppToast(ok ? '兑换码已复制' : code, ok ? 'success' : 'warning')
}

function selectPanel(panel: typeof activePanel.value) {
  activePanel.value = panel
  nextTick(() => {
    const target = document.querySelector('.customer-panel') as HTMLElement | null
    if (!target) return
    const nav = document.querySelector('.nav-inner') as HTMLElement | null
    const navHeight = nav?.getBoundingClientRect().height || 58
    smoothScrollToY(target.getBoundingClientRect().top + window.scrollY - navHeight - 12, 0.32)
  })
}

function panelTitle() {
  const map = {
    active: '进行中的订单',
    delivery: '待配送日',
    addresses: '常用地址',
    coupons: '我的券',
    history: '历史订单',
  }
  return map[activePanel.value]
}

function shortDate(date: string) {
  if (!date) return ''
  const [, month, day] = String(date).split('-')
  return month && day ? `${Number(month)}月${Number(day)}日` : date
}

function couponLabel(coupon: any) {
  if (coupon.type === 'full') return '全额抵扣'
  if (coupon.type === 'cash_paid' || coupon.type === 'cash_due') return '兑换码现金已收'
  return coupon.amount ? `$${Number(coupon.amount)} 抵扣` : '优惠券'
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
  <div class="my-orders-page">
    <CapsuleNav @order="$router.push('/')" @login="$router.push('/')" />
    <div class="page">
      <div class="container">
        <div class="page-header-row">
          <router-link to="/" class="back-home"><i class="fas fa-arrow-left" /> 返回首页</router-link>
          <span class="brand-mark">我的饭师傅</span>
        </div>

      <div class="orders-hero">
        <div>
          <p>客户中心</p>
          <h1>我的订单</h1>
          <span>查看配送进度、支付状态和订单号。地址以订单确认信息为准。</span>
        </div>
        <button type="button" class="hero-action" @click="goReservePlans">
          继续预约 <i class="fas fa-arrow-right"></i>
        </button>
      </div>

      <div class="quick-stats" role="tablist" aria-label="客户中心分类">
        <button type="button" :class="{ active: activePanel === 'active' }" @click="selectPanel('active')">
          <span>进行中</span>
          <strong>{{ activeOrders.length }}</strong>
        </button>
        <button type="button" :class="{ active: activePanel === 'delivery' }" @click="selectPanel('delivery')">
          <span>待配送日</span>
          <strong>{{ nextDeliveryCount }}</strong>
        </button>
        <button type="button" :class="{ active: activePanel === 'addresses' }" @click="selectPanel('addresses')">
          <span>常用地址</span>
          <strong>{{ addresses.length }}</strong>
        </button>
        <button type="button" :class="{ active: activePanel === 'coupons' }" @click="selectPanel('coupons')">
          <span>我的券</span>
          <strong>{{ myCoupons.length }}</strong>
        </button>
        <button type="button" :class="{ active: activePanel === 'history' }" @click="selectPanel('history')">
          <span>历史订单</span>
          <strong>{{ historyOrders.length }}</strong>
        </button>
      </div>

      <div v-if="loading" class="loading">加载中...</div>

      <div v-else class="customer-panel">
        <div class="panel-heading">
          <div>
            <p>Customer Center</p>
            <h2>{{ panelTitle() }}</h2>
          </div>
          <router-link v-if="activePanel === 'addresses'" to="/my/profile">管理地址</router-link>
          <router-link v-else-if="activePanel === 'coupons'" to="/my/benefits">兑换新券</router-link>
          <button v-else-if="activePanel === 'history' && historyOrders.length" type="button" @click="selectPanel('active')">返回进行中</button>
        </div>

        <div v-if="activePanel === 'active'" class="order-list">
          <div v-if="orders.length === 0" class="empty">
            <i class="fas fa-shopping-bag"></i>
            <p>暂无订单</p>
            <button type="button" class="link-btn" @click="goReservePlans">去看看套餐</button>
          </div>
          <div v-else-if="activeOrders.length === 0" class="address-empty">
            暂无进行中的订单。已取消/已退款订单只保留在历史记录里，不参与配送和收入统计。
            <button v-if="historyOrders.length" type="button" class="inline-action" @click="selectPanel('history')">查看历史订单</button>
          </div>

          <div v-for="o in activeOrders" :key="o.order_no" class="order-card">
          <div class="order-header">
            <button class="order-no-btn" type="button" :aria-label="`复制订单号 ${o.order_no}`" @click="copyOrderNo(o.order_no)">
              <span>订单号</span>
              <strong>{{ o.order_no }}</strong>
              <em>复制</em>
              <i class="far fa-copy"></i>
            </button>
            <span class="status-pill" :class="`tone-${orderStatusMeta(o).tone}`">
              {{ orderStatusMeta(o).label }}
            </span>
          </div>

          <div class="order-title">
            <h2>{{ o.plan_name }}</h2>
            <p>{{ o.cycle_name }} · {{ o.cycle_start }} 至 {{ o.cycle_end }}</p>
          </div>

          <div class="order-body">
            <div v-if="o.progress" class="info-row">
              <span class="label">进度</span>
              <span>{{ o.progress.label }}，剩余 {{ o.progress.remaining }} 天</span>
            </div>
            <div class="info-row">
              <span class="label">金额</span>
              <span class="amount">${{ o.amount }}</span>
            </div>
            <div class="info-row">
              <span class="label">支付</span>
              <span>{{ payMethodLabel[o.pay_method] || o.pay_method }} · {{ payStatusLabel[o.pay_status] || o.pay_status }}</span>
            </div>
            <div v-if="o.suburb || o.address" class="info-row">
              <span class="label">地址</span>
              <span>{{ addressLine(o) }}</span>
            </div>
            <div v-if="o.pause_from" class="info-row pause-info">
              <span class="label">暂停</span>
              <span>{{ o.pause_from }} ~ {{ o.pause_to }}</span>
            </div>
            <div v-if="o.delivery_days?.length" class="delivery-days">
              <span
                v-for="d in o.delivery_days.slice(0, 10)"
                :key="d.delivery_date"
                class="day-pill"
                :class="d.status"
              >
                {{ d.delivery_date.slice(5) }} {{ deliveryStatusLabel[d.status] || d.status }}
              </span>
            </div>
          </div>

          <p v-if="canManage(o.status)" class="service-note">
            <span>订单号用于核对订单和配送记录。</span>
            <button type="button" @click="copyOrderNo(o.order_no)">复制订单号</button>
          </p>

          <div class="order-footer">
            {{ o.created_at?.slice(0, 16) }}
          </div>
        </div>
        </div>

        <div v-if="activePanel === 'delivery'" class="delivery-panel-list">
          <div v-if="!upcomingDeliveries.length" class="address-empty">暂无待配送日。订单生效后，这里会按日期显示要送哪一天。</div>
          <div v-for="d in upcomingDeliveries" :key="`${d.order_no}-${d.delivery_date}`" class="delivery-item">
            <div class="delivery-date">
              <strong>{{ shortDate(d.delivery_date) }}</strong>
              <span>{{ d.delivery_date }}</span>
            </div>
            <div class="delivery-info">
              <b>{{ d.plan_name }}</b>
              <span>{{ [d.address, d.suburb].filter(Boolean).join(' · ') || '地址待确认' }}</span>
              <button type="button" @click="copyOrderNo(d.order_no)">复制订单号 {{ d.order_no }}</button>
            </div>
          </div>
        </div>

        <div v-if="activePanel === 'addresses'" class="address-book">
          <div v-if="defaultAddress" class="default-address">
            <span>默认配送地址</span>
            <strong>{{ [defaultAddress.address, defaultAddress.suburb].filter(Boolean).join(' · ') }}</strong>
            <small v-if="defaultAddress.delivery_note">放置位置：{{ defaultAddress.delivery_note }}</small>
          </div>
          <div v-if="addresses.length" class="address-list">
            <div v-for="a in addresses" :key="a.id" class="address-chip">
              <span><i :class="a.is_default ? 'fas fa-check-circle' : 'far fa-circle'"></i>{{ a.label || '地址' }}</span>
              <strong>{{ [a.address, a.suburb].filter(Boolean).join(' · ') }}</strong>
              <small v-if="a.delivery_note">{{ a.delivery_note }}</small>
            </div>
          </div>
          <div v-else class="address-empty">
            常用地址会在你下单时自动保存，也可以在 <router-link to="/my/profile">我的账号</router-link> 里手动新增。
          </div>
        </div>

        <div v-if="activePanel === 'coupons'" class="coupon-panel">
          <div class="coupon-intro">
            <div>
              <span>兑换码 / 优惠券</span>
              <strong>下单时可直接抵扣</strong>
              <small>拿到兑换码后先领取到券包，预约支付页会显示可用券。</small>
            </div>
            <router-link to="/my/benefits">去兑换</router-link>
          </div>
          <div v-if="myCoupons.length" class="coupon-list">
            <div v-for="c in myCoupons" :key="c.code" class="coupon-card">
              <span>{{ c.status_label }}</span>
              <strong>{{ couponLabel(c) }}</strong>
              <small>{{ c.expires_at ? `有效期至 ${String(c.expires_at).slice(0, 10)}` : '长期有效' }}</small>
              <button type="button" @click="copyCoupon(c.code)">
                {{ c.code }}
              </button>
            </div>
          </div>
          <div v-else class="address-empty">还没有保存的兑换码。拿到兑换码后，可以先领取到自己的券包。</div>
        </div>

        <div v-if="activePanel === 'history'" class="history-orders">
          <div v-if="!historyOrders.length" class="address-empty">暂无历史订单。</div>
          <div v-for="o in historyOrders" :key="o.order_no" class="order-card history">
            <div class="order-header">
              <button class="order-no-btn" type="button" :aria-label="`复制订单号 ${o.order_no}`" @click="copyOrderNo(o.order_no)">
                <span>订单号</span>
                <strong>{{ o.order_no }}</strong>
                <em>复制</em>
                <i class="far fa-copy"></i>
              </button>
              <span class="status-pill" :class="`tone-${orderStatusMeta(o).tone}`">
                {{ orderStatusMeta(o).label }}
              </span>
            </div>
            <div class="order-body">
              <div class="info-row"><span class="label">套餐</span><span>{{ o.plan_name }}</span></div>
              <div class="info-row"><span class="label">日期</span><span>{{ o.cycle_start }} ~ {{ o.cycle_end }}</span></div>
              <div class="info-row"><span class="label">金额</span><span class="amount">${{ o.amount }}</span></div>
              <div class="info-row">
                <span class="label">支付</span>
                <span>{{ payMethodLabel[o.pay_method] || o.pay_method }} · {{ payStatusLabel[o.pay_status] || o.pay_status }}</span>
              </div>
              <div v-if="o.suburb || o.address" class="info-row">
                <span class="label">地址</span>
                <span>{{ addressLine(o) }}</span>
              </div>
            </div>
            <p class="service-note muted">
              这类订单只是历史记录，后台不会把它计入备餐、配送和收入。
            </p>
          </div>
        </div>
      </div>
      </div>
    </div>

    <SiteFooter />
  </div>
</template>

<style scoped>
.my-orders-page { min-height: 100vh; }
.page {
  padding-top: 100px;
  min-height: 80vh;
  background:
    radial-gradient(circle at 14% 0%, rgba(0, 113, 227,0.10), transparent 28%),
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
.orders-hero {
  display: flex; justify-content: space-between; align-items: flex-end; gap: 18px;
  padding: 22px; border-radius: 28px; background: rgba(255,255,255,0.86);
  border: 1px solid rgba(228,231,238,0.86); box-shadow: 0 18px 48px rgba(15,23,42,0.07);
  backdrop-filter: blur(18px);
}
.orders-hero p { margin: 0 0 5px; color: var(--brand); font-size: 13px; font-weight: 680; }
.orders-hero h1 { margin: 0; font-size: 32px; line-height: 1.08; letter-spacing: 0; }
.orders-hero span { display: block; margin-top: 8px; color: var(--text-secondary); font-size: 14px; line-height: 1.5; font-weight: 700; }
.hero-action {
  flex: 0 0 auto; display: inline-flex; align-items: center; justify-content: center; gap: 7px;
  min-height: 42px; padding: 0 16px; border-radius: var(--r-full);
  background: var(--brand); color: #fff; text-decoration: none; font-weight: 680; font-size: 14px;
  box-shadow: 0 12px 24px rgba(0, 113, 227,0.22);
  border: 0;
  cursor: pointer;
}
.quick-stats { display: grid; grid-template-columns: repeat(5, 1fr); gap: 10px; margin: 14px 0 16px; }
.quick-stats > button {
  text-align: left; padding: 14px 16px; border-radius: 20px; background: rgba(255,255,255,0.78);
  border: 1px solid rgba(228,231,238,0.82);
  box-shadow: 0 10px 26px rgba(15,23,42,0.04);
  transition: transform var(--motion-fast) var(--ease-out), border-color var(--motion-fast), background var(--motion-fast), box-shadow var(--motion-fast);
}
.quick-stats > button.active {
  background: #fff;
  border-color: rgba(0, 113, 227,0.28);
  box-shadow: 0 14px 34px rgba(0, 113, 227,0.10);
}
.quick-stats > button:active { transform: scale(0.985); }
.quick-stats > button:hover { transform: translateY(-1px); }
.quick-stats > button.active span { color: var(--brand); }
.quick-stats > button.active strong { color: var(--brand); }
.quick-stats > button:focus-visible {
  outline: 3px solid rgba(0, 113, 227,0.18);
  outline-offset: 2px;
}
.quick-stats span { display: block; color: var(--text-secondary); font-size: 12px; font-weight: 660; }
.quick-stats strong { display: block; margin-top: 5px; color: var(--text); font-size: 23px; font-weight: 680; }
.customer-panel {
  background: rgba(255,255,255,0.72);
  border: 1px solid rgba(228,231,238,0.86);
  border-radius: 28px;
  padding: 16px;
  box-shadow: 0 18px 48px rgba(15,23,42,0.06);
  backdrop-filter: blur(18px);
}
.panel-heading {
  display: flex; align-items: flex-end; justify-content: space-between; gap: 12px;
  margin-bottom: 14px;
}
.panel-heading p {
  margin: 0 0 4px; color: var(--brand); font-size: 11px; font-weight: 680;
  text-transform: uppercase; letter-spacing: 0.08em;
}
.panel-heading h2 { margin: 0; color: var(--text); font-size: 21px; letter-spacing: 0; }
.panel-heading a,
.panel-heading button,
.inline-action {
  display: inline-flex; align-items: center; justify-content: center; min-height: 34px;
  border-radius: var(--r-full); padding: 0 12px; background: #f8fbff;
  border: 1px solid rgba(0, 113, 227,0.16); color: var(--brand);
  font-size: 13px; font-weight: 680; text-decoration: none;
}
.loading { text-align: center; padding: 60px 0; color: var(--text-tertiary); font-weight: 640; }
.empty {
  text-align: center; padding: 70px 20px; color: var(--text-secondary);
  background: #fff; border: 1px solid var(--line); border-radius: 28px;
}
.empty i { font-size: 42px; margin-bottom: 14px; color: var(--gray-300); }
.empty p { margin-bottom: 16px; font-weight: 640; }
.link-btn {
  display: inline-flex; padding: 11px 22px; background: var(--brand); color: #fff;
  border-radius: var(--r-full); text-decoration: none; font-weight: 680; font-size: 14px;
}
.address-book,
.address-empty {
  margin-bottom: 16px; border: 1px solid rgba(228,231,238,0.82); border-radius: 24px;
  background: rgba(255,255,255,0.86); padding: 16px; box-shadow: 0 10px 26px rgba(15,23,42,0.045);
}
.section-head { display: flex; justify-content: space-between; align-items: center; gap: 12px; margin-bottom: 11px; }
.section-head strong { color: var(--text); font-size: 16px; font-weight: 680; }
.section-head small { display: block; margin-top: 3px; color: var(--text-secondary); font-size: 12px; font-weight: 700; }
.section-head a,
.address-empty a { color: var(--brand); font-size: 13px; font-weight: 680; text-decoration: none; }
.address-list { display: grid; gap: 9px; }
.address-chip {
  display: grid; gap: 5px; border-radius: 18px; background: var(--gray-50); padding: 12px 13px;
  border: 1px solid rgba(228,231,238,0.78);
}
.address-chip span {
  display: inline-flex; align-items: center; gap: 6px; color: var(--brand);
  font-size: 12px; font-weight: 680;
}
.address-chip strong { color: var(--text); font-size: 13px; line-height: 1.45; }
.address-chip small,
.address-empty { color: var(--text-secondary); font-size: 12px; line-height: 1.6; font-weight: 700; }
.default-address {
  display: grid; gap: 5px; margin-bottom: 12px;
  padding: 14px; border-radius: 20px; background: #f8fbff;
  border: 1px solid rgba(0, 113, 227,0.14);
}
.default-address span { color: var(--brand); font-size: 12px; font-weight: 680; }
.default-address strong { color: var(--text); font-size: 14px; line-height: 1.45; }
.default-address small { color: var(--text-secondary); font-size: 12px; font-weight: 600; }
.order-list { display: flex; flex-direction: column; gap: 16px; }
.order-card {
  background: rgba(255,255,255,0.92); border-radius: 26px; padding: 18px;
  box-shadow: 0 16px 42px rgba(15,23,42,0.06); border: 1px solid rgba(228,231,238,0.9);
}
.order-card.history { opacity: 0.86; }
.history-orders { display: flex; flex-direction: column; gap: 12px; }
.history-orders summary { cursor: pointer; color: var(--text-secondary); font-size: 13px; font-weight: 680; margin: 4px 0 12px; }
.delivery-panel-list { display: grid; gap: 10px; }
.delivery-item {
  display: grid; grid-template-columns: 88px 1fr; gap: 12px;
  padding: 14px; border-radius: 22px; background: #fff;
  border: 1px solid rgba(228,231,238,0.86);
}
.delivery-date {
  display: grid; place-items: center; align-content: center; gap: 3px;
  border-radius: 18px; background: var(--gray-50); min-height: 78px;
}
.delivery-date strong { color: var(--text); font-size: 18px; font-weight: 680; }
.delivery-date span { color: var(--text-secondary); font-size: 11px; font-weight: 640; }
.delivery-info { min-width: 0; display: grid; gap: 6px; align-content: center; }
.delivery-info b { color: var(--text); font-size: 15px; font-weight: 680; }
.delivery-info span { color: var(--text-secondary); font-size: 12px; line-height: 1.45; font-weight: 600; }
.delivery-info button {
  justify-self: start; color: var(--brand); font-size: 12px; font-weight: 680;
  border-radius: var(--r-full); padding: 7px 10px; background: #f8fbff;
}
.coupon-panel { display: grid; gap: 12px; }
.coupon-intro,
.coupon-card {
  display: flex; justify-content: space-between; gap: 12px; align-items: center;
  padding: 15px; border-radius: 22px; background: #fff;
  border: 1px solid rgba(228,231,238,0.86);
}
.coupon-intro div,
.coupon-card { min-width: 0; }
.coupon-intro span,
.coupon-card span { display: block; color: var(--brand); font-size: 12px; font-weight: 680; }
.coupon-intro strong,
.coupon-card strong { display: block; margin-top: 4px; color: var(--text); font-size: 17px; font-weight: 680; }
.coupon-intro small,
.coupon-card small { display: block; margin-top: 4px; color: var(--text-secondary); font-size: 12px; line-height: 1.45; font-weight: 600; }
.coupon-intro a,
.coupon-card button {
  flex: 0 0 auto; border-radius: var(--r-full); background: var(--brand); color: #fff;
  min-height: 38px; padding: 0 14px; display: inline-flex; align-items: center;
  font-size: 13px; font-weight: 680; text-decoration: none;
}
.coupon-list { display: grid; gap: 10px; }
.coupon-card { align-items: flex-start; flex-direction: column; }
.coupon-card button { margin-top: 6px; background: #f8fbff; color: var(--brand); border: 1px solid rgba(0, 113, 227,0.16); }
.order-header { display: flex; justify-content: space-between; align-items: center; gap: 10px; margin-bottom: 14px; }
.order-no-btn {
  min-width: 0; display: inline-flex; align-items: center; gap: 8px;
  padding: 8px 10px; border: 1px solid rgba(0, 113, 227,0.14);
  border-radius: var(--r-full); background: #f8fbff; color: var(--brand);
  cursor: pointer; transition: transform var(--motion-fast) var(--ease-out), background var(--motion-fast), border-color var(--motion-fast);
}
.order-no-btn:hover { background: #fff; border-color: rgba(0, 113, 227,0.28); }
.order-no-btn:active { transform: scale(0.97); }
.order-no-btn span { font-size: 11px; font-weight: 660; color: var(--text-secondary); }
.order-no-btn strong { font-size: 13px; font-weight: 680; color: var(--brand); letter-spacing: 0; }
.order-no-btn em {
  font-style: normal;
  font-size: 12px;
  font-weight: 680;
  color: var(--brand);
}
.order-no-btn i { font-size: 13px; }
.status-pill {
  flex: 0 0 auto; min-height: 30px; display: inline-flex; align-items: center; padding: 0 11px;
  border-radius: var(--r-full); font-size: 12px; font-weight: 680;
}
.tone-success { background: #ecfdf5; color: #16845b; border: 1px solid #ccefdc; }
.tone-warning { background: #fff8e7; color: #b8872d; border: 1px solid #f3ddb0; }
.tone-danger,
.tone-cancelled,
.tone-refund { background: #fff1f2; color: #e11d48; border: 1px solid #ffd2da; }
.tone-info { background: #eef6ff; color: #2563eb; border: 1px solid #d7e8ff; }
.order-title { margin-bottom: 14px; }
.order-title h2 { margin: 0; font-size: 21px; font-weight: 680; letter-spacing: 0; }
.order-title p { margin: 5px 0 0; color: var(--text-secondary); font-size: 13px; font-weight: 600; }
.order-body {
  display: flex; flex-direction: column; gap: 0;
  border: 1px solid rgba(228,231,238,0.86); border-radius: 18px; overflow: hidden; background: #fff;
}
.info-row {
  display: flex; justify-content: space-between; gap: 14px;
  padding: 11px 13px; font-size: 13px; color: var(--text-secondary);
  border-bottom: 1px solid rgba(228,231,238,0.64);
}
.info-row:last-child { border-bottom: none; }
.info-row span:last-child { text-align: right; max-width: 70%; color: var(--text); font-weight: 640; line-height: 1.45; }
.info-row .label { color: var(--text-secondary); font-weight: 640; }
.amount { font-weight: 680 !important; color: var(--brand) !important; }
.pause-info span:last-child { color: #b45309 !important; }
.delivery-days { display: flex; flex-wrap: wrap; gap: 7px; margin-top: 12px; }
.day-pill {
  padding: 7px 10px; border-radius: var(--r-full); background: var(--gray-50);
  color: var(--text-secondary); font-size: 12px; font-weight: 660;
}
.day-pill.delivered { background: rgba(34,197,94,0.12); color: #15803d; }
.day-pill.paused { background: rgba(245,158,11,0.12); color: #b45309; }
.day-pill.exception { background: rgba(239,68,68,0.12); color: #b91c1c; }
.service-note {
  margin: 14px 0 0; padding: 12px; border-radius: 18px;
  background: #f8fbff; border: 1px solid rgba(0, 113, 227,0.14);
  color: var(--text-secondary); font-size: 12px; line-height: 1.6; font-weight: 600;
  display: flex; justify-content: space-between; gap: 12px; align-items: center;
}
.service-note button {
  flex: 0 0 auto; border: none; background: var(--brand); color: #fff;
  border-radius: var(--r-full); padding: 8px 11px; font-size: 12px; font-weight: 680; cursor: pointer;
}
.service-note.muted { background: var(--gray-50); border-color: var(--line); display: block; }
.order-footer { margin-top: 12px; font-size: 12px; color: var(--text-tertiary); text-align: right; font-weight: 700; }

@media (max-width: 560px) {
  .page { padding-top: 92px; }
  .container { padding: 0 14px 54px; }
  .orders-hero { align-items: stretch; flex-direction: column; padding: 20px; border-radius: 24px; }
  .orders-hero h1 { font-size: 30px; }
  .hero-action { width: 100%; }
  .quick-stats { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 7px; }
  .quick-stats > button { padding: 12px 10px; border-radius: 17px; }
  .quick-stats strong { font-size: 21px; }
  .customer-panel { padding: 12px; border-radius: 24px; }
  .panel-heading { align-items: flex-start; }
  .delivery-item { grid-template-columns: 74px 1fr; padding: 12px; border-radius: 20px; }
  .delivery-date { min-height: 72px; border-radius: 16px; }
  .delivery-date strong { font-size: 16px; }
  .coupon-intro { align-items: stretch; flex-direction: column; }
  .coupon-intro a { justify-content: center; width: 100%; }
  .order-card { border-radius: 23px; padding: 15px; }
  .order-header { align-items: flex-start; }
  .order-no-btn { max-width: 72%; }
  .order-no-btn strong { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .order-no-btn span { display: none; }
  .service-note { align-items: stretch; flex-direction: column; }
  .service-note button { width: 100%; }
}
</style>

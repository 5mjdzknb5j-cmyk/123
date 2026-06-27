<script setup lang="ts">
import { ref } from 'vue'
import { publicApi } from '@/api/public'
import CapsuleNav from '@/components/CapsuleNav.vue'
import SiteFooter from '@/components/SiteFooter.vue'

const orderNo = ref('')
const phone = ref('')
const result = ref<any>(null)
const error = ref('')
const loading = ref(false)

const STATUS_STEPS = [
  { key: 'submitted', label: '待确认', icon: 'fas fa-check-circle' },
  { key: 'confirmed', label: '已确认', icon: 'fas fa-clipboard-check' },
  { key: 'active', label: '生效中', icon: 'fas fa-calendar-check' },
  { key: 'delivering', label: '配送中', icon: 'fas fa-truck' },
  { key: 'completed', label: '已完成', icon: 'fas fa-flag-checkered' },
]

function statusIndex(status: string): number {
  const idx = STATUS_STEPS.findIndex(s => s.key === status)
  return idx >= 0 ? idx : -1
}

const PAY_LABELS: Record<string, string> = {
  pending: '待支付', paid: '已支付', cash_due: '到付', refunded: '已退款',
}

const STATUS_LABELS: Record<string, string> = {
  submitted: '待确认', confirmed: '已确认', active: '生效中', delivering: '配送中',
  completed: '已完成', cancelled: '已取消', exception: '异常待处理',
}

function fmtDate(d: string) {
  if (!d) return ''
  const [, m, day] = d.split('-')
  return `${parseInt(m!)}月${parseInt(day!)}日`
}

async function lookup() {
  error.value = ''
  result.value = null
  if (!orderNo.value || !phone.value) { error.value = '请输入订单号和手机号'; return }
  loading.value = true
  try {
    const res = await publicApi.lookupOrder(orderNo.value.trim(), phone.value.trim())
    if (res.ok) result.value = res.data
    else error.value = res.msg || '未找到订单'
  } catch { error.value = '查询失败，请稍后再试' }
  finally { loading.value = false }
}
</script>

<template>
  <div>
    <CapsuleNav @order="() => {}" @login="() => {}" />

    <div class="lookup-page">
      <div class="container">
        <div class="lookup-card">
          <div class="card-header">
            <div class="header-icon"><i class="fas fa-search"></i></div>
            <h2>订单查询</h2>
            <p>输入订单号和下单手机号，查看订单进度</p>
          </div>

          <div class="form">
            <div class="form-row">
              <label>订单号</label>
              <input v-model="orderNo" placeholder="例：FS20260512001" @keyup.enter="lookup" />
            </div>
            <div class="form-row">
              <label>手机号</label>
              <input v-model="phone" type="tel" placeholder="下单时填写的手机号" @keyup.enter="lookup" />
            </div>
            <button class="lookup-btn" :disabled="loading" @click="lookup">
              <i v-if="loading" class="fas fa-spinner fa-spin"></i>
              {{ loading ? '查询中...' : '查询订单' }}
            </button>
          </div>

          <div v-if="error" class="error-msg">
            <i class="fas fa-exclamation-circle"></i> {{ error }}
          </div>

          <div v-if="result" class="result-section">
            <!-- Status timeline -->
            <div class="timeline">
              <div
                v-for="(s, i) in STATUS_STEPS" :key="s.key"
                class="timeline-step"
                :class="{
                  active: s.key === result.order.status,
                  done: i <= statusIndex(result.order.status),
                  cancelled: result.order.status === 'cancelled'
                }"
              >
                <div class="timeline-dot">
                  <i v-if="i < statusIndex(result.order.status)" class="fas fa-check" style="font-size:10px;"></i>
                  <i v-else-if="s.key === result.order.status" :class="s.icon" style="font-size:10px;"></i>
                </div>
                <div class="timeline-label">{{ s.label }}</div>
                <div v-if="i < STATUS_STEPS.length - 1" class="timeline-line" :class="{ filled: i < statusIndex(result.order.status) }"></div>
              </div>
            </div>

            <div v-if="result.order.status === 'cancelled'" class="cancelled-banner">
              <i class="fas fa-ban"></i> 订单已取消
            </div>

            <!-- Order details -->
            <div class="detail-grid">
              <div class="detail-item">
                <span class="detail-label">订单号</span>
                <span class="detail-value mono">{{ result.order.order_no }}</span>
              </div>
              <div class="detail-item">
                <span class="detail-label">套餐</span>
                <span class="detail-value">{{ result.order.plan_name }}</span>
              </div>
              <div class="detail-item">
                <span class="detail-label">配送周期</span>
                <span class="detail-value">{{ fmtDate(result.order.cycle_start) }} - {{ fmtDate(result.order.cycle_end) }}</span>
              </div>
              <div v-if="result.progress" class="detail-item">
                <span class="detail-label">配送进度</span>
                <span class="detail-value">{{ result.progress.label }}，剩余 {{ result.progress.remaining }} 天</span>
              </div>
              <div class="detail-item">
                <span class="detail-label">金额</span>
                <span class="detail-value" style="font-weight: 700;">${{ result.order.amount }}</span>
              </div>
              <div class="detail-item">
                <span class="detail-label">支付状态</span>
                <span class="detail-value">
                  <span class="pay-badge" :class="result.order.pay_status">
                    {{ PAY_LABELS[result.order.pay_status] || result.order.pay_status }}
                  </span>
                </span>
              </div>
            </div>

            <div v-if="result.menu?.length" class="menu-section">
              <h4><i class="fas fa-utensils" style="margin-right:6px;"></i>本周菜单</h4>
              <div class="menu-grid">
                <div v-for="m in result.menu" :key="m.id" class="menu-day">
                  <span class="day-name">周{{ ['一','二','三','四','五'][m.day_index] }}</span>
                  <span class="day-dishes">{{ m.dish1 }} · {{ m.dish2 }}</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <SiteFooter />
  </div>
</template>

<style scoped>
.lookup-page { padding: calc(var(--nav-h) + 40px) 20px 60px; min-height: 100vh; background: var(--bg); }
.lookup-card {
  max-width: 560px; margin: 0 auto; background: #fff;
  padding: 36px 28px; border-radius: var(--r-lg);
  border: 1px solid var(--line);
  box-shadow: var(--shadow-sm);
}
.card-header { text-align: center; margin-bottom: 28px; }
.header-icon {
  width: 48px; height: 48px; border-radius: var(--r-md); margin: 0 auto 14px;
  background: var(--brand-tint); color: var(--brand);
  display: flex; align-items: center; justify-content: center; font-size: 20px;
}
.card-header h2 { font-size: 22px; font-weight: 700; margin: 0 0 6px; }
.card-header p { font-size: 14px; color: var(--text-secondary); margin: 0; }

.form { display: flex; flex-direction: column; gap: 14px; }
.form-row label { display: block; font-size: 13px; font-weight: 600; margin-bottom: 6px; }
.form-row input {
  width: 100%; padding: 14px; border: 1px solid var(--gray-200, #E5E5EA);
  border-radius: var(--r-md); font-size: 16px; font-family: inherit;
  transition: border-color var(--motion-fast), box-shadow var(--motion-fast);
}
.form-row input:focus { outline: none; border-color: var(--brand); box-shadow: 0 0 0 3px rgba(10,132,255,0.12); }
.lookup-btn {
  padding: 16px; background: var(--brand, #0a84ff); color: #fff; border: none;
  border-radius: var(--r-full, 999px); font-size: 16px; font-weight: 600;
  cursor: pointer; transition: background var(--motion-fast), transform var(--motion-fast), box-shadow var(--motion-fast);
}
.lookup-btn:hover:not(:disabled) { background: var(--brand-dark, #0066d6); transform: translateY(-1px); box-shadow: var(--shadow-sm); }
.lookup-btn:disabled { opacity: 0.5; }

.error-msg {
  margin-top: 16px; padding: 12px 16px; background: rgba(255,59,48,0.08);
  color: #dc2626; border-radius: var(--r-md); font-size: 14px;
}

.result-section { margin-top: 28px; }

/* Timeline */
.timeline {
  display: flex; justify-content: space-between; align-items: flex-start;
  margin-bottom: 24px; padding: 20px 0;
}
.timeline-step {
  display: flex; flex-direction: column; align-items: center;
  position: relative; flex: 1;
}
.timeline-dot {
  width: 28px; height: 28px; border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  background: var(--gray-200); color: var(--gray-400);
  font-size: 12px; position: relative; z-index: 1;
  transition: background var(--motion), color var(--motion), box-shadow var(--motion);
}
.timeline-step.done .timeline-dot { background: var(--brand, #0a84ff); color: #fff; }
.timeline-step.active .timeline-dot {
  background: var(--brand, #0a84ff); color: #fff;
  box-shadow: 0 0 0 4px rgba(10,132,255,0.14);
}
.timeline-step.cancelled .timeline-dot { background: var(--gray-300); color: #fff; }
.timeline-label { font-size: 12px; margin-top: 8px; color: var(--text-secondary); font-weight: 500; }
.timeline-step.done .timeline-label,
.timeline-step.active .timeline-label { color: var(--text); font-weight: 600; }
.timeline-line {
  position: absolute; top: 14px; left: 50%; width: 100%; height: 2px;
  background: var(--gray-200); z-index: 0;
}
.timeline-line.filled { background: var(--brand, #0a84ff); }

.cancelled-banner {
  padding: 12px 16px; background: rgba(0,0,0,0.04); border-radius: var(--r-md, 14px);
  font-size: 14px; font-weight: 600; color: var(--gray-500); margin-bottom: 20px; text-align: center;
}

/* Detail grid */
.detail-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
.detail-item { padding: 12px 0; border-bottom: 1px solid var(--gray-100); }
.detail-label { display: block; font-size: 12px; color: var(--text-secondary); margin-bottom: 4px; }
.detail-value { font-size: 15px; font-weight: 500; }
.mono { font-family: 'SF Mono', monospace; font-size: 13px; }
.pay-badge {
  display: inline-block; padding: 3px 10px; border-radius: 999px; font-size: 12px; font-weight: 600;
}
.pay-badge.paid { background: rgba(52,199,89,0.12); color: #1B9E3E; }
.pay-badge.pending { background: rgba(255,159,10,0.12); color: #C77800; }
.pay-badge.cash_due { background: rgba(0,122,255,0.12); color: #006FDD; }

/* Menu */
.menu-section { margin-top: 24px; }
.menu-section h4 { font-size: 15px; margin-bottom: 12px; }
.menu-grid { display: flex; flex-direction: column; gap: 8px; }
.menu-day {
  display: flex; gap: 12px; padding: 10px 14px; background: var(--gray-50);
  border-radius: var(--r-md, 14px); font-size: 14px;
}
.day-name { font-weight: 600; min-width: 40px; }

@media (max-width: 640px) {
  .lookup-card { padding: 28px 20px; }
  .detail-grid { grid-template-columns: 1fr; }
  .timeline-label { font-size: 11px; }
}
</style>

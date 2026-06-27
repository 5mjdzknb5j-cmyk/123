<script setup lang="ts">
import { computed, ref, onMounted } from 'vue'
import { adminApi } from '@/api/admin'
import AdminEChart from '@/components/admin/charts/AdminEChart.vue'

interface StatCard {
  key: string
  label: string
  accent: string
  icon: string
  tone: string
  hint: string
  prefix?: string
  countKey?: string
}

interface DeliveryTrendRow {
  date?: string
  label: string
  total: number
  scheduled: number
  delivered: number
  exceptions: number
  paused: number
}

interface OrderTrendRow {
  date?: string
  label: string
  orders: number
  paid: number
  cashDue: number
  refunded: number
}

interface CycleCapacityRow {
  id?: number
  name?: string
  plan_code?: string
  label: string
  capacity: number
  ordered: number
  usageRate: number
}

const data = ref<any>(null)
const loading = ref(true)
const detailOpen = ref(false)
const detailLoading = ref(false)
const detailRows = ref<any[]>([])
const activeCard = ref<StatCard | null>(null)

const dashboardColors = {
  active: '#2563eb',
  paid: '#10b981',
  waiting: '#f59e0b',
  risk: '#f43f5e',
  weekly: '#2563eb',
  monthly: '#7c3aed',
  neutral: '#64748b',
}

const statCards: StatCard[] = [
  { key: 'total_orders', label: '有效订单', accent: dashboardColors.active, icon: 'fas fa-bag-shopping', tone: 'active', hint: '未取消、未退款' },
  { key: 'revenue_paid', label: '确认收款', accent: dashboardColors.paid, prefix: '$', icon: 'fas fa-dollar-sign', tone: 'paid', hint: '已收款订单' },
  { key: 'cash_due', label: '待收现金', accent: dashboardColors.waiting, prefix: '$', icon: 'fas fa-wallet', tone: 'waiting', hint: '需要确认收款' },
  { key: 'today_refunded_amount', label: '今日退款', accent: dashboardColors.risk, prefix: '$', icon: 'fas fa-rotate-left', tone: 'risk', countKey: 'today_refunded_orders', hint: '今天退款记录' },
  { key: 'weekly_orders', label: '周卡', accent: dashboardColors.weekly, icon: 'fas fa-calendar-week', tone: 'weekly', hint: '所有周卡订单' },
  { key: 'monthly_orders', label: '月卡', accent: dashboardColors.monthly, icon: 'fas fa-crown', tone: 'monthly', hint: '所有月卡订单' },
  { key: 'pending_orders', label: '待确认', accent: dashboardColors.waiting, icon: 'fas fa-clock', tone: 'waiting', hint: '新单待处理' },
  { key: 'active_orders', label: '生效中', accent: dashboardColors.active, icon: 'fas fa-circle-check', tone: 'active', hint: '正在配送' },
  { key: 'exception_orders', label: '异常单', accent: dashboardColors.risk, icon: 'fas fa-triangle-exclamation', tone: 'risk', hint: '需要人工处理' },
]

const statusLabel: Record<string, string> = {
  submitted: '待确认',
  active: '生效中',
  completed: '已完成',
  cancelled: '已取消',
  exception: '异常',
  confirmed: '待确认',
  delivering: '生效中',
}

const payStatusLabel: Record<string, string> = {
  paid: '已收款',
  pending: '待支付',
  cash_due: '现金待收',
  refunded: '已退款',
}

const payMethodLabel: Record<string, string> = {
  stripe: 'Stripe',
  transfer: '转账',
  redeem: '兑换码（现金已收）',
  cash: '现金',
  manual: '手动',
}

const totals = computed(() => data.value?.totals || {})
const charts = computed(() => data.value?.charts || {})

const periodSummaryItems = computed(() => {
  const summary = data.value?.periodSummary || {}
  return [
    { key: 'week', fallbackLabel: '本周', kicker: 'This Week' },
    { key: 'month', fallbackLabel: '本月', kicker: 'This Month' },
    { key: 'total', fallbackLabel: '总计', kicker: 'All Time' },
  ].map((item) => {
    const row = summary[item.key] || {}
    return {
      ...item,
      label: row.label || item.fallbackLabel,
      range: row.range || '-',
      revenue: Number(row.revenue_paid || 0),
      validOrders: Number(row.valid_orders || 0),
      paidOrders: Number(row.paid_orders || 0),
      cashDue: Number(row.cash_due || 0),
      cashDueOrders: Number(row.cash_due_orders || 0),
      refundedAmount: Number(row.refunded_amount || 0),
      redeemOffset: Number(row.redeem_offset || 0),
    }
  })
})

const detailTitle = computed(() => {
  if (!activeCard.value) return '订单明细'
  const raw = Number(data.value?.totals?.[activeCard.value.key] || 0)
  const value = activeCard.value.prefix ? `${activeCard.value.prefix}${money(raw)}` : String(raw)
  return `${activeCard.value.label} · ${value}`
})

const deliveryBars = computed(() => {
  const palette = [dashboardColors.active, dashboardColors.neutral, dashboardColors.neutral, dashboardColors.waiting, dashboardColors.neutral, dashboardColors.paid, dashboardColors.risk]
  return (data.value?.upcoming || []).slice(0, 7).map((row: any, index: number) => ({
    date: row.cycle_start,
    label: formatShortDate(row.cycle_start),
    weekday: weekdayZh(row.cycle_start),
    orders: Number(row.orders || 0),
    color: palette[index % palette.length],
  }))
})

const financeBars = computed(() => {
  const t = totals.value
  return [
    { label: '确认收款', value: Number(t.revenue_paid || 0), color: dashboardColors.paid, hint: '进入有效收入', valueLabel: `$${money(Number(t.revenue_paid || 0))}` },
    { label: '待收现金', value: Number(t.cash_due || 0), color: dashboardColors.waiting, hint: '需要跟进确认', valueLabel: `$${money(Number(t.cash_due || 0))}` },
    { label: '退款金额', value: Number(t.refunded_amount || 0), color: dashboardColors.risk, hint: '已从收入剔除', valueLabel: `$${money(Number(t.refunded_amount || 0))}` },
  ]
})

const financeActualTotal = computed(() => financeBars.value.reduce((sum, row) => sum + row.value, 0))

const orderStructureItems = computed(() => {
  const t = totals.value
  return [
    { label: '待确认', value: Number(t.pending_orders || 0), color: dashboardColors.waiting },
    { label: '生效中', value: Number(t.active_orders || 0), color: dashboardColors.active },
    { label: '已完成', value: Number(t.completed_orders || 0), color: dashboardColors.paid },
    { label: '异常单', value: Number(t.exception_orders || 0), color: dashboardColors.risk },
    { label: '已取消', value: Number(t.cancelled_orders || 0), color: '#94a3b8' },
    { label: '已退款', value: Number(t.refunded_orders || 0), color: dashboardColors.risk },
  ]
})

const todayOps = computed(() => {
  const t = totals.value
  const pending = Number(t.pending_orders || 0)
  const exceptions = Number(t.exception_orders || 0)
  return [
    { label: '今日新单', value: Number(t.today_new_orders || 0), tone: 'active' },
    { label: '今日配送', value: Number(data.value?.todayDelivery?.total || 0), tone: 'paid' },
    { label: '待处理', value: pending + exceptions, tone: pending + exceptions ? 'risk' : 'neutral' },
    { label: '今日退款', value: Number(t.today_refunded_orders || 0), tone: 'waiting' },
  ]
})

const deliveryTrendRows = computed<DeliveryTrendRow[]>(() => {
  const rows = (charts.value.deliveryTrend || []) as any[]
  if (rows.length) {
    return rows.map((row) => ({
      date: row.date,
      label: `${formatShortDate(row.date)} ${weekdayZh(row.date)}`,
      total: Number(row.total || 0),
      scheduled: Number(row.scheduled || 0),
      delivered: Number(row.delivered || 0),
      exceptions: Number(row.exceptions || 0),
      paused: Number(row.paused || 0),
    }))
  }
  return deliveryBars.value.map((row: any) => ({
    date: row.date,
    label: `${row.label} ${row.weekday}`,
    total: row.orders,
    scheduled: row.orders,
    delivered: 0,
    exceptions: 0,
    paused: 0,
  }))
})

const orderTrendRows = computed<OrderTrendRow[]>(() =>
  ((charts.value.orderTrend || []) as any[]).map((row) => ({
    date: row.date,
    label: formatShortDate(row.date),
    orders: Number(row.orders || 0),
    paid: Number(row.paid || 0),
    cashDue: Number(row.cash_due || 0),
    refunded: Number(row.refunded || 0),
  })),
)

const cycleCapacityRows = computed<CycleCapacityRow[]>(() =>
  ((charts.value.cycleCapacity || data.value?.cycles || []) as any[]).map((row) => ({
    ...row,
    label: `${formatShortDate(row.start_date)} ${row.plan_code === 'monthly' ? '月卡' : '周卡'}`,
    capacity: Number(row.capacity || 0),
    ordered: Number(row.ordered_count || 0),
    usageRate: Number(row.usage_rate ?? (row.capacity ? (Number(row.ordered_count || 0) / Number(row.capacity || 1)) * 100 : 0)),
  })),
)

const deliveryPeak = computed(() => {
  const rows = deliveryTrendRows.value
  const emptyPeak: DeliveryTrendRow = { label: '-', total: 0, scheduled: 0, delivered: 0, exceptions: 0, paused: 0 }
  return rows.reduce((peak: DeliveryTrendRow, row: DeliveryTrendRow) => row.total > peak.total ? row : peak, emptyPeak)
})

const deliveryForecastTotal = computed(() => deliveryTrendRows.value.reduce((sum: number, row: DeliveryTrendRow) => sum + row.total, 0))

const operationSignals = computed(() => {
  const t = totals.value
  const pending = Number(t.pending_orders || 0)
  const exceptions = Number(t.exception_orders || 0)
  const cashDue = Number(t.cash_due || 0)
  const peak = deliveryPeak.value
  return [
    {
      label: '配送峰值',
      value: peak.total ? `${peak.total} 餐` : '暂无',
      desc: peak.total ? `${peak.label} 需要重点看路线和备餐` : '还没有未来配送安排',
      tone: 'active',
    },
    {
      label: '待处理',
      value: `${pending + exceptions} 单`,
      desc: pending || exceptions ? '先处理新单和异常，避免影响备餐' : '当前没有待处理订单',
      tone: pending || exceptions ? 'risk' : 'paid',
    },
    {
      label: '待收款',
      value: `$${money(cashDue)}`,
      desc: cashDue ? '现金或转账需要确认后再进入有效统计' : '收款状态健康',
      tone: cashDue ? 'waiting' : 'paid',
    },
  ]
})

const chartPalette = {
  active: dashboardColors.active,
  paid: dashboardColors.paid,
  waiting: dashboardColors.waiting,
  risk: dashboardColors.risk,
  weekly: dashboardColors.weekly,
  monthly: dashboardColors.monthly,
  neutral: dashboardColors.neutral,
}

function baseChartOption(extra: Record<string, any> = {}) {
  return {
    textStyle: {
      fontFamily: '-apple-system, BlinkMacSystemFont, "SF Pro Display", "PingFang SC", "Noto Sans SC", sans-serif',
      color: '#1d1d1f',
    },
    animationDuration: 720,
    animationEasing: 'cubicOut',
    ...extra,
  }
}

const deliveryTrendOption = computed(() => {
  const rows = deliveryTrendRows.value
  return baseChartOption({
    color: [chartPalette.active, chartPalette.neutral, chartPalette.paid, chartPalette.risk],
    tooltip: { trigger: 'axis', confine: true },
    legend: { top: 0, right: 0, itemWidth: 9, itemHeight: 9, textStyle: { color: '#64748b', fontWeight: 700 } },
    grid: { top: 48, right: 18, bottom: 28, left: 34, containLabel: true },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: rows.map((row) => row.label),
      axisLine: { lineStyle: { color: '#e5e7eb' } },
      axisTick: { show: false },
      axisLabel: { color: '#64748b', fontWeight: 700 },
    },
    yAxis: {
      type: 'value',
      minInterval: 1,
      splitLine: { lineStyle: { color: '#eef2f7' } },
      axisLabel: { color: '#94a3b8', fontWeight: 700 },
    },
    series: [
      {
        name: '配送总量',
        type: 'line',
        smooth: true,
        symbol: 'circle',
        symbolSize: 8,
        lineStyle: { width: 3, color: chartPalette.active },
        areaStyle: {
          color: {
            type: 'linear',
            x: 0,
            y: 0,
            x2: 0,
            y2: 1,
            colorStops: [
              { offset: 0, color: 'rgba(37,99,235,0.12)' },
              { offset: 1, color: 'rgba(37,99,235,0.015)' },
            ],
          },
        },
        data: rows.map((row) => row.total),
      },
      { name: '待配送', type: 'bar', stack: 'delivery', barWidth: 12, itemStyle: { borderRadius: [5, 5, 0, 0] }, data: rows.map((row) => row.scheduled) },
      { name: '已完成', type: 'bar', stack: 'delivery', barWidth: 12, data: rows.map((row) => row.delivered) },
      { name: '异常', type: 'bar', stack: 'delivery', barWidth: 12, data: rows.map((row) => row.exceptions) },
    ],
  })
})

const orderPulseOption = computed(() => {
  const rows = orderTrendRows.value
  return baseChartOption({
    color: [chartPalette.active, chartPalette.paid, chartPalette.risk],
    tooltip: { trigger: 'axis', confine: true },
    legend: { top: 0, right: 0, itemWidth: 9, itemHeight: 9, textStyle: { color: '#64748b', fontWeight: 700 } },
    grid: { top: 48, right: 14, bottom: 28, left: 32, containLabel: true },
    xAxis: { type: 'category', data: rows.map((row) => row.label), axisTick: { show: false }, axisLine: { lineStyle: { color: '#e5e7eb' } }, axisLabel: { color: '#64748b', fontWeight: 700 } },
    yAxis: { type: 'value', minInterval: 1, splitLine: { lineStyle: { color: '#eef2f7' } }, axisLabel: { color: '#94a3b8', fontWeight: 700 } },
    series: [
      {
        name: '下单',
        type: 'line',
        smooth: true,
        symbolSize: 7,
        lineStyle: { width: 3 },
        areaStyle: { color: 'rgba(37,99,235,0.08)' },
        data: rows.map((row) => row.orders),
      },
      { name: '已收款', type: 'bar', barWidth: 12, data: rows.map((row) => row.paid), itemStyle: { borderRadius: [6, 6, 0, 0] } },
      { name: '退款', type: 'bar', barWidth: 12, data: rows.map((row) => row.refunded), itemStyle: { borderRadius: [6, 6, 0, 0] } },
    ],
  })
})

const financeHealthOption = computed(() => baseChartOption({
  tooltip: { trigger: 'item', confine: true, formatter: '{b}<br/>${c} ({d}%)' },
  legend: { orient: 'vertical', right: 8, top: 'center', itemWidth: 9, itemHeight: 9, textStyle: { color: '#64748b', fontWeight: 700 } },
  series: [{
    name: '收款结构',
    type: 'pie',
    radius: ['52%', '76%'],
    center: ['36%', '52%'],
    avoidLabelOverlap: true,
    label: { formatter: '{b}\n${c}', color: '#1d1d1f', fontWeight: 800 },
    labelLine: { lineStyle: { color: '#cbd5e1' } },
    itemStyle: { borderColor: '#fff', borderWidth: 4, borderRadius: 8 },
    data: financeBars.value.map((row) => ({ name: row.label, value: row.value, itemStyle: { color: row.color } })),
  }],
}))

const orderStructureOption = computed(() => baseChartOption({
  tooltip: { trigger: 'item', confine: true, formatter: '{b}<br/>{c} 单 ({d}%)' },
  legend: { bottom: 0, itemWidth: 9, itemHeight: 9, textStyle: { color: '#64748b', fontWeight: 700 } },
  series: [{
    name: '订单结构',
    type: 'pie',
    radius: [20, '70%'],
    center: ['50%', '46%'],
    roseType: 'area',
    itemStyle: { borderRadius: 8, borderColor: '#fff', borderWidth: 4 },
    label: { color: '#1d1d1f', fontWeight: 800 },
    data: orderStructureItems.value.map((row) => ({ name: row.label, value: row.value, itemStyle: { color: row.color } })),
  }],
}))

const cycleCapacityOption = computed(() => {
  const rows = cycleCapacityRows.value
  return baseChartOption({
    tooltip: {
      trigger: 'axis',
      confine: true,
      axisPointer: { type: 'shadow' },
      formatter: (params: any[]) => {
        const index = params?.[0]?.dataIndex || 0
        const row = rows[index]
        return `${row?.name || row?.label}<br/>已订 ${row?.ordered || 0} / 容量 ${row?.capacity || 0}<br/>占用 ${money(row?.usageRate || 0)}%`
      },
    },
    grid: { top: 8, right: 28, bottom: 18, left: 84, containLabel: true },
    xAxis: {
      type: 'value',
      max: 100,
      axisLabel: { formatter: '{value}%', color: '#94a3b8', fontWeight: 700 },
      splitLine: { lineStyle: { color: '#eef2f7' } },
    },
    yAxis: {
      type: 'category',
      data: rows.map((row) => row.label),
      axisTick: { show: false },
      axisLine: { show: false },
      axisLabel: { color: '#64748b', fontWeight: 800 },
    },
    series: [{
      name: '容量占用',
      type: 'bar',
      barWidth: 14,
      label: {
        show: true,
        position: 'right',
        color: '#64748b',
        fontWeight: 800,
        formatter: (params: any) => {
          const row = rows[params.dataIndex]
          return `${row?.ordered || 0}/${row?.capacity || 0}`
        },
      },
      itemStyle: { borderRadius: [0, 8, 8, 0] },
      data: rows.map((row) => ({
        value: Math.min(100, row.usageRate),
        itemStyle: { color: row.plan_code === 'monthly' ? chartPalette.monthly : chartPalette.weekly },
      })),
    }],
  })
})

onMounted(async () => {
  const res = await adminApi.getDashboard()
  if (res.ok) data.value = res.data
  loading.value = false
})

function money(v: number) {
  const n = Number(v || 0)
  return Number.isInteger(n) ? String(n) : n.toFixed(2)
}

function formatStatValue(card: StatCard) {
  const raw = Number(totals.value?.[card.key] || 0)
  return card.prefix ? `${card.prefix}${money(raw)}` : String(raw)
}

function formatShortDate(input: string) {
  if (!input) return '-'
  const parts = String(input).slice(0, 10).split('-')
  if (parts.length !== 3) return String(input).slice(5, 10)
  return `${Number(parts[1])}/${Number(parts[2])}`
}

function weekdayZh(input: string) {
  if (!input) return ''
  const date = new Date(`${String(input).slice(0, 10)}T00:00:00`)
  const labels = ['周日', '周一', '周二', '周三', '周四', '周五', '周六']
  return labels[date.getDay()] || ''
}

function todayString() {
  const d = new Date()
  const y = d.getFullYear()
  const m = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')
  return `${y}-${m}-${day}`
}

function orderParamsFor(card: StatCard) {
  if (card.key === 'weekly_orders') return { plan: 'weekly' }
  if (card.key === 'monthly_orders') return { plan: 'monthly' }
  if (card.key === 'pending_orders') return { status: 'submitted' }
  if (card.key === 'active_orders') return { status: 'active' }
  if (card.key === 'exception_orders') return { status: 'exception' }
  if (card.key === 'cash_due') return { pay_status: 'cash_due' }
  if (card.key === 'revenue_paid') return { pay_status: 'paid' }
  if (card.key === 'today_refunded_amount') return { pay_status: 'refunded' }
  return {}
}

function matchesCard(row: any, card: StatCard) {
  if (card.key === 'total_orders') return row.status !== 'cancelled' && row.pay_status !== 'refunded'
  if (card.key === 'revenue_paid') return row.pay_status === 'paid' && !['cancelled', 'exception'].includes(row.status)
  if (card.key === 'cash_due') return row.pay_status === 'cash_due' && row.status !== 'cancelled'
  if (card.key === 'today_refunded_amount') {
    return row.pay_status === 'refunded' && String(row.refunded_at || row.updated_at || row.created_at || '').slice(0, 10) === todayString()
  }
  if (card.key === 'weekly_orders') return row.plan_code === 'weekly' && row.status !== 'cancelled' && row.pay_status !== 'refunded'
  if (card.key === 'monthly_orders') return row.plan_code === 'monthly' && row.status !== 'cancelled' && row.pay_status !== 'refunded'
  if (card.key === 'pending_orders') return row.status === 'submitted'
  if (card.key === 'active_orders') return row.status === 'active'
  if (card.key === 'exception_orders') return row.status === 'exception'
  return true
}

async function openStat(card: StatCard) {
  activeCard.value = card
  detailOpen.value = true
  detailLoading.value = true
  detailRows.value = []
  const res = await adminApi.getOrders(orderParamsFor(card))
  if (res.ok) {
    detailRows.value = (res.data || []).filter((row: any) => !row.parent_order_id && matchesCard(row, card))
  }
  detailLoading.value = false
}
</script>

<template>
  <div class="dashboard-page" v-loading="loading">
      <div class="page-head dashboard-hero">
        <div>
          <span class="hero-kicker">FANSHIFU OPERATIONS</span>
          <h2>今日运营</h2>
          <p>先看收款、待确认、退款、配送和异常。</p>
        </div>
      </div>
    <template v-if="data">
      <div class="ops-strip" aria-label="今日运营摘要">
        <div v-for="item in todayOps" :key="item.label" class="ops-pill" :class="`ops-${item.tone}`">
          <span>{{ item.label }}</span>
          <strong>{{ item.value }}</strong>
        </div>
      </div>

      <div class="period-summary-grid" aria-label="经营金额统计">
        <section
          v-for="item in periodSummaryItems"
          :key="item.key"
          class="period-summary-card"
          :class="`period-${item.key}`"
        >
          <div class="period-head">
            <div>
              <span>{{ item.kicker }}</span>
              <strong>{{ item.label }}</strong>
            </div>
            <em>{{ item.range }}</em>
          </div>
          <div class="period-revenue">
            <span>有效收入</span>
            <strong>${{ money(item.revenue) }}</strong>
          </div>
          <div class="period-metrics">
            <span><b>{{ item.validOrders }}</b> 有效订单</span>
            <span><b>{{ item.paidOrders }}</b> 已收款</span>
            <span><b>${{ money(item.cashDue) }}</b> 待收</span>
            <span><b>${{ money(item.redeemOffset) }}</b> 券抵扣</span>
            <span><b>${{ money(item.refundedAmount) }}</b> 退款</span>
          </div>
        </section>
      </div>

      <div class="stat-grid">
        <button
          v-for="card in statCards"
          :key="card.key"
          class="stat-card"
          type="button"
          :style="{ '--accent': card.accent }"
          @click="openStat(card)"
        >
          <div class="stat-icon" :class="`tone-${card.tone}`">
            <i :class="card.icon"></i>
          </div>
          <div class="stat-copy">
            <div class="stat-label">{{ card.label }}</div>
            <div class="stat-value">
              {{ formatStatValue(card) }}
            </div>
            <span
              v-if="card.key === 'pending_orders' || card.key === 'exception_orders'"
              class="stat-badge"
              :style="{ color: card.accent }"
            >需处理</span>
            <span
              v-else-if="card.countKey && Number(data.totals[card.countKey] || 0)"
              class="stat-badge"
              :style="{ color: card.accent }"
            >{{ data.totals[card.countKey] }} 单</span>
          </div>
          <span class="stat-hint">{{ card.hint }}</span>
        </button>
      </div>

      <div class="insight-grid">
        <section class="insight-card insight-wide insight-chart-main">
          <div class="insight-head">
            <div>
              <span class="insight-kicker">Delivery Forecast</span>
              <h3>未来配送趋势</h3>
            </div>
            <strong>{{ deliveryForecastTotal }} 餐</strong>
          </div>
          <AdminEChart :option="deliveryTrendOption" height="356px" />
        </section>

        <section class="insight-card signal-card">
          <div class="insight-head">
            <div>
              <span class="insight-kicker">Operation Signals</span>
              <h3>运营信号</h3>
            </div>
            <strong>实时</strong>
          </div>
          <div class="signal-list">
            <div
              v-for="signal in operationSignals"
              :key="signal.label"
              class="signal-item"
              :class="`signal-${signal.tone}`"
            >
              <span>{{ signal.label }}</span>
              <strong>{{ signal.value }}</strong>
              <p>{{ signal.desc }}</p>
            </div>
          </div>
        </section>

        <section class="insight-card">
          <div class="insight-head">
            <div>
              <span class="insight-kicker">Order Pulse</span>
              <h3>订单趋势</h3>
            </div>
            <strong>近 14 天</strong>
          </div>
          <AdminEChart :option="orderPulseOption" height="300px" />
        </section>

        <section class="insight-card">
          <div class="insight-head">
            <div>
              <span class="insight-kicker">Payment Health</span>
              <h3>收款结构</h3>
            </div>
            <strong>${{ money(financeActualTotal) }}</strong>
          </div>
          <AdminEChart :option="financeHealthOption" height="300px" />
        </section>

        <section class="insight-card">
          <div class="insight-head">
            <div>
              <span class="insight-kicker">Order Mix</span>
              <h3>订单结构</h3>
            </div>
            <strong>{{ data.totals.total_orders || 0 }} 单</strong>
          </div>
          <AdminEChart :option="orderStructureOption" height="300px" />
        </section>

        <section class="insight-card insight-compact">
          <div class="insight-head">
            <div>
              <span class="insight-kicker">Cycle Capacity</span>
              <h3>周期容量</h3>
            </div>
            <strong>开放周期</strong>
          </div>
          <AdminEChart :option="cycleCapacityOption" height="300px" />
        </section>
      </div>

      <el-row :gutter="16" class="dashboard-tables">
        <el-col :xs="24" :md="12">
          <el-card>
            <template #header><span class="card-title">近期配送日</span></template>
            <el-table :data="data.upcoming" size="small" stripe>
              <el-table-column prop="cycle_start" label="配送日期" />
              <el-table-column prop="orders" label="配送人数" />
            </el-table>
          </el-card>
        </el-col>
        <el-col :xs="24" :md="12">
          <el-card>
            <template #header><span class="card-title">开放周期</span></template>
            <el-table :data="data.cycles" size="small" stripe>
              <el-table-column prop="name" label="名称" />
              <el-table-column prop="plan_code" label="套餐" width="80" />
              <el-table-column prop="start_date" label="开始" />
              <el-table-column label="已订/容量" width="100">
                <template #default="{ row }">{{ row.ordered_count }} / {{ row.capacity }}</template>
              </el-table-column>
            </el-table>
          </el-card>
        </el-col>
      </el-row>

      <el-drawer
        v-model="detailOpen"
        :title="detailTitle"
        size="760px"
        append-to-body
        class="dashboard-detail-drawer"
      >
        <div v-if="activeCard" class="drawer-subhead">
          <span>{{ activeCard.hint }}</span>
          <strong>共 {{ detailRows.length }} 单</strong>
        </div>
        <el-table
          :data="detailRows"
          v-loading="detailLoading"
          stripe
          size="small"
          max-height="calc(100vh - 190px)"
          empty-text="暂无对应订单"
        >
          <el-table-column label="订单" min-width="150">
            <template #default="{ row }">
              <div class="order-cell">
                <strong>{{ row.order_no }}</strong>
                <span>{{ row.created_at?.slice(0, 16) || '-' }}</span>
              </div>
            </template>
          </el-table-column>
          <el-table-column label="客户 / 地址" min-width="210">
            <template #default="{ row }">
              <div class="order-cell">
                <strong>{{ row.customer_name || '-' }}</strong>
                <span>{{ row.phone || '-' }}</span>
                <small>{{ [row.suburb, row.address].filter(Boolean).join(', ') || '-' }}</small>
              </div>
            </template>
          </el-table-column>
          <el-table-column label="套餐" width="120">
            <template #default="{ row }">{{ row.plan_name || row.plan_code || '-' }}</template>
          </el-table-column>
          <el-table-column label="金额 / 收款" width="150">
            <template #default="{ row }">
              <div class="order-cell">
                <strong>${{ money(row.amount) }}</strong>
                <span>{{ payStatusLabel[row.pay_status] || row.pay_status || '-' }}</span>
                <small>{{ payMethodLabel[row.pay_method] || row.pay_method || '-' }}</small>
                <small v-if="row.pay_status === 'refunded'">
                  退款 ${{ money(row.refund_amount || row.amount) }} · {{ String(row.refunded_at || row.updated_at || '').replace('T', ' ').slice(0, 16) || '-' }}
                </small>
              </div>
            </template>
          </el-table-column>
          <el-table-column label="状态" width="100">
            <template #default="{ row }">{{ statusLabel[row.status] || row.status || '-' }}</template>
          </el-table-column>
        </el-table>
      </el-drawer>
    </template>
  </div>
</template>

<style scoped>
.dashboard-page {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.dashboard-hero {
  min-height: 78px;
  align-items: center;
  padding: 14px 16px;
  border: 1px solid rgba(15, 23, 42, 0.08);
  border-radius: 16px;
  background:
    linear-gradient(180deg, rgba(255,255,255,0.99), rgba(249,250,252,0.96));
  box-shadow:
    0 1px 2px rgba(16, 24, 40, 0.04),
    0 4px 14px rgba(16, 24, 40, 0.035);
  position: relative;
  overflow: hidden;
}

.dashboard-hero::before {
  content: '';
  position: absolute;
  inset: 0;
  background:
    linear-gradient(90deg, rgba(37, 99, 235, 0.055), transparent 30%),
    linear-gradient(180deg, rgba(255,255,255,0.78), transparent 52%);
  pointer-events: none;
}

.dashboard-hero > * {
  position: relative;
  z-index: 1;
}

.hero-kicker {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 6px;
  color: #2563eb;
  font-family: "Avenir Next", "SF Pro Text", Inter, system-ui, sans-serif;
  font-size: 11px;
  font-weight: 760;
  letter-spacing: 0.12em;
}

.hero-kicker::before {
  content: '';
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: #2563eb;
  box-shadow: 0 0 0 5px rgba(37, 99, 235, 0.12);
}

.page-head h2 {
  margin: 0 0 4px;
  font-size: clamp(22px, 2.6vw, 28px);
  line-height: 1.05;
  font-weight: 780;
  letter-spacing: -0.025em;
}

.page-head p {
  margin: 0;
  max-width: 520px;
  font-size: 13px;
  font-weight: 520;
  color: var(--text-secondary);
}

.ops-strip {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 12px;
}

.ops-pill {
  min-height: 68px;
  display: grid;
  align-content: center;
  gap: 12px;
  padding: 14px 16px;
  border: 1px solid var(--admin-border, rgba(15, 23, 42, 0.08));
  border-radius: 16px;
  background:
    linear-gradient(180deg, rgba(255,255,255,0.98), rgba(250,251,253,0.94));
  box-shadow:
    0 1px 2px rgba(16, 24, 40, 0.035),
    0 6px 18px rgba(16, 24, 40, 0.035);
  position: relative;
  overflow: hidden;
}

.ops-pill::after {
  content: '';
  position: absolute;
  inset: auto 16px 14px 16px;
  height: 2px;
  border-radius: 999px;
  background: color-mix(in srgb, var(--ops-color) 70%, transparent);
  opacity: 0.18;
}

.ops-pill span {
  color: var(--text-secondary);
  font-size: 12px;
  font-weight: 680;
}

.ops-pill strong {
  color: var(--ops-color);
  font-size: 25px;
  font-weight: 780;
  line-height: 1;
  letter-spacing: -0.04em;
}

.ops-active { --ops-color: #2563eb; }
.ops-paid { --ops-color: #10b981; }
.ops-waiting { --ops-color: #f59e0b; }
.ops-risk { --ops-color: #f43f5e; }
.ops-neutral { --ops-color: #64748b; }

.period-summary-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 14px;
}

.period-summary-card {
  border: 1px solid rgba(15, 23, 42, 0.08);
  border-radius: 18px;
  padding: 18px;
  background:
    linear-gradient(180deg, rgba(255, 255, 255, 0.99), rgba(249, 250, 252, 0.96));
  box-shadow:
    0 1px 2px rgba(16, 24, 40, 0.035),
    0 10px 24px rgba(16, 24, 40, 0.04);
  position: relative;
  overflow: hidden;
}

.period-summary-card::before {
  content: '';
  position: absolute;
  inset: 0 0 auto;
  height: 3px;
  background: var(--period-accent);
  opacity: 0.88;
}

.period-week { --period-accent: #2563eb; }
.period-month { --period-accent: #7c3aed; }
.period-total { --period-accent: #0f766e; }

.period-head {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  align-items: flex-start;
}

.period-head div {
  display: grid;
  gap: 5px;
}

.period-head span {
  color: var(--period-accent);
  font-family: "Avenir Next", "SF Pro Text", Inter, system-ui, sans-serif;
  font-size: 10px;
  font-weight: 760;
  letter-spacing: 0.11em;
  text-transform: uppercase;
}

.period-head strong {
  color: #111827;
  font-size: 18px;
  font-weight: 820;
  letter-spacing: -0.02em;
}

.period-head em {
  color: var(--text-muted);
  font-style: normal;
  font-size: 12px;
  font-weight: 650;
  line-height: 1.35;
  text-align: right;
}

.period-revenue {
  display: grid;
  gap: 8px;
  margin-top: 18px;
}

.period-revenue span {
  color: var(--text-secondary);
  font-size: 12px;
  font-weight: 680;
}

.period-revenue strong {
  color: #111827;
  font-size: clamp(30px, 3vw, 42px);
  font-weight: 830;
  line-height: 0.95;
  letter-spacing: -0.055em;
}

.period-metrics {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 18px;
}

.period-metrics span {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  min-height: 28px;
  padding: 6px 9px;
  border-radius: 999px;
  background: rgba(248, 250, 252, 0.92);
  box-shadow: inset 0 0 0 1px rgba(15, 23, 42, 0.055);
  color: var(--text-secondary);
  font-size: 12px;
  font-weight: 650;
}

.period-metrics b {
  color: #111827;
  font-weight: 820;
}

.stat-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 14px;
}

@media (max-width: 1400px) {
  .stat-grid { grid-template-columns: repeat(3, 1fr); }
}

@media (max-width: 900px) {
  .stat-grid { grid-template-columns: repeat(2, 1fr); }
}

.stat-card {
  text-align: left;
  cursor: pointer;
  border: 1px solid var(--admin-border, rgba(15, 23, 42, 0.08));
  border-radius: 16px;
  padding: 18px;
  min-height: 124px;
  display: grid;
  align-items: start;
  gap: 16px;
  background: linear-gradient(180deg, rgba(255,255,255,0.99), rgba(250,251,253,0.96));
  box-shadow:
    0 1px 2px rgba(16, 24, 40, 0.035),
    0 6px 18px rgba(16, 24, 40, 0.035);
  position: relative;
  overflow: hidden;
  appearance: none;
  transition: transform 260ms var(--ease-out), border-color 260ms var(--ease-out), box-shadow 260ms var(--ease-out), background 260ms var(--ease-out);
}

.stat-card::before {
  content: none;
}

.stat-card::after {
  content: none;
}

.stat-card:hover {
  transform: translateY(-1px);
  border-color: var(--admin-border-strong, rgba(15, 23, 42, 0.12));
  box-shadow:
    0 1px 2px rgba(16, 24, 40, 0.04),
    0 10px 28px rgba(16, 24, 40, 0.055);
}

.stat-card:focus-visible {
  outline: 3px solid color-mix(in srgb, var(--accent) 16%, transparent);
  outline-offset: 2px;
}

.stat-icon {
  position: absolute;
  top: 16px;
  right: 16px;
  width: 36px;
  height: 36px;
  display: grid;
  place-items: center;
  border-radius: 11px;
  font-size: 15px;
  z-index: 1;
}

.tone-active { background: #eff6ff; color: #2563eb; }
.tone-paid { background: #ecfdf5; color: #10b981; }
.tone-waiting { background: #fffbeb; color: #f59e0b; }
.tone-risk { background: #fff1f2; color: #f43f5e; }
.tone-weekly { background: #eff6ff; color: #2563eb; }
.tone-monthly { background: #f5f3ff; color: #7c3aed; }

.stat-copy {
  min-width: 0;
  position: relative;
  z-index: 1;
  display: grid;
  gap: 7px;
  padding-right: 42px;
  padding-bottom: 24px;
}

.stat-value {
  color: #111827;
  font-size: clamp(28px, 3vw, 36px);
  font-weight: 800;
  line-height: 1;
  letter-spacing: -0.04em;
}

.stat-label {
  font-size: 13px;
  color: var(--text-secondary);
  font-weight: 720;
  position: relative;
  z-index: 1;
}

.stat-badge {
  padding: 4px 8px;
  border-radius: 999px;
  background: rgba(248, 250, 252, 0.92);
  font-size: 12px;
  font-weight: 700;
  z-index: 1;
  justify-self: start;
  width: fit-content;
  box-shadow: inset 0 0 0 1px rgba(15, 23, 42, 0.06);
}

.stat-hint {
  position: absolute;
  left: 18px;
  right: 18px;
  bottom: 14px;
  color: var(--text-muted);
  font-size: 12px;
  font-weight: 600;
  z-index: 1;
}

.insight-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.34fr) minmax(340px, 0.66fr);
  gap: 18px;
}

.insight-card {
  border: 1px solid var(--admin-border, rgba(15, 23, 42, 0.08));
  border-radius: 22px;
  background:
    linear-gradient(180deg, rgba(255,255,255,0.99), rgba(250,251,253,0.96));
  box-shadow:
    0 1px 2px rgba(16, 24, 40, 0.035),
    0 14px 36px rgba(16, 24, 40, 0.045);
  padding: 22px;
  overflow: hidden;
  position: relative;
}

.insight-wide,
.insight-compact,
.signal-card {
  min-width: 0;
}

.insight-chart-main {
  background:
    radial-gradient(circle at 12% 6%, rgba(37, 99, 235, 0.10), transparent 28%),
    linear-gradient(180deg, rgba(255,255,255,0.99), rgba(250,251,253,0.96));
}

.signal-card {
  background:
    linear-gradient(180deg, rgba(248,250,252,0.98), rgba(255,255,255,0.96));
  border-color: var(--admin-border, rgba(15, 23, 42, 0.08));
  color: var(--text);
}

.signal-card .insight-kicker,
.signal-card .insight-head strong {
  color: var(--text-muted);
}

.signal-card .insight-head h3 {
  color: var(--text);
}

.signal-card .insight-head strong {
  background: #f8fafc;
}

.signal-list {
  display: grid;
  gap: 12px;
}

.signal-item {
  padding: 16px;
  border-radius: 16px;
  background:
    linear-gradient(180deg, rgba(255,255,255,0.96), rgba(248,250,252,0.88));
  border: 1px solid rgba(15, 23, 42, 0.06);
  position: relative;
  overflow: hidden;
}

.signal-item::before {
  content: '';
  position: absolute;
  inset: 0 auto 0 0;
  width: 4px;
  background: var(--signal-color);
  border-radius: 999px;
}

.signal-item span {
  display: block;
  color: var(--text-muted);
  font-size: 12px;
  font-weight: 650;
}

.signal-item strong {
  display: block;
  margin-top: 7px;
  color: var(--text);
  font-size: 25px;
  font-weight: 780;
  line-height: 1;
}

.signal-item p {
  margin: 9px 0 0;
  color: var(--text-secondary);
  font-size: 12px;
  font-weight: 560;
  line-height: 1.55;
}

.signal-active { --signal-color: #409EFF; }
.signal-paid { --signal-color: #67C23A; }
.signal-risk { --signal-color: #F56C6C; }
.signal-waiting { --signal-color: #E6A23C; }

.insight-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
  margin-bottom: 20px;
}

.insight-kicker {
  display: block;
  color: var(--text-muted);
  font-family: "Avenir Next", "SF Pro Text", Inter, system-ui, sans-serif;
  font-size: 11px;
  font-weight: 680;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}

.insight-head h3 {
  margin: 5px 0 0;
  font-size: 21px;
  font-weight: 800;
  letter-spacing: -0.025em;
}

.insight-head strong {
  padding: 7px 11px;
  border-radius: 999px;
  background: #f3f6fb;
  color: var(--text);
  font-size: 13px;
  font-weight: 680;
  white-space: nowrap;
}

.dashboard-tables {
  margin-top: 2px;
  row-gap: 16px;
}

.card-title {
  font-size: 16px;
  font-weight: 850;
  color: #1D1D1F;
}

.drawer-subhead {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  margin: 0 0 14px;
  padding: 12px 14px;
  border: 1px solid var(--line);
  border-radius: 14px;
  background: var(--gray-50);
  color: var(--text-secondary);
  font-size: 13px;
  font-weight: 750;
}

.drawer-subhead strong {
  color: var(--text);
}

.order-cell {
  display: flex;
  flex-direction: column;
  gap: 3px;
  min-width: 0;
}

.order-cell strong {
  color: var(--text);
  font-weight: 850;
}

.order-cell span,
.order-cell small {
  color: var(--text-secondary);
  font-size: 12px;
  line-height: 1.35;
}

@media (max-width: 640px) {
  .dashboard-hero {
    min-height: auto;
    align-items: stretch;
    padding: 16px;
    border-radius: 16px;
  }
  .page-head h2 {
    font-size: 28px;
  }
  .ops-strip { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; }
  .ops-pill { min-height: 66px; padding: 14px; border-radius: 16px; }
  .ops-pill strong { font-size: 24px; }
  .period-summary-grid { grid-template-columns: 1fr; gap: 12px; }
  .period-summary-card { padding: 16px; border-radius: 16px; }
  .period-head { align-items: flex-start; }
  .period-revenue { margin-top: 16px; }
  .period-revenue strong { font-size: 34px; }
  .stat-grid { grid-template-columns: 1fr; gap: 14px; }
  .stat-card { min-height: 112px; padding: 18px; border-radius: 16px; }
  .stat-value { font-size: 32px; }
  .insight-grid { grid-template-columns: 1fr; }
  .insight-card { padding: 18px; border-radius: 20px; }
  .insight-head h3 { font-size: 18px; }
}

@media (min-width: 641px) and (max-width: 1100px) {
  .ops-strip { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .period-summary-grid { grid-template-columns: 1fr; }
  .insight-grid { grid-template-columns: 1fr; }
}
</style>

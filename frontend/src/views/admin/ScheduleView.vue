<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { adminApi } from '@/api/admin'
import { ElMessage, ElMessageBox } from 'element-plus'

const loading = ref(false)
const weekStart = ref('')
const board = ref<any>({ dates: [], rows: [] })
const selectedDay = ref<any>(null)
const showDayDetail = ref(false)

const statusLabels: Record<string, string> = {
  scheduled: '要送',
  delivered: '已完成',
  paused: '暂停',
  cancelled: '取消',
  exception: '异常',
}

const statusTypes: Record<string, string> = {
  scheduled: 'primary',
  delivered: 'success',
  paused: 'warning',
  cancelled: 'info',
  exception: 'danger',
}

const activeRows = computed(() => board.value.rows || [])
const unpaidCount = computed(() => activeRows.value.filter((r: any) => r.pay_status !== 'paid').length)
const exceptionCount = computed(() => activeRows.value.filter((r: any) => r.exception).length)
const scheduledDayCount = computed(() =>
  activeRows.value.reduce((sum: number, row: any) => {
    return sum + Object.values(row.days || {}).filter((d: any) => d.status === 'scheduled').length
  }, 0),
)
const deliveredDayCount = computed(() =>
  activeRows.value.reduce((sum: number, row: any) => {
    return sum + Object.values(row.days || {}).filter((d: any) => d.status === 'delivered').length
  }, 0),
)
const pausedDayCount = computed(() =>
  activeRows.value.reduce((sum: number, row: any) => {
    return sum + Object.values(row.days || {}).filter((d: any) => d.status === 'paused').length
  }, 0),
)

const daySummaries = computed(() => {
  return (board.value.dates || []).map((d: any) => {
    const statuses = activeRows.value
      .map((row: any) => row.days?.[d.date]?.status)
      .filter(Boolean)
    return {
      ...d,
      total: statuses.length,
      scheduled: statuses.filter((s: string) => s === 'scheduled').length,
      delivered: statuses.filter((s: string) => s === 'delivered').length,
      paused: statuses.filter((s: string) => s === 'paused').length,
      exception: statuses.filter((s: string) => s === 'exception').length,
    }
  })
})

const weekRangeText = computed(() => {
  const start = parseDate(board.value.week_start || weekStart.value)
  if (!start) return ''
  return `${fmtDate(start)} - ${fmtDate(addDays(start, 4))}`
})

const selectedDayRows = computed(() => {
  const date = selectedDay.value?.date
  if (!date) return []
  return activeRows.value
    .filter((row: any) => row.days?.[date])
    .map((row: any) => ({
      ...row,
      day: row.days[date],
      day_status: row.days[date].status,
    }))
})

const payStatusLabels: Record<string, string> = {
  paid: '已收款',
  pending: '待支付',
  cash_due: '现金待收',
  refunded: '已退款',
}

function fmtDate(d: Date) {
  const y = d.getFullYear()
  const m = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')
  return `${y}-${m}-${day}`
}

function parseDate(value?: string | null) {
  if (!value) return null
  const parts = String(value).slice(0, 10).split('-').map(Number)
  if (parts.length !== 3 || parts.some(Number.isNaN)) return null
  const [year, month, day] = parts as [number, number, number]
  return new Date(year, month - 1, day)
}

function addDays(d: Date, days: number) {
  const copy = new Date(d)
  copy.setDate(copy.getDate() + days)
  return copy
}

function currentMondayDate() {
  const d = new Date()
  const day = d.getDay() || 7
  d.setDate(d.getDate() - day + 1)
  d.setHours(0, 0, 0, 0)
  return d
}

function currentMonday() {
  return fmtDate(currentMondayDate())
}

function defaultWeekStart() {
  const day = new Date().getDay()
  return day === 0 || day === 6 ? fmtDate(addDays(currentMondayDate(), 7)) : currentMonday()
}

function setQuickWeek(target: 'current' | 'next') {
  weekStart.value = fmtDate(target === 'current' ? currentMondayDate() : addDays(currentMondayDate(), 7))
  fetchBoard()
}

function moveWeek(offset: number) {
  const base = parseDate(weekStart.value) || currentMondayDate()
  weekStart.value = fmtDate(addDays(base, offset * 7))
  fetchBoard()
}

function rowCycleText(row: any) {
  if (row.cycle_name) return row.cycle_name
  return `${row.cycle_start || '-'} ~ ${row.cycle_end || '-'}`
}

function dayShort(date: string) {
  return date?.slice(5) || ''
}

function openDayDetail(day: any) {
  selectedDay.value = day
  showDayDetail.value = true
}

async function fetchBoard() {
  loading.value = true
  const res = await adminApi.getWeekBoard(weekStart.value || undefined)
  if (res.ok) {
    board.value = res.data
    weekStart.value = res.data.week_start
  } else {
    ElMessage.error(res.msg || '加载失败')
  }
  loading.value = false
}

async function changeDayStatus(day: any, status: string) {
  const body: any = { status }
  if (status === 'exception') {
    try {
      const reason = await ElMessageBox.prompt('填写异常原因', '标记异常', {
        inputPlaceholder: '例如地址不完整、客户临时改地址',
        confirmButtonText: '保存',
        cancelButtonText: '取消',
      })
      body.exception_reason = reason.value
    } catch {
      await fetchBoard()
      return
    }
  }
  const res = await adminApi.updateDeliveryDay(day.id, body)
  if (res.ok) {
    ElMessage.success('已更新')
    await fetchBoard()
  } else {
    ElMessage.error(res.msg || '更新失败')
  }
}

onMounted(() => {
  weekStart.value = defaultWeekStart()
  fetchBoard()
})
</script>

<template>
  <div class="schedule-page">
    <div class="page-head">
      <div>
        <h2>周配送看板</h2>
        <p>按客户和工作日查看要送、已送、暂停和异常。点击某一天，可以看当天要送的客户名单。</p>
        <strong v-if="weekRangeText" class="week-range">{{ weekRangeText }}</strong>
      </div>
      <div class="toolbar">
        <el-button @click="moveWeek(-1)">上一周</el-button>
        <el-button @click="setQuickWeek('current')">本周</el-button>
        <el-button type="primary" plain @click="setQuickWeek('next')">下周</el-button>
        <el-button @click="moveWeek(1)">下一周</el-button>
        <el-date-picker v-model="weekStart" value-format="YYYY-MM-DD" placeholder="选择任意日期" />
        <el-button type="primary" @click="fetchBoard">查询</el-button>
      </div>
    </div>

    <div class="schedule-stats">
      <div class="schedule-stat">
        <span>本周客户</span>
        <strong>{{ activeRows.length }}</strong>
      </div>
      <div class="schedule-stat">
        <span>待配送日</span>
        <strong>{{ scheduledDayCount }}</strong>
      </div>
      <div class="schedule-stat">
        <span>已完成日</span>
        <strong>{{ deliveredDayCount }}</strong>
      </div>
      <div class="schedule-stat warn">
        <span>暂停日</span>
        <strong>{{ pausedDayCount }}</strong>
      </div>
      <div class="schedule-stat warn">
        <span>待收款</span>
        <strong>{{ unpaidCount }}</strong>
      </div>
      <div class="schedule-stat danger">
        <span>异常</span>
        <strong>{{ exceptionCount }}</strong>
      </div>
    </div>

    <div class="daily-strip">
      <button v-for="d in daySummaries" :key="d.date" type="button" class="daily-card" @click="openDayDetail(d)">
        <span>{{ d.label }} {{ dayShort(d.date) }}</span>
        <strong>{{ d.total }} 单</strong>
        <small>待送 {{ d.scheduled }} · 已完成 {{ d.delivered }} · 暂停 {{ d.paused }}</small>
        <em>查看名单</em>
      </button>
    </div>

    <el-table :data="activeRows" v-loading="loading" stripe size="small" row-key="order_id">
      <el-table-column prop="customer_name" label="客户" width="100" />
      <el-table-column prop="phone" label="电话" width="120" />
      <el-table-column prop="plan_name" label="套餐" min-width="120" />
      <el-table-column label="配送周期" min-width="140">
        <template #default="{ row }">
          <span class="cycle-text">{{ rowCycleText(row) }}</span>
        </template>
      </el-table-column>
      <el-table-column prop="pay_status" label="收款" width="90">
        <template #default="{ row }">
          <el-tag :type="row.pay_status === 'paid' ? 'success' : 'warning'" size="small">
            {{ payStatusLabels[row.pay_status] || '待收款' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column
        v-for="d in board.dates"
        :key="d.date"
        :label="`${d.label} ${d.date.slice(5)}`"
        min-width="128"
      >
        <template #default="{ row }">
          <div v-if="row.days[d.date]" class="day-cell">
            <el-tag :type="statusTypes[row.days[d.date].status] as any" size="small">
              {{ statusLabels[row.days[d.date].status] || row.days[d.date].status }}
            </el-tag>
            <el-dropdown size="small" @command="(v: string) => changeDayStatus(row.days[d.date], v)">
              <button class="day-change">更改</button>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item command="scheduled">要送</el-dropdown-item>
                  <el-dropdown-item command="delivered">已完成</el-dropdown-item>
                  <el-dropdown-item command="paused">暂停并顺延</el-dropdown-item>
                  <el-dropdown-item command="cancelled">取消当天</el-dropdown-item>
                  <el-dropdown-item command="exception">异常</el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
          </div>
          <span v-else class="muted">-</span>
        </template>
      </el-table-column>
      <el-table-column prop="progress" label="进度" width="90" />
      <el-table-column prop="exception" label="异常" min-width="140">
        <template #default="{ row }">
          <el-tag v-if="row.exception" type="danger" size="small">{{ row.exception }}</el-tag>
          <span v-else class="muted">无</span>
        </template>
      </el-table-column>
    </el-table>

    <div class="legend">
      <el-tag v-for="(label, key) in statusLabels" :key="key" :type="statusTypes[key] as any" size="small">
        {{ label }}
      </el-tag>
    </div>

    <el-dialog v-model="showDayDetail" :title="`${selectedDay?.label || ''} ${selectedDay?.date || ''} 配送名单`" width="760">
      <div class="day-dialog-summary">
        <span>共 {{ selectedDayRows.length }} 单</span>
        <span>待送 {{ selectedDay?.scheduled || 0 }}</span>
        <span>已完成 {{ selectedDay?.delivered || 0 }}</span>
        <span>暂停 {{ selectedDay?.paused || 0 }}</span>
      </div>
      <el-table :data="selectedDayRows" size="small" stripe empty-text="这一天暂无配送">
        <el-table-column prop="customer_name" label="客户" width="100" />
        <el-table-column prop="phone" label="电话" width="120" />
        <el-table-column prop="suburb" label="区域" width="110" />
        <el-table-column prop="plan_name" label="套餐" min-width="120" />
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="statusTypes[row.day_status] as any" size="small">
              {{ statusLabels[row.day_status] || row.day_status }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="progress" label="进度" width="80" />
        <el-table-column label="操作" width="110">
          <template #default="{ row }">
            <el-dropdown size="small" @command="(v: string) => changeDayStatus(row.day, v)">
              <button class="day-change">更改</button>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item command="scheduled">要送</el-dropdown-item>
                  <el-dropdown-item command="delivered">已完成</el-dropdown-item>
                  <el-dropdown-item command="paused">暂停并顺延</el-dropdown-item>
                  <el-dropdown-item command="cancelled">取消当天</el-dropdown-item>
                  <el-dropdown-item command="exception">异常</el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
          </template>
        </el-table-column>
      </el-table>
    </el-dialog>
  </div>
</template>

<style scoped>
.schedule-page {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.page-head {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  align-items: flex-end;
}

.page-head h2 {
  margin: 0 0 6px;
}

.page-head p {
  margin: 0;
  color: #6b7280;
  font-size: 13px;
}

.week-range {
  display: inline-block;
  margin-top: 8px;
  color: var(--brand);
  font-size: 14px;
}

.toolbar {
  display: flex;
  gap: 10px;
  align-items: center;
  flex-wrap: wrap;
}

.schedule-stats {
  display: grid;
  grid-template-columns: repeat(6, 1fr);
  gap: 12px;
}

.schedule-stat {
  background: #fff;
  border: 1px solid var(--line);
  border-radius: var(--r-lg);
  padding: 16px;
  box-shadow: var(--shadow-xs);
}

.schedule-stat span {
  display: block;
  color: var(--text-secondary);
  font-size: 12px;
  font-weight: 600;
}

.schedule-stat strong {
  display: block;
  margin-top: 8px;
  font-size: 28px;
  line-height: 1;
  color: var(--text);
}

.schedule-stat.warn strong { color: var(--c-health); }
.schedule-stat.danger strong { color: var(--c-cutoff); }

.daily-strip {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: 12px;
}

.daily-card {
  appearance: none;
  text-align: left;
  padding: 13px 14px;
  border-radius: var(--r-lg);
  border: 1px solid var(--line);
  background: #fff;
  box-shadow: var(--shadow-xs);
  cursor: pointer;
  transition: transform var(--motion-fast), border-color var(--motion-fast), box-shadow var(--motion-fast);
}

.daily-card:hover {
  transform: translateY(-1px);
  border-color: rgba(47, 128, 237, 0.28);
  box-shadow: 0 12px 28px rgba(15, 23, 42, 0.08);
}

.daily-card span,
.daily-card small {
  display: block;
  color: #6b7280;
  font-size: 12px;
  font-weight: 700;
}

.daily-card strong {
  display: block;
  margin: 7px 0 4px;
  color: var(--text);
  font-size: 22px;
}

.daily-card em {
  display: block;
  margin-top: 7px;
  color: var(--brand);
  font-size: 12px;
  font-style: normal;
  font-weight: 850;
}

.day-dialog-summary {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 12px;
}

.day-dialog-summary span {
  padding: 6px 10px;
  border-radius: 999px;
  background: #f5f7fb;
  color: #4b5563;
  font-size: 12px;
  font-weight: 800;
}

.cycle-text {
  color: var(--text);
  font-size: 12px;
  font-weight: 700;
}

.day-cell {
  display: flex;
  align-items: center;
  gap: 8px;
}

.day-change {
  border: none;
  background: transparent;
  color: var(--brand);
  font-size: 12px;
  font-weight: 800;
  cursor: pointer;
  padding: 2px 0;
}

.day-change:hover {
  text-decoration: underline;
}

.muted {
  color: #9ca3af;
  font-size: 12px;
}

.legend {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

@media (max-width: 900px) {
  .page-head {
    align-items: flex-start;
    flex-direction: column;
  }
  .schedule-stats,
  .daily-strip { grid-template-columns: repeat(2, 1fr); }
}
</style>

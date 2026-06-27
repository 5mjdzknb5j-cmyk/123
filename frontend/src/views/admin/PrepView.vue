<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { adminApi } from '@/api/admin'

const date = ref('')
const data = ref<any>(null)
const dishSearch = ref('')
const dayNames = ['周一', '周二', '周三', '周四', '周五']

function formatDate(d: Date) {
  const y = d.getFullYear()
  const m = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')
  return `${y}-${m}-${day}`
}

function nextBusinessDate() {
  const d = new Date()
  while (d.getDay() === 0 || d.getDay() === 6) {
    d.setDate(d.getDate() + 1)
  }
  return formatDate(d)
}

function formatShortDate(value?: string) {
  if (!value) return '-'
  const [, month, day] = value.split('-')
  return `${month}/${day}`
}

function dayLabel(row: any) {
  return `${dayNames[row.day_index] || ''} ${formatShortDate(row.date)}`
}

const selectedMenu = computed(() => data.value?.daily?.[0] || null)
const weekDays = computed(() => data.value?.weekDays || [])
const selectedCustomers = computed(() => data.value?.customers || [])
const filteredWeekDays = computed(() => {
  const keyword = dishSearch.value.trim().toLowerCase()
  if (!keyword) return weekDays.value
  return weekDays.value.filter((day: any) => {
    return [day.date, dayLabel(day), day.dish1, day.dish2, day.side]
      .filter(Boolean)
      .some((value) => String(value).toLowerCase().includes(keyword))
  })
})

async function fetch() {
  if (!date.value) date.value = nextBusinessDate()
  const res = await adminApi.getPrepSummary(date.value)
  if (res.ok) data.value = res.data
}

async function selectDate(value: string) {
  date.value = value
  await fetch()
}

onMounted(() => {
  date.value = nextBusinessDate()
  fetch()
})
</script>

<template>
  <div class="prep-page">
    <div class="page-head">
      <div>
        <h2>备餐统计</h2>
        <p>按一周菜单和生效配送日计算：每天多少人、每道菜多少份、米饭和饮品默认份数。</p>
      </div>
    </div>

    <div class="toolbar-card prep-toolbar">
      <el-date-picker v-model="date" value-format="YYYY-MM-DD" placeholder="选择备餐日期" @change="fetch" />
      <el-input v-model="dishSearch" placeholder="搜日期或菜名，例如 三杯鸡 / 06/01" clearable class="dish-search" />
      <el-button type="primary" @click="fetch">查询</el-button>
    </div>

    <template v-if="data">
      <section class="week-panel">
        <div class="section-title">
          <div>
            <strong>本周备餐总览</strong>
            <span>{{ data.weekStart }} 至 {{ data.weekEnd }}</span>
          </div>
          <em>点击某一天查看客户明细</em>
        </div>

        <div class="week-grid" v-if="filteredWeekDays.length">
          <button
            v-for="day in filteredWeekDays"
            :key="day.date"
            class="day-card"
            :class="{ active: day.date === data.date }"
            @click="selectDate(day.date)"
          >
            <span class="day-label">{{ dayLabel(day) }}</span>
            <strong>{{ day.persons }} 餐</strong>
            <div class="dish-lines">
              <span>{{ day.dish1 }} × {{ day.dish1_count }}</span>
              <span>{{ day.dish2 }} × {{ day.dish2_count }}</span>
            </div>
            <small>米饭 {{ day.rice }} 份 · 饮品/汤 {{ day.drink_count }} 份</small>
          </button>
        </div>
        <el-empty v-else description="没有匹配的日期或菜品" />
      </section>

      <section class="selected-day">
        <div class="prep-summary">
          <span>{{ data.date }} · {{ dayNames[selectedMenu?.day_index] }}</span>
          <strong>{{ data.totalCount }}</strong>
          <em>当天有效配送人数</em>
        </div>
        <div class="prep-metrics">
          <div class="metric-card accent-blue">
            <span>{{ selectedMenu?.dish1 || '未设置菜单' }}</span>
            <strong>{{ selectedMenu?.dish1_count || 0 }}</strong>
            <em>第一道菜份数</em>
          </div>
          <div class="metric-card accent-green">
            <span>{{ selectedMenu?.dish2 || '未设置菜单' }}</span>
            <strong>{{ selectedMenu?.dish2_count || 0 }}</strong>
            <em>第二道菜份数</em>
          </div>
          <div class="metric-card accent-warm">
            <span>{{ selectedMenu?.staple || '米饭 ×2' }}</span>
            <strong>{{ selectedMenu?.rice || 0 }}</strong>
            <em>默认米饭份数</em>
          </div>
          <div class="metric-card accent-purple">
            <span>{{ selectedMenu?.drink || '水 / 饮品 / 汤' }}</span>
            <strong>{{ selectedMenu?.drink_count || 0 }}</strong>
            <em>默认饮品/汤</em>
          </div>
        </div>
      </section>

      <el-table v-if="data.orders?.length" :data="data.orders" stripe size="small">
        <el-table-column prop="plan_name" label="套餐" />
        <el-table-column prop="count" label="当天订单数" width="120" />
      </el-table>

      <section class="customer-panel">
        <div class="section-title">
          <div>
            <strong>当天配送客户</strong>
            <span>{{ selectedCustomers.length }} 人，备餐和配送清单都按这些生效订单计算</span>
          </div>
        </div>
        <el-table :data="selectedCustomers" stripe size="small" empty-text="这一天暂无生效配送">
          <el-table-column prop="order_no" label="订单号" width="136" />
          <el-table-column label="客户" width="160">
            <template #default="{ row }">
              <div class="customer-cell">
                <strong>{{ row.customer_name }}</strong>
                <span>{{ row.phone }}</span>
              </div>
            </template>
          </el-table-column>
          <el-table-column prop="plan_name" label="套餐" width="120" />
          <el-table-column prop="suburb" label="区域" width="120" />
          <el-table-column prop="address" label="地址" min-width="220" />
          <el-table-column prop="delivery_note" label="备注" min-width="160">
            <template #default="{ row }">{{ row.delivery_note || '-' }}</template>
          </el-table-column>
        </el-table>
      </section>
    </template>
  </div>
</template>

<style scoped>
.prep-page {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.page-head h2 {
  margin: 0 0 6px;
}

.page-head p {
  margin: 0;
  font-size: 13px;
}

.prep-toolbar {
  display: flex;
  gap: 10px;
  align-items: center;
  flex-wrap: wrap;
}

.dish-search {
  max-width: 320px;
  min-width: 220px;
}

.week-panel,
.customer-panel,
.selected-day {
  border: 1px solid var(--line);
  border-radius: 16px;
  background: rgba(255, 255, 255, 0.86);
  box-shadow: var(--shadow-xs);
  padding: 16px;
}

.section-title {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 12px;
  margin-bottom: 12px;
}

.section-title strong,
.section-title span,
.section-title em {
  display: block;
}

.section-title strong {
  color: var(--text);
  font-size: 16px;
}

.section-title span,
.section-title em {
  color: #6b7280;
  font-size: 12px;
  font-style: normal;
  font-weight: 700;
}

.week-grid {
  display: grid;
  grid-template-columns: repeat(5, minmax(150px, 1fr));
  gap: 10px;
}

.day-card {
  display: flex;
  min-height: 158px;
  flex-direction: column;
  align-items: flex-start;
  gap: 9px;
  border: 1px solid rgba(148, 163, 184, 0.22);
  border-radius: 16px;
  background: linear-gradient(180deg, #fff, rgba(248, 250, 252, 0.9));
  padding: 14px;
  text-align: left;
  cursor: pointer;
  transition: border-color var(--motion-fast), transform var(--motion-fast), box-shadow var(--motion-fast), background var(--motion-fast);
}

.day-card:hover,
.day-card.active {
  transform: translateY(-1px);
  border-color: rgba(47, 128, 237, 0.46);
  box-shadow: 0 16px 36px rgba(15, 23, 42, 0.08);
  background: linear-gradient(180deg, rgba(239, 246, 255, 0.95), #fff);
}

.day-label {
  color: var(--brand);
  font-size: 13px;
  font-weight: 900;
}

.day-card strong {
  color: var(--text);
  font-size: 26px;
  line-height: 1;
}

.dish-lines {
  display: flex;
  flex-direction: column;
  gap: 5px;
  color: var(--text);
  font-size: 13px;
  font-weight: 800;
}

.day-card small {
  margin-top: auto;
  color: #6b7280;
  font-size: 12px;
  font-weight: 700;
}

.selected-day {
  display: grid;
  grid-template-columns: minmax(220px, 300px) 1fr;
  gap: 12px;
}

.prep-summary {
  display: flex;
  min-height: 140px;
  flex-direction: column;
  justify-content: center;
  gap: 8px;
  border: 1px solid rgba(47, 128, 237, 0.18);
  border-radius: 16px;
  background: linear-gradient(135deg, rgba(239, 246, 255, 0.95), #fff);
  padding: 18px;
}

.prep-summary span {
  color: var(--text-secondary);
  font-size: 13px;
  font-weight: 800;
}

.prep-summary strong {
  color: var(--brand);
  font-size: 48px;
  line-height: 1;
}

.prep-summary em {
  color: var(--text-secondary);
  font-style: normal;
  font-size: 13px;
  font-weight: 800;
}

.prep-metrics {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 10px;
}

.metric-card {
  border: 1px solid rgba(148, 163, 184, 0.2);
  border-radius: 16px;
  background: #fff;
  padding: 14px;
}

.metric-card span,
.metric-card em {
  display: block;
  color: #6b7280;
  font-size: 12px;
  font-style: normal;
  font-weight: 800;
}

.metric-card strong {
  display: block;
  margin: 8px 0 5px;
  color: var(--text);
  font-size: 30px;
  line-height: 1;
}

.metric-card.accent-blue strong { color: #2563eb; }
.metric-card.accent-green strong { color: #059669; }
.metric-card.accent-warm strong { color: #d97706; }
.metric-card.accent-purple strong { color: #7c3aed; }

.customer-cell {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.customer-cell strong {
  color: var(--text);
}

.customer-cell span {
  color: #6b7280;
  font-size: 12px;
}

@media (max-width: 1100px) {
  .week-grid,
  .prep-metrics {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .selected-day {
    grid-template-columns: 1fr;
  }
}
</style>

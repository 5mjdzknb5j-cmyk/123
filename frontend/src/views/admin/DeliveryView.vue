<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { adminApi } from '@/api/admin'
import { ElMessage } from 'element-plus'

type RouteLetter = 'A' | 'B' | 'C' | 'D'
type RouteTab = 'all' | RouteLetter | 'unassigned'

const orders = ref<any[]>([])
const drivers = ref<any[]>([])
const loading = ref(true)
const exporting = ref(false)
const lightboxSrc = ref('')
const dateFilter = ref('')
const routeTab = ref<RouteTab>('all')
const selectedRows = ref<any[]>([])

const routeLetters: RouteLetter[] = ['A', 'B', 'C', 'D']
const routeDriverPick = ref<Partial<Record<RouteLetter, number>>>({})
const batchRouteLetter = ref<'' | RouteLetter>('')

const drinkLabels: Record<string, string> = { water: '水', soup: '汤', any: '随意' }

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

async function fetchOrders() {
  loading.value = true
  const res = await adminApi.getDelivery(dateFilter.value || undefined)
  if (res.ok) orders.value = res.data
  loading.value = false
}

async function fetchDrivers() {
  const res = await adminApi.request('GET', '/api/admin/drivers')
  if (res.ok) drivers.value = res.data
}

async function fetchAll() {
  await Promise.all([fetchOrders(), fetchDrivers()])
}

function countNamedRoute(letter: RouteLetter) {
  return orders.value.filter((r) => r.route_group === letter).length
}

function countUnassigned() {
  return orders.value.filter((r) => !r.route_group).length
}

const filteredOrders = computed(() => {
  const list = orders.value
  if (routeTab.value === 'all') return [...list].sort(sortByRouteStopThenName)
  if (routeTab.value === 'unassigned') return list.filter((r) => !r.route_group)
  const g = routeTab.value
  return [...list.filter((r) => r.route_group === g)].sort(sortByStopThenName)
})

function sortByRouteStopThenName(a: any, b: any) {
  const ra = a.route_group || 'Z'
  const rb = b.route_group || 'Z'
  if (ra !== rb) return String(ra).localeCompare(String(rb))
  return sortByStopThenName(a, b)
}

function sortByStopThenName(a: any, b: any) {
  const sa = a.stop_order ?? 999999
  const sb = b.stop_order ?? 999999
  if (sa !== sb) return sa - sb
  return `${a.suburb ?? ''}-${a.customer_name ?? ''}`.localeCompare(
    `${b.suburb ?? ''}-${b.customer_name ?? ''}`,
  )
}


function setWholeRoutePick(letter: RouteLetter, v: number | undefined) {
  if (v == null) delete routeDriverPick.value[letter]
  else routeDriverPick.value[letter] = v
}

const currentRouteLetter = computed((): null | RouteLetter => {
  const t = routeTab.value
  if (routeLetters.includes(t as RouteLetter)) return t as RouteLetter
  return null
})

const activeDrivers = computed(() => drivers.value.filter((d) => d.status === 'active'))

function selectionChange(rows: any[]) {
  selectedRows.value = rows
}

async function assignBatchRoute() {
  const ids = selectedRows.value.map((r) => r.id)
  if (!ids.length) {
    ElMessage.warning('请先勾选订单')
    return
  }
  if (!batchRouteLetter.value) {
    ElMessage.warning('请选择目标路线')
    return
  }
  const res = await adminApi.patchOrderRouteAssign({
    delivery_day_ids: ids,
    route_group: batchRouteLetter.value,
  })
  if (!res.ok) {
    ElMessage.error(res.msg || '分配失败')
    return
  }
  ElMessage.success('已分配到路线')
  await fetchOrders()
}

async function clearRouteFromSelection() {
  const ids = selectedRows.value.map((r) => r.id)
  if (!ids.length) {
    ElMessage.warning('请先勾选订单')
    return
  }
  const res = await adminApi.patchOrderRouteAssign({
    delivery_day_ids: ids,
    route_group: '',
  })
  if (!res.ok) {
    ElMessage.error(res.msg || '操作失败')
    return
  }
  ElMessage.success('已移除路线分组')
  await fetchOrders()
}

async function syncStopOrderFromTable() {
  const letter = currentRouteLetter.value
  if (!letter) {
    ElMessage.warning('请在路线 A/B/C 标签页下更新站点序号')
    return
  }
  const list = filteredOrders.value
  const stop_orders: Record<string, number> = {}
  list.forEach((row, idx) => {
    stop_orders[String(row.id)] = idx + 1
  })
  const res = await adminApi.patchOrderRouteAssign({
    delivery_day_ids: list.map((r) => r.id),
    stop_orders,
    route_group: letter,
  })
  if (!res.ok) {
    ElMessage.error(res.msg || '保存失败')
    return
  }
  ElMessage.success('站点序号已按当前表格排序更新')
  await fetchOrders()
}

async function assignWholeRoute(route: RouteLetter) {
  const did = routeDriverPick.value[route]
  if (did == null) {
    ElMessage.warning('请选择配送员')
    return
  }
  const res = await adminApi.postDeliveryAssignDriver({
    route_group: route,
    driver_id: Number(did),
    date: dateFilter.value || undefined,
  })
  if (!res.ok) {
    ElMessage.error(res.msg || '分配失败')
    return
  }
  ElMessage.success('已分配到该路线的订单')
  await fetchOrders()
}

async function exportCsv() {
  exporting.value = true
  try {
    const blob = await adminApi.fetchDeliveryExportBlob(dateFilter.value || undefined)
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `delivery_${dateFilter.value || 'all'}.csv`
    document.body.appendChild(a)
    a.click()
    a.remove()
    URL.revokeObjectURL(url)
  } catch {
    ElMessage.error('导出失败')
  }
  exporting.value = false
}

async function onRowDriverChange(row: any, val: number | undefined) {
  const res = await adminApi.patchOrderRouteAssign({
    delivery_day_ids: [row.id],
    driver_id: val ?? null,
  })
  if (!res.ok) ElMessage.error(res.msg || '更新配送员失败')
  else ElMessage.success('配送员已更新')
  await fetchOrders()
}

async function updateDayStatus(row: any, status: string) {
  const res = await adminApi.updateDeliveryDay(row.delivery_day_id || row.id, { status })
  if (!res.ok) {
    ElMessage.error(res.msg || '更新失败')
    return
  }
  ElMessage.success('配送状态已更新')
  await fetchOrders()
}

function escapeHtml(value: any) {
  return String(value ?? '').replace(/[&<>"']/g, (ch) => ({
    '&': '&amp;',
    '<': '&lt;',
    '>': '&gt;',
    '"': '&quot;',
    "'": '&#039;',
  }[ch] || ch))
}

function assetUrl(src?: string) {
  if (!src) return ''
  try {
    return new URL(src, window.location.origin).href
  } catch {
    return src
  }
}

function printDelivery() {
  const rows = filteredOrders.value
  const html = `<html><head><title>配送清单</title><style>
    body{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;padding:20px;color:#111827;}
    h2{margin:0 0 6px;font-size:20px;}p{margin:0 0 14px;color:#6b7280;font-size:12px;}
    table{width:100%;border-collapse:collapse;font-size:12px;}
    th,td{border:1px solid #d8dee8;padding:7px 8px;text-align:left;vertical-align:top;}
    th{background:#f5f7fb;font-weight: 640;}
    .addr{font-weight: 700;line-height:1.45;}
    .note{line-height:1.45;white-space:pre-wrap;}
    img{width:96px;height:96px;object-fit:cover;border-radius:8px;border:1px solid #d8dee8;}
    .no-img{color:#9ca3af;}
    @media print{body{padding:0;} th,td{page-break-inside:avoid;} img{break-inside:avoid;}}
  </style></head><body>
  <h2>配送清单 ${dateFilter.value || '全部'}</h2>
  <p>共 ${rows.length} 单 · 照片为客户备注的放置位置，打印给配送员核对。</p>
  <table><tr><th>路线</th><th>订单号</th><th>客户</th><th>手机/微信</th><th>地址</th><th>备注</th><th>放置照片</th></tr>
  ${rows.map(r => `<tr>
    <td>${escapeHtml([r.route_group, r.stop_order].filter(Boolean).join('-') || '-')}</td>
    <td>${escapeHtml(r.order_no)}</td>
    <td>${escapeHtml(r.customer_name)}</td>
    <td>${escapeHtml(r.phone)}<br/>${escapeHtml(r.wechat || '-')}</td>
    <td class="addr">${escapeHtml([r.unit_number, r.street_address || r.address, r.suburb, r.postcode].filter(Boolean).join(', '))}</td>
    <td class="note">${escapeHtml(r.delivery_note || '')}</td>
    <td>${r.placement_image ? `<img src="${assetUrl(r.placement_image)}"/>` : '<span class="no-img">无图</span>'}</td>
  </tr>`).join('')}
  </table></body></html>`
  const w = window.open('', '_blank')
  if (w) { w.document.write(html); w.document.close(); w.print() }
}

onMounted(() => {
  dateFilter.value = nextBusinessDate()
  fetchAll()
})
</script>

<template>
  <div class="delivery-page">
    <div class="page-head">
      <div>
        <h2>配送清单</h2>
        <p>按日期、路线和配送员管理当天投递任务。</p>
      </div>
    </div>

    <div class="toolbar-card delivery-toolbar">
      <el-date-picker v-model="dateFilter" value-format="YYYY-MM-DD" placeholder="筛选日期" />
      <el-button type="primary" @click="fetchAll">查询</el-button>
      <el-button :loading="exporting" @click="exportCsv">导出 CSV</el-button>
      <el-button @click="printDelivery">打印清单</el-button>
      <span class="delivery-hint">当前 {{ orders.length }} 单 · 只显示生效中且已收款订单</span>
    </div>

    <el-radio-group v-model="routeTab" size="small" class="route-tabs">
      <el-radio-button value="all">全部 ({{ orders.length }})</el-radio-button>
      <el-radio-button value="unassigned">未分配 ({{ countUnassigned() }})</el-radio-button>
      <el-radio-button v-for="letter in routeLetters" :key="letter" :value="letter">
        {{ letter }} ({{ countNamedRoute(letter) }})
      </el-radio-button>
    </el-radio-group>

    <el-card
      shadow="never"
      :body-style="{ paddingBottom: '8px', paddingTop: '8px' }"
      style="margin-bottom: 12px;"
    >
      <el-space wrap align="center">
        <span>批量路线</span>
        <el-select v-model="batchRouteLetter" clearable placeholder="设为路线..." style="width: 124px;">
          <el-option v-for="letter in routeLetters" :key="letter" :label="letter" :value="letter" />
        </el-select>
        <el-button type="primary" plain size="small" @click="assignBatchRoute">应用至勾选订单</el-button>
        <el-button size="small" @click="clearRouteFromSelection">移除勾选订单的路线分组</el-button>
        <el-button v-if="currentRouteLetter" size="small" type="warning" plain @click="syncStopOrderFromTable">
          当前路线按表格顺序重写站点序号
        </el-button>
        <template v-if="currentRouteLetter">
          <el-divider direction="vertical" />
          <span>整 {{ currentRouteLetter }} 线</span>
          <el-select
            :model-value="routeDriverPick[currentRouteLetter]"
            clearable
            placeholder="配送员"
            filterable
            style="width: 160px"
            @update:model-value="
              (v: number | undefined) => currentRouteLetter && setWholeRoutePick(currentRouteLetter, v)
            "
          >
            <el-option v-for="d in activeDrivers" :key="d.id" :label="d.name" :value="d.id" />
          </el-select>
          <el-button size="small" type="success" plain @click="assignWholeRoute(currentRouteLetter!)">
            分配该路线的全部订单
          </el-button>
        </template>
      </el-space>
    </el-card>

    <el-table :data="filteredOrders" row-key="id" v-loading="loading" stripe size="small" @selection-change="selectionChange">
      <el-table-column type="selection" width="42" />

      <el-table-column prop="order_no" label="订单号" width="140" />
      <el-table-column prop="customer_name" label="客户" width="80" />
      <el-table-column prop="phone" label="手机" width="120">
        <template #default="{ row }"><a :href="'tel:' + row.phone">{{ row.phone }}</a></template>
      </el-table-column>
      <el-table-column prop="suburb" label="区域" width="100" />
      <el-table-column label="地址" min-width="220">
        <template #default="{ row }">
          <div class="address-cell">
            <strong>{{ [row.unit_number, row.street_address || row.address].filter(Boolean).join(', ') }}</strong>
            <span>{{ [row.suburb, row.postcode].filter(Boolean).join(' ') }}</span>
          </div>
        </template>
      </el-table-column>
      <el-table-column prop="unit_number" label="门牌" width="80" />
      <el-table-column prop="drink_choice" label="饮品" width="80">
        <template #default="{ row }">{{ drinkLabels[row.drink_choice] || '-' }}</template>
      </el-table-column>
      <el-table-column prop="plan_name" label="套餐" width="100" />
      <el-table-column prop="delivery_note" label="配送备注" min-width="160" />
      <el-table-column label="放置照片" width="96">
        <template #default="{ row }">
          <img
            v-if="row.placement_image"
            :src="row.placement_image"
            class="placement-thumb"
            @click="lightboxSrc = row.placement_image"
          />
          <span v-else class="no-photo">无图</span>
        </template>
      </el-table-column>
      <el-table-column prop="status" label="状态" width="80" />
      <el-table-column label="完成" width="96">
        <template #default="{ row }">
          <el-button
            v-if="row.status !== 'delivered'"
            size="small"
            type="success"
            plain
            @click="updateDayStatus(row, 'delivered')"
          >
            完成
          </el-button>
          <el-tag v-else type="success" size="small">已完成</el-tag>
        </template>
      </el-table-column>

      <el-table-column prop="route_group" label="路线" width="60" />
      <el-table-column prop="stop_order" label="站序" width="56" />

      <el-table-column label="配送员" width="150">
        <template #default="{ row }">
          <el-select
            :model-value="row.assigned_driver_id ?? undefined"
            placeholder="指派"
            clearable
            filterable
            size="small"
            style="width: 100%"
            @change="
              (v: number | undefined) => onRowDriverChange(row, v)
            "
          >
            <el-option v-for="d in activeDrivers" :key="d.id" :label="d.name" :value="d.id" />
          </el-select>
        </template>
      </el-table-column>
    </el-table>

    <!-- Lightbox -->
    <div v-if="lightboxSrc" class="lightbox" @click="lightboxSrc = ''">
      <img :src="lightboxSrc" @click.stop />
    </div>
  </div>
</template>

<style scoped>
.delivery-page {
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

.delivery-toolbar {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  align-items: center;
}

.delivery-hint {
  color: var(--text-tertiary);
  font-size: 12px;
}

.route-tabs {
  width: fit-content;
}

.address-cell {
  display: flex;
  flex-direction: column;
  gap: 3px;
  line-height: 1.35;
}

.address-cell strong {
  color: var(--text);
  font-size: 13px;
}

.address-cell span {
  color: var(--text-secondary);
  font-size: 12px;
}

.placement-thumb {
  width: 56px;
  height: 56px;
  object-fit: cover;
  border-radius: 8px;
  cursor: pointer;
  transition: transform var(--motion-fast) var(--ease-out);
  border: 1px solid var(--line);
}

.placement-thumb:hover {
  transform: translateY(-1px);
}

.no-photo {
  color: var(--text-tertiary);
  font-size: 12px;
}

.lightbox {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.7);
  z-index: 9999;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  backdrop-filter: blur(4px);
}

.lightbox img {
  max-width: 90vw;
  max-height: 85vh;
  border-radius: var(--r-lg);
  box-shadow: 0 8px 40px rgba(0, 0, 0, 0.4);
}
</style>

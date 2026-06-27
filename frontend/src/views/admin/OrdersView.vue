<script setup lang="ts">
import { ref, computed, onMounted, watch } from 'vue'
import { adminApi } from '@/api/admin'
import { ElMessage, ElMessageBox } from 'element-plus'

const orders = ref<any[]>([])
const loading = ref(true)
const search = ref('')
const statusFilter = ref('')
const planFilter = ref('')
const payStatusFilter = ref('')
const payMethodFilter = ref('')
const weekScope = ref<'all' | 'current' | 'next' | 'today' | 'pending'>('all')
const dateRange = ref<[string, string] | null>(null)
const showAdvancedFilters = ref(false)
const detail = ref<any>(null)
const showDetail = ref(false)
const selectedRows = ref<any[]>([])
const lastBatchId = ref('')
const plans = ref<any[]>([])
const cycles = ref<any[]>([])
const showManualOrder = ref(false)
const manualSubmitting = ref(false)
const showClipboardImport = ref(false)
const clipboardText = ref('')
const manualUsers = ref<any[]>([])
const manualUserAddresses = ref<any[]>([])
const manualSelectedUserId = ref<number | null>(null)
const manualAddressLoading = ref(false)
const refundDialogVisible = ref(false)
const refundSubmitting = ref(false)
const refundTarget = ref<any>(null)
const refundForm = ref({
  amount: 0,
  reason: '',
})
const manualForm = ref({
  plan_code: 'weekly',
  cycle_id: null as number | null,
  customer_name: '',
  phone: '',
  wechat: '',
  email: '',
  suburb: '',
  address: '',
  street_address: '',
  unit_number: '',
  postcode: '',
  state: 'NSW',
  country: 'Australia',
  delivery_note: '放门口',
  drink_choice: 'water',
  pay_method: 'transfer',
  pay_status: 'paid',
  amount: 0,
  discount: 0,
  internal_note: '后台手动加单',
  save_address: true,
  address_label: '家',
})

const parentOrders = computed(() => orders.value.filter((o) => !o.parent_order_id))

const statusLabel: Record<string, string> = {
  submitted: '待确认',
  active: '生效中',
  completed: '已完成',
  cancelled: '已取消',
  exception: '异常',
  confirmed: '待确认',
  delivering: '生效中',
}

const statusType: Record<string, string> = {
  submitted: 'warning',
  active: 'success',
  completed: 'success',
  cancelled: 'danger',
  exception: 'danger',
  confirmed: 'warning',
  delivering: 'success',
}

const payStatusLabel: Record<string, string> = {
  paid: '已收款',
  pending: '待支付',
  cash_due: '现金待收',
  refunded: '已退款',
}

const payStatusType: Record<string, string> = {
  paid: 'success',
  pending: 'warning',
  cash_due: 'danger',
  refunded: 'info',
}

const payMethodLabel: Record<string, string> = {
  stripe: 'Stripe',
  transfer: '转账',
  redeem: '兑换码（现金已收）',
  cash: '现金',
  manual: '手动',
}

const manualPlan = computed(() => plans.value.find((p) => p.code === manualForm.value.plan_code))
const manualCycleOptions = computed(() => cycles.value.filter((c) => c.plan_code === manualForm.value.plan_code && c.is_open !== 0))
const manualCycle = computed(() => manualCycleOptions.value.find((c) => c.id === manualForm.value.cycle_id))
const manualMissingFields = computed(() => {
  const missing: string[] = []
  if (!manualForm.value.cycle_id) missing.push('配送周')
  if (!manualForm.value.customer_name.trim()) missing.push('姓名')
  if (!manualForm.value.phone.trim()) missing.push('手机')
  if (!manualForm.value.address.trim()) missing.push('地址')
  if (!manualForm.value.suburb.trim()) missing.push('Suburb')
  if (!String(manualForm.value.postcode || '').trim()) missing.push('Postcode')
  return missing
})
const manualRecommendedFields = computed(() => {
  const missing: string[] = []
  if (!manualForm.value.wechat.trim()) missing.push('微信')
  if (!manualForm.value.street_address.trim()) missing.push('街道门牌')
  return missing
})
const manualOrderSummary = computed(() => {
  const plan = manualPlan.value?.name || manualForm.value.plan_code
  const cycle = manualCycle.value ? `${manualCycle.value.start_date} - ${manualCycle.value.end_date}` : '未选择周期'
  const pay = manualForm.value.pay_status === 'paid' ? '保存后直接生效' : '保存后待确认收款'
  return `${plan} · ${cycle} · $${formatMoney(manualForm.value.amount)} · ${pay}`
})
const manualReady = computed(() => manualMissingFields.value.length === 0 && !manualSubmitting.value)
const payQuickActions = [
  { label: '转账已收', method: 'transfer', status: 'paid', note: '客户微信/银行转账，后台手动确认收款' },
  { label: '现金已收', method: 'cash', status: 'paid', note: '客户现金已收，后台手动确认收款' },
  { label: '先登记待收', method: 'transfer', status: 'cash_due', note: '后台手动加单，等待确认收款' },
]
const noteQuickActions = ['放门口', '前台', '不要按门铃', '到门口电话联系', '已微信确认地址']

watch(
  () => manualForm.value.plan_code,
  () => {
    manualForm.value.cycle_id = manualCycleOptions.value[0]?.id ?? null
    manualForm.value.amount = Number(manualPlan.value?.price || 0)
  },
)

function parseDate(value?: string | null) {
  if (!value) return null
  const raw = String(value).slice(0, 10)
  const parts = raw.split('-').map(Number)
  if (parts.length !== 3 || parts.some(Number.isNaN)) return null
  const [year, month, day] = parts as [number, number, number]
  return new Date(year, month - 1, day)
}

function formatDate(d: Date): string {
  const y = d.getFullYear()
  const m = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')
  return `${y}-${m}-${day}`
}

function addDays(d: Date, days: number) {
  const copy = new Date(d)
  copy.setDate(copy.getDate() + days)
  return copy
}

function startOfWeek(d = new Date()) {
  const copy = new Date(d)
  const day = copy.getDay() || 7
  copy.setHours(0, 0, 0, 0)
  copy.setDate(copy.getDate() - day + 1)
  return copy
}

const currentWeekStartDate = computed(() => startOfWeek())
const nextWeekStartDate = computed(() => addDays(currentWeekStartDate.value, 7))
const currentWeekRangeLabel = computed(() => weekRangeLabel(currentWeekStartDate.value))
const nextWeekRangeLabel = computed(() => weekRangeLabel(nextWeekStartDate.value))

function formatShortDate(value?: string | null) {
  const d = parseDate(value)
  if (!d) return '-'
  return `${String(d.getMonth() + 1).padStart(2, '0')}/${String(d.getDate()).padStart(2, '0')}`
}

function formatMoney(value?: string | number | null) {
  const n = Number(value || 0)
  return Number.isInteger(n) ? String(n) : n.toFixed(2)
}

function formatDateTime(value?: string | null) {
  if (!value) return '-'
  return String(value).replace('T', ' ').slice(0, 16)
}

function weekRangeLabel(start: Date) {
  return `${formatShortDate(formatDate(start))} - ${formatShortDate(formatDate(addDays(start, 4)))}`
}

function overlapsWeek(row: any, start: Date) {
  const weekEnd = addDays(start, 4)
  const cycleStart = parseDate(row.cycle_start)
  const cycleEnd = parseDate(row.cycle_end)
  if (!cycleStart || !cycleEnd) return false
  return cycleStart <= weekEnd && cycleEnd >= start
}

function isNewOrder(row: any) {
  return row.status === 'submitted' || row.status === 'confirmed'
}

function isTodayOrder(row: any) {
  return String(row.created_at || '').slice(0, 10) === formatDate(new Date())
}

function isDemoOrder(row: any) {
  return row.source === 'demo' || String(row.order_no || '').startsWith('DEMO')
}

const newOrderCount = computed(() => parentOrders.value.filter(isNewOrder).length)
const todayOrderCount = computed(() => parentOrders.value.filter(isTodayOrder).length)
const currentWeekCount = computed(() => parentOrders.value.filter((o) => overlapsWeek(o, currentWeekStartDate.value)).length)
const nextWeekCount = computed(() => parentOrders.value.filter((o) => overlapsWeek(o, nextWeekStartDate.value)).length)

const displayOrders = computed(() => {
  return parentOrders.value.filter((o) => {
    if (weekScope.value === 'current') return overlapsWeek(o, currentWeekStartDate.value)
    if (weekScope.value === 'next') return overlapsWeek(o, nextWeekStartDate.value)
    if (weekScope.value === 'today') return isTodayOrder(o)
    if (weekScope.value === 'pending') return isNewOrder(o)
    return true
  })
})

function setWeekScope(scope: typeof weekScope.value) {
  weekScope.value = scope
}

function resetFilters() {
  statusFilter.value = ''
  planFilter.value = ''
  payStatusFilter.value = ''
  payMethodFilter.value = ''
  search.value = ''
  dateRange.value = null
  weekScope.value = 'all'
  fetchOrders()
}

function cycleTitle(row: any) {
  if (row.cycle_name) return row.cycle_name
  if (row.plan_type === 'monthly') return '月卡周期'
  return '周卡周期'
}

function progressTarget(row: any) {
  return Number(row.progress?.target || (row.plan_code === 'monthly' ? 20 : 5))
}

function progressDelivered(row: any) {
  return Number(row.progress?.delivered || 0)
}

function progressLabel(row: any) {
  return row.progress?.label || `${progressDelivered(row)}/${progressTarget(row)}`
}

function canCompleteNextDay(row: any) {
  return row.status === 'active' && row.pay_status === 'paid' && progressDelivered(row) < progressTarget(row)
}

function canUndoLastDay(row: any) {
  return row.pay_status === 'paid'
    && ['active', 'completed'].includes(row.status)
    && progressDelivered(row) > 0
}

function formatBatchTransition(item: any) {
  const from = statusLabel[item.from_status] || item.from_status
  const to = statusLabel[item.to_status] || item.to_status
  return `${item.order_no} ${from} -> ${to}${item.note ? `（${item.note}）` : ''}`
}

async function fetchOrders() {
  loading.value = true
  const params: any = {
    status: statusFilter.value || undefined,
    plan: planFilter.value || undefined,
    pay_status: payStatusFilter.value || undefined,
    pay_method: payMethodFilter.value || undefined,
    search: search.value || undefined,
  }
  if (dateRange.value) {
    params.date_from = formatDate(new Date(dateRange.value[0]))
    params.date_to = formatDate(new Date(dateRange.value[1]))
  }
  const res = await adminApi.getOrders(params)
  if (res.ok) orders.value = res.data
  loading.value = false
}

async function fetchMeta() {
  const [plansRes, cyclesRes] = await Promise.all([adminApi.getPlans(), adminApi.getCycles()])
  if (plansRes.ok) plans.value = plansRes.data.filter((p: any) => p.is_active !== 0)
  if (cyclesRes.ok) cycles.value = cyclesRes.data
}

async function fetchManualUsers() {
  if (manualUsers.value.length) return
  const res = await adminApi.getUsers()
  if (res.ok) manualUsers.value = res.data || []
}

function resetManualForm() {
  const firstPlan = plans.value.find((p) => p.code === 'weekly') || plans.value[0]
  manualSelectedUserId.value = null
  manualUserAddresses.value = []
  clipboardText.value = ''
  showClipboardImport.value = false
  manualForm.value = {
    plan_code: firstPlan?.code || 'weekly',
    cycle_id: null,
    customer_name: '',
    phone: '',
    wechat: '',
    email: '',
    suburb: '',
    address: '',
    street_address: '',
    unit_number: '',
    postcode: '',
    state: 'NSW',
    country: 'Australia',
    delivery_note: '放门口',
    drink_choice: 'water',
    pay_method: 'transfer',
    pay_status: 'paid',
    amount: Number(firstPlan?.price || 0),
    discount: 0,
    internal_note: '后台手动加单',
    save_address: true,
    address_label: '家',
  }
  manualForm.value.cycle_id = manualCycleOptions.value[0]?.id ?? null
}

async function openManualOrder() {
  if (!plans.value.length || !cycles.value.length) await fetchMeta()
  await fetchManualUsers()
  resetManualForm()
  showManualOrder.value = true
}

function fillManualFromUser(user: any) {
  manualForm.value.customer_name = user.name || manualForm.value.customer_name
  manualForm.value.phone = user.phone && !String(user.phone).startsWith('email_') ? user.phone : manualForm.value.phone
  manualForm.value.wechat = user.wechat || manualForm.value.wechat
  manualForm.value.email = user.email || manualForm.value.email
  manualForm.value.suburb = user.suburb || manualForm.value.suburb
  manualForm.value.address = user.address || manualForm.value.address
}

async function selectManualUser(userId: number | null) {
  manualSelectedUserId.value = userId
  manualUserAddresses.value = []
  if (!userId) return
  const user = manualUsers.value.find((item) => Number(item.id) === Number(userId))
  if (user) fillManualFromUser(user)
  manualAddressLoading.value = true
  const res = await adminApi.getUserAddresses(userId)
  manualAddressLoading.value = false
  if (res.ok) {
    manualUserAddresses.value = res.data || []
    const defaultAddress = manualUserAddresses.value.find((a) => a.is_default) || manualUserAddresses.value[0]
    if (defaultAddress) applyManualAddress(defaultAddress)
  }
}

function applyManualAddress(address: any) {
  manualForm.value.customer_name = address.contact_name || manualForm.value.customer_name
  manualForm.value.phone = address.contact_phone || manualForm.value.phone
  manualForm.value.wechat = address.contact_wechat || manualForm.value.wechat
  manualForm.value.suburb = address.suburb || manualForm.value.suburb
  manualForm.value.address = address.address || manualForm.value.address
  manualForm.value.street_address = address.street_address || manualForm.value.street_address
  manualForm.value.unit_number = address.unit_number || manualForm.value.unit_number
  manualForm.value.postcode = address.postcode || manualForm.value.postcode
  manualForm.value.state = address.state || manualForm.value.state || 'NSW'
  manualForm.value.country = address.country || manualForm.value.country || 'Australia'
  manualForm.value.delivery_note = address.delivery_note || manualForm.value.delivery_note
  manualForm.value.address_label = address.label || manualForm.value.address_label || '常用地址'
  manualForm.value.save_address = true
  ElMessage.success(`已套用 ${address.label || '常用地址'}`)
}

function applyPayQuickAction(action: any) {
  manualForm.value.pay_method = action.method
  manualForm.value.pay_status = action.status
  manualForm.value.internal_note = action.note
}

function appendManualNote(note: string) {
  const current = manualForm.value.delivery_note.trim()
  if (!current) {
    manualForm.value.delivery_note = note
    return
  }
  if (!current.includes(note)) manualForm.value.delivery_note = `${current}；${note}`
}

function syncManualAmountToPlan() {
  manualForm.value.amount = Number(manualPlan.value?.price || 0)
  ElMessage.success('金额已按当前套餐同步')
}

function cleanText(value: unknown) {
  return String(value || '').replace(/\s+/g, ' ').trim()
}

function extractLabeledValue(lines: string[], labels: string[]) {
  const labelPattern = labels.map((label) => label.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('|')
  const re = new RegExp(`^(?:${labelPattern})\\s*[:：\\-]?\\s*(.+)$`, 'i')
  for (const line of lines) {
    const matched = line.match(re)
    if (matched?.[1]) return cleanText(matched[1])
  }
  return ''
}

function parseAddressFromText(text: string) {
  const rawLines = text
    .split(/\n+/)
    .map((line) => line.trim())
    .filter(Boolean)
  const normalized = text.replace(/\r/g, '\n')
  const lines = rawLines.map((line) => line.replace(/^[•\-*\d.、\s]+/, '').trim())
  const joined = lines.join('\n')
  const result: Record<string, string> = {}

  result.customer_name = extractLabeledValue(lines, ['姓名', '名字', '联系人', '客户', '收件人', 'name', 'contact'])
  result.phone = extractLabeledValue(lines, ['手机', '电话', '联系电话', '手机号', 'phone', 'mobile', 'tel'])
  result.wechat = extractLabeledValue(lines, ['微信', '微信号', '微信昵称', 'wechat', 'weixin', 'wx'])
  result.email = extractLabeledValue(lines, ['邮箱', 'email', 'e-mail'])
  result.suburb = extractLabeledValue(lines, ['suburb', '区域', '区', '郊区'])
  result.postcode = extractLabeledValue(lines, ['postcode', 'post code', '邮编', '邮政编码'])
  result.state = extractLabeledValue(lines, ['state', '州'])
  result.unit_number = extractLabeledValue(lines, ['unit', 'apt', 'apartment', 'suite', '房号', '门牌', '单元'])
  result.delivery_note = extractLabeledValue(lines, ['备注', '配送备注', 'note', 'remark', 'delivery note'])

  const phoneMatch = joined.match(/(?:\+?61\s?)?0?4[\d\s-]{8,12}/)
  if (!result.phone && phoneMatch) result.phone = phoneMatch[0].replace(/[^\d+]/g, '')

  const emailMatch = joined.match(/[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}/i)
  if (!result.email && emailMatch) result.email = emailMatch[0]

  const postcodeMatch = joined.match(/\b(2\d{3})\b/)
  if (!result.postcode && postcodeMatch?.[1]) result.postcode = postcodeMatch[1]

  const stateMatch = joined.match(/\b(NSW|ACT|VIC|QLD|SA|WA|TAS|NT)\b/i)
  if (!result.state && stateMatch?.[1]) result.state = stateMatch[1].toUpperCase()

  const addressLabel = extractLabeledValue(lines, ['完整地址', '配送地址', '地址', 'address'])
  let addressLine = addressLabel
  if (!addressLine) {
    addressLine = lines.find((line) => /\b(NSW|ACT|VIC|QLD|SA|WA|TAS|NT)\b/i.test(line) && /\b\d{4}\b/.test(line)) || ''
  }
  if (!addressLine) {
    addressLine = lines.find((line) => /\b(st|street|rd|road|ave|avenue|dr|drive|ln|lane|way|parade|pde|cres|court|ct)\b/i.test(line)) || ''
  }
  if (addressLine) result.address = cleanText(addressLine)

  if (!result.unit_number && result.address) {
    const unitMatch = result.address.match(/\b(?:unit|apt|apartment|suite)\s*([A-Z0-9-]+)\b/i)
    if (unitMatch?.[1]) result.unit_number = unitMatch[1]
  }

  if (result.address) {
    const addressWithoutPostcode = result.address
      .replace(/\b(NSW|ACT|VIC|QLD|SA|WA|TAS|NT)\b/ig, ' ')
      .replace(/\b\d{4}\b/g, ' ')
      .replace(/\s+/g, ' ')
      .trim()
    const parts = addressWithoutPostcode.split(',').map((part) => part.trim()).filter(Boolean)
    const parsedSuburb = parts[parts.length - 1]
    if (!result.suburb && parts.length >= 2 && parsedSuburb) {
      result.suburb = parsedSuburb
    }
    if (!result.street_address) {
      const streetParts = parts.length >= 2 ? parts.slice(0, -1) : parts
      result.street_address = cleanText(streetParts.join(', ').replace(/\b(?:unit|apt|apartment|suite)\s*[A-Z0-9-]+\s*,?\s*/i, ''))
    }
  }

  if (!result.customer_name) {
    const candidate = lines.find((line) => {
      const lower = line.toLowerCase()
      return line.length <= 24
        && !/[\d@]/.test(line)
        && !/(address|suburb|postcode|phone|mobile|wechat|微信|地址|备注)/i.test(lower)
    })
    if (candidate) result.customer_name = cleanText(candidate)
  }

  if (!result.state) result.state = 'NSW'
  result.country = 'Australia'
  result.raw = normalized.trim()
  return result
}

function applyParsedManualInfo(text: string) {
  const parsed = parseAddressFromText(text)
  const fields = [
    'customer_name',
    'phone',
    'wechat',
    'email',
    'suburb',
    'address',
    'street_address',
    'unit_number',
    'postcode',
    'state',
    'country',
    'delivery_note',
  ]
  let filled = 0
  for (const key of fields) {
    const value = parsed[key]
    if (value) {
      ;(manualForm.value as any)[key] = value
      filled += 1
    }
  }
  if (parsed.raw && !manualForm.value.internal_note.includes('剪贴板导入')) {
    manualForm.value.internal_note = `${manualForm.value.internal_note || '后台手动加单'} · 剪贴板导入`
  }
  return filled
}

async function importManualOrderFromClipboard() {
  try {
    const text = await navigator.clipboard.readText()
    if (!text.trim()) {
      ElMessage.warning('剪贴板里没有可导入的文字')
      return
    }
    clipboardText.value = text
    const filled = applyParsedManualInfo(text)
    if (filled) {
      ElMessage.success(`已从剪贴板导入 ${filled} 项信息，请再检查一遍`)
    } else {
      showClipboardImport.value = true
      ElMessage.warning('没有识别到字段，可以手动粘贴后再导入')
    }
  } catch {
    showClipboardImport.value = true
    ElMessage.warning('浏览器没有允许读取剪贴板，请手动粘贴导入')
  }
}

function applyClipboardText() {
  if (!clipboardText.value.trim()) {
    ElMessage.warning('请先粘贴客户发来的信息')
    return
  }
  const filled = applyParsedManualInfo(clipboardText.value)
  if (!filled) {
    ElMessage.warning('没有识别到可导入字段，请检查文本格式')
    return
  }
  showClipboardImport.value = false
  ElMessage.success(`已导入 ${filled} 项信息，请再检查一遍`)
}

async function createManualOrder() {
  if (!manualForm.value.cycle_id) {
    ElMessage.warning('请选择配送周')
    return
  }
  if (manualMissingFields.value.length) {
    ElMessage.warning(`请补全：${manualMissingFields.value.join('、')}`)
    return
  }
  manualSubmitting.value = true
  const res = await adminApi.createManualOrder(manualForm.value)
  manualSubmitting.value = false
  if (res.ok) {
    ElMessage.success(manualForm.value.pay_status === 'paid' ? '已手动加单，并已生效生成配送日' : '已手动加单，等待确认收款')
    showManualOrder.value = false
    await fetchOrders()
  } else {
    ElMessage.error(res.msg || '手动加单失败')
  }
}

async function updateStatus(id: number, status: string) {
  const body = status === 'active' ? { status, pay_status: 'paid' } : { status }
  const res = await adminApi.updateOrder(id, body)
  if (!res.ok) {
    ElMessage.error(res.msg || '更新失败')
    return
  }
  ElMessage.success(status === 'active' ? '已确认收款并生效，配送日已生成' : '已更新')
  fetchOrders()
}

async function completeNextDay(row: any) {
  const res = await adminApi.completeNextDeliveryDay(row.id)
  if (!res.ok) {
    ElMessage.error(res.msg || '推进失败')
    return
  }
  const date = res.data?.delivery_day?.delivery_date
  const progress = res.data?.progress?.label
  ElMessage.success(`${date || '下一天'} 已标记完成，进度 ${progress || ''}`.trim())
  fetchOrders()
}

async function undoLastDay(row: any) {
  const res = await adminApi.undoLastDeliveryDay(row.id)
  if (!res.ok) {
    ElMessage.error(res.msg || '撤回失败')
    return
  }
  const date = res.data?.delivery_day?.delivery_date
  const progress = res.data?.progress?.label
  ElMessage.success(`${date || '上一天'} 已撤回，进度 ${progress || ''}`.trim())
  fetchOrders()
}

async function updatePayStatus(id: number, pay_status: string) {
  await adminApi.updateOrder(id, { pay_status })
  ElMessage.success('已更新')
  fetchOrders()
}

async function cancelOrder(id: number) {
  await ElMessageBox.confirm('确认取消此订单？', '取消订单')
  await adminApi.cancelOrder(id)
  ElMessage.success('已取消')
  fetchOrders()
}

function openRefund(row: any) {
  refundTarget.value = row
  refundForm.value = {
    amount: Number(row.refund_amount || row.amount || 0),
    reason: '',
  }
  refundDialogVisible.value = true
}

function closeRefundDialog() {
  if (refundSubmitting.value) return
  refundDialogVisible.value = false
}

async function submitRefund() {
  if (!refundTarget.value) return
  refundSubmitting.value = true
  const res = await adminApi.refundOrder(refundTarget.value.id, {
    amount: refundForm.value.amount,
    reason: refundForm.value.reason || '后台退款',
  })
  refundSubmitting.value = false
  if (res.ok) {
    ElMessage.success(`已记录退款 $${formatMoney(res.data?.refund_amount ?? refundForm.value.amount)}，并已从正常经营数据中剔除`)
    refundDialogVisible.value = false
    await fetchOrders()
  } else {
    ElMessage.error(res.msg || '退款失败')
  }
}

function selectionChange(rows: any[]) {
  selectedRows.value = rows
}

async function runBatch(action: 'mark_paid' | 'exception' | 'cancel') {
  const ids = selectedRows.value.map((r) => r.id)
  if (!ids.length) {
    ElMessage.warning('请先勾选订单')
    return
  }
  const preview = await adminApi.previewBatch({ action, order_ids: ids })
  if (!preview.ok) {
    ElMessage.error(preview.msg || '预览失败')
    return
  }
  const actionLabel: Record<string, string> = {
    mark_paid: '批量生效',
    exception: '批量标记异常',
    cancel: '批量取消订单',
  }
  const summary = preview.data.items
    .slice(0, 8)
    .map((i: any) => formatBatchTransition(i))
    .join('\n')
  await ElMessageBox.confirm(
    `${summary}${preview.data.items.length > 8 ? '\n...' : ''}`,
    actionLabel[action],
    { confirmButtonText: '执行', cancelButtonText: '取消', type: action === 'cancel' ? 'warning' : 'info' },
  )
  const res = await adminApi.executeBatch({ action, order_ids: ids })
  if (res.ok) {
    lastBatchId.value = res.data.batch_id
    if (res.data.errors?.length) {
      ElMessage.warning(`已执行 ${res.data.affected} 单，${res.data.errors.length} 单未处理`)
    } else {
      ElMessage.success(`已执行，影响 ${res.data.affected} 单`)
    }
    await fetchOrders()
  } else {
    ElMessage.error(res.msg || '执行失败')
  }
}

async function undoLastBatch() {
  if (!lastBatchId.value) {
    ElMessage.warning('暂无可撤回的本次批量操作')
    return
  }
  await ElMessageBox.confirm('确认撤回刚才的批量操作？', '撤回批量操作')
  const res = await adminApi.undoBatch(lastBatchId.value)
  if (res.ok) {
    ElMessage.success('已撤回')
    lastBatchId.value = ''
    await fetchOrders()
  } else {
    ElMessage.error(res.msg || '撤回失败')
  }
}

onMounted(async () => {
  await Promise.all([fetchOrders(), fetchMeta()])
})
</script>

<template>
  <div class="orders-page">
    <div class="page-head">
      <div>
        <h2>订单管理</h2>
        <p>确认收款后生成配送日；每天完成配送，进度自动累计。误点完成时，可以撤回上一配送日。</p>
      </div>
      <el-button type="primary" @click="openManualOrder">手动加单</el-button>
    </div>

    <div class="order-kpis">
      <button class="kpi-card danger" :class="{ active: weekScope === 'pending' }" @click="setWeekScope('pending')">
        <span>待确认新单</span>
        <strong>{{ newOrderCount }}</strong>
        <em v-if="newOrderCount">需要确认收款</em>
      </button>
      <button class="kpi-card" :class="{ active: weekScope === 'today' }" @click="setWeekScope('today')">
        <span>今日下单</span>
        <strong>{{ todayOrderCount }}</strong>
        <em>当天新增</em>
      </button>
      <button class="kpi-card" :class="{ active: weekScope === 'current' }" @click="setWeekScope('current')">
        <span>本周配送</span>
        <strong>{{ currentWeekCount }}</strong>
        <em>{{ currentWeekRangeLabel }}</em>
      </button>
      <button class="kpi-card primary" :class="{ active: weekScope === 'next' }" @click="setWeekScope('next')">
        <span>下周预约</span>
        <strong>{{ nextWeekCount }}</strong>
        <em>{{ nextWeekRangeLabel }}</em>
      </button>
    </div>

    <div class="week-scope-bar">
      <span>订单周期</span>
      <el-radio-group v-model="weekScope" size="small">
        <el-radio-button value="all">全部</el-radio-button>
        <el-radio-button value="current">本周</el-radio-button>
        <el-radio-button value="next">下周</el-radio-button>
        <el-radio-button value="today">今日新单</el-radio-button>
        <el-radio-button value="pending">待确认</el-radio-button>
      </el-radio-group>
      <small>当前显示 {{ displayOrders.length }} 单</small>
    </div>

    <div class="filter-bar">
      <div class="filter-main">
        <el-input v-model="search" placeholder="搜索订单号 / 姓名 / 手机 / 区域" clearable @clear="fetchOrders" @keyup.enter="fetchOrders" class="filter-input" />
        <el-button @click="fetchOrders">刷新</el-button>
        <el-button @click="resetFilters">重置</el-button>
        <el-button plain @click="showAdvancedFilters = !showAdvancedFilters">
          {{ showAdvancedFilters ? '收起筛选' : '高级筛选' }}
        </el-button>
        <span class="filter-count">共 {{ displayOrders.length }} 单</span>
      </div>
      <div v-if="showAdvancedFilters" class="filter-extra">
        <el-select v-model="statusFilter" placeholder="订单状态" clearable @change="fetchOrders" class="filter-select">
          <el-option label="待确认" value="submitted" />
          <el-option label="生效中" value="active" />
          <el-option label="完成" value="completed" />
          <el-option label="已取消" value="cancelled" />
          <el-option label="异常" value="exception" />
        </el-select>
        <el-select v-model="planFilter" placeholder="套餐类型" clearable @change="fetchOrders" class="filter-select">
          <el-option label="周卡" value="weekly" />
          <el-option label="月卡" value="monthly" />
        </el-select>
        <el-select v-model="payStatusFilter" placeholder="支付状态" clearable @change="fetchOrders" class="filter-select">
          <el-option label="待支付" value="pending" />
          <el-option label="已收款" value="paid" />
          <el-option label="现金待收" value="cash_due" />
          <el-option label="已退款" value="refunded" />
        </el-select>
        <el-select v-model="payMethodFilter" placeholder="支付方式" clearable @change="fetchOrders" class="filter-select">
          <el-option label="Stripe" value="stripe" />
          <el-option label="转账" value="transfer" />
          <el-option label="兑换码" value="redeem" />
          <el-option label="现金" value="cash" />
        </el-select>
        <el-date-picker
          v-model="dateRange"
          type="daterange"
          range-separator="至"
          start-placeholder="下单开始"
          end-placeholder="下单结束"
          style="min-width: 260px;"
          @change="fetchOrders"
          clearable
        />
        <span class="filter-note">已取消/已退款单保留记录，但不进入备餐、配送和收入统计。</span>
      </div>
    </div>

    <div class="batch-bar">
      <el-button size="small" type="success" plain @click="runBatch('mark_paid')">批量生效（确认收款）</el-button>
      <el-button size="small" type="warning" plain @click="runBatch('exception')">批量标记异常</el-button>
      <el-button size="small" type="danger" plain @click="runBatch('cancel')">批量取消</el-button>
      <el-button size="small" :disabled="!lastBatchId" @click="undoLastBatch">撤回本次批量操作</el-button>
      <span class="selected-count">已选 {{ selectedRows.length }} 单</span>
    </div>

    <el-table :data="displayOrders" v-loading="loading" stripe size="small" max-height="calc(100vh - 244px)" row-key="id" @selection-change="selectionChange">
      <el-table-column type="selection" width="42" />
      <el-table-column type="expand">
        <template #default="{ row }">
          <div v-if="row.is_monthly_parent && row.child_orders?.length" class="child-orders-panel">
            <p class="child-orders-title">关联子订单（共 {{ row.child_orders.length + 1 }} 周）</p>
            <el-table :data="[row, ...row.child_orders]" size="small" border>
              <el-table-column label="类型" width="70">
                <template #default="{ row: sub }">
                  {{ sub.parent_order_id ? '子订单' : '主订单' }}
                </template>
              </el-table-column>
              <el-table-column prop="order_no" label="订单号" width="140" />
              <el-table-column prop="cycle_name" label="配送周" />
              <el-table-column prop="cycle_start" label="开始" width="100" />
              <el-table-column prop="cycle_end" label="结束" width="100" />
              <el-table-column label="状态" width="90">
                <template #default="{ row: sub }">
                  <el-tag :type="statusType[sub.status] as any" size="small">
                    {{ statusLabel[sub.status] || sub.status }}
                  </el-tag>
                </template>
              </el-table-column>
            </el-table>
          </div>
        </template>
      </el-table-column>
      <el-table-column label="订单" min-width="170">
        <template #default="{ row }">
          <div class="order-main">
            <strong>{{ row.order_no }}</strong>
            <span>{{ row.created_at?.slice(0, 16) || '-' }}</span>
            <el-tag v-if="isDemoOrder(row)" size="small" type="info" effect="plain">演示</el-tag>
          </div>
        </template>
      </el-table-column>
      <el-table-column label="客户 / 地址" min-width="220">
        <template #default="{ row }">
          <div class="customer-cell">
            <strong>{{ row.customer_name }}</strong>
            <span>{{ row.phone }}</span>
            <small>{{ [row.suburb, row.address].filter(Boolean).join(', ') || '-' }}</small>
          </div>
        </template>
      </el-table-column>
      <el-table-column label="套餐 / 周期" min-width="190">
        <template #default="{ row }">
          <div class="cycle-cell">
            <strong>{{ row.plan_name }}</strong>
            <span>{{ cycleTitle(row) }}</span>
            <small>{{ formatShortDate(row.cycle_start) }} - {{ formatShortDate(row.cycle_end) }}</small>
            <el-tag v-if="row.is_monthly_parent" size="small" type="warning">月卡 4 周</el-tag>
          </div>
        </template>
      </el-table-column>
      <el-table-column label="收款 / 进度" width="150">
        <template #default="{ row }">
          <div class="money-cell">
            <strong>${{ row.amount }}</strong>
            <el-tag :type="payStatusType[row.pay_status] as any" size="small">
              {{ payStatusLabel[row.pay_status] || row.pay_status }}
            </el-tag>
            <small>{{ payMethodLabel[row.pay_method] || row.pay_method || '-' }}</small>
            <small v-if="row.pay_status === 'refunded'" class="refund-mini">
              退 ${{ formatMoney(row.refund_amount || row.amount) }} · {{ formatDateTime(row.refunded_at || row.updated_at) }}
            </small>
            <div class="progress-pill" :class="{ complete: progressDelivered(row) >= progressTarget(row) }">
              {{ progressLabel(row) }}
            </div>
          </div>
        </template>
      </el-table-column>
      <el-table-column prop="status" label="状态" width="96">
        <template #default="{ row }">
          <el-tag :type="statusType[row.status] as any" size="small">
            {{ statusLabel[row.status] || row.status }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="312" fixed="right">
        <template #default="{ row }">
          <el-button size="small" @click="detail = row; showDetail = true">详情</el-button>
          <el-button
            v-if="canCompleteNextDay(row)"
            size="small"
            type="primary"
            plain
            @click="completeNextDay(row)"
          >完成下一天</el-button>
          <el-button
            v-if="canUndoLastDay(row)"
            size="small"
            plain
            @click="undoLastDay(row)"
          >撤回上一天</el-button>
          <el-button
            v-if="row.pay_status === 'paid' && row.status !== 'cancelled'"
            size="small"
            type="warning"
            plain
            @click="openRefund(row)"
          >退款</el-button>
          <el-dropdown size="small" @command="(cmd: string) => updateStatus(row.id, cmd)">
            <el-button size="small">状态</el-button>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="active">生效中（确认收款）</el-dropdown-item>
                <el-dropdown-item command="exception">异常</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
          <el-button size="small" type="danger" @click="cancelOrder(row.id)" v-if="row.status !== 'cancelled'">取消</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="showDetail" title="订单详情" width="600">
      <template v-if="detail">
        <el-descriptions :column="2" border size="small">
          <el-descriptions-item label="订单号">{{ detail.order_no }}</el-descriptions-item>
          <el-descriptions-item label="套餐">
            {{ detail.plan_name }}
            <el-tag v-if="detail.is_monthly_parent" size="small" type="warning" style="margin-left: 6px;">月卡 (4周)</el-tag>
          </el-descriptions-item>
          <el-descriptions-item v-if="!detail.is_monthly_parent" label="配送周期" :span="2">
            {{ cycleTitle(detail) }}（{{ detail.cycle_start || '-' }} ~ {{ detail.cycle_end || '-' }}）
          </el-descriptions-item>
          <el-descriptions-item v-if="detail.is_monthly_parent" label="配送周期" :span="2">
            <div v-if="detail.child_orders?.length">
              <div>主订单：{{ detail.cycle_name }}（{{ detail.cycle_start }} ~ {{ detail.cycle_end }}）</div>
              <div v-for="(child, i) in detail.child_orders" :key="child.id">
                第 {{ Number(i) + 2 }} 周：{{ child.cycle_name }}（{{ child.cycle_start }} ~ {{ child.cycle_end }}）· {{ child.order_no }}
              </div>
            </div>
          </el-descriptions-item>
          <el-descriptions-item label="客户">{{ detail.customer_name }}</el-descriptions-item>
          <el-descriptions-item label="手机">{{ detail.phone }}</el-descriptions-item>
          <el-descriptions-item label="微信">{{ detail.wechat || '-' }}</el-descriptions-item>
          <el-descriptions-item label="邮箱">{{ detail.email || '-' }}</el-descriptions-item>
          <el-descriptions-item label="区域">{{ detail.suburb }}</el-descriptions-item>
          <el-descriptions-item label="地址" :span="2">{{ detail.address }}</el-descriptions-item>
          <el-descriptions-item v-if="detail.unit_number" label="门牌号">{{ detail.unit_number }}</el-descriptions-item>
          <el-descriptions-item v-if="detail.street_address" label="街道地址">{{ detail.street_address }}</el-descriptions-item>
          <el-descriptions-item v-if="detail.postcode" label="邮编">{{ detail.postcode }}</el-descriptions-item>
          <el-descriptions-item v-if="detail.state" label="州">{{ detail.state }}</el-descriptions-item>
          <el-descriptions-item label="饮品选择">{{ ({ water: '水/饮品', soup: '换汤', any: '无所谓' } as Record<string, string>)[detail.drink_choice] || detail.drink_choice || '-' }}</el-descriptions-item>
          <el-descriptions-item label="金额">${{ detail.amount }}</el-descriptions-item>
          <el-descriptions-item label="折扣">${{ detail.discount }}</el-descriptions-item>
          <el-descriptions-item label="支付方式">{{ payMethodLabel[detail.pay_method] || detail.pay_method || '-' }}</el-descriptions-item>
          <el-descriptions-item label="支付状态">
            <span v-if="detail.pay_status === 'refunded'" class="refund-tag">已退款</span>
            <el-select v-else v-model="detail.pay_status" size="small" @change="updatePayStatus(detail.id, detail.pay_status)">
              <el-option label="待支付" value="pending" />
              <el-option label="已收款" value="paid" />
              <el-option label="现金待收" value="cash_due" />
            </el-select>
          </el-descriptions-item>
          <el-descriptions-item v-if="detail.pay_status === 'refunded'" label="退款金额">
            ${{ formatMoney(detail.refund_amount || detail.amount) }}
          </el-descriptions-item>
          <el-descriptions-item v-if="detail.pay_status === 'refunded'" label="退款时间">
            {{ formatDateTime(detail.refunded_at || detail.updated_at) }}
          </el-descriptions-item>
          <el-descriptions-item v-if="detail.pay_status === 'refunded'" label="退款原因" :span="2">
            {{ detail.refund_reason || '-' }}
          </el-descriptions-item>
          <el-descriptions-item v-if="detail.stripe_payment_intent" label="Stripe ID">
            <span style="font-family: monospace; font-size: 12px;">{{ detail.stripe_payment_intent }}</span>
          </el-descriptions-item>
          <el-descriptions-item v-if="detail.stripe_session_id" label="Stripe Session">
            <span style="font-family: monospace; font-size: 12px;">{{ detail.stripe_session_id }}</span>
          </el-descriptions-item>
          <el-descriptions-item label="配送备注" :span="2">{{ detail.delivery_note || '-' }}</el-descriptions-item>
          <el-descriptions-item label="内部备注" :span="2">{{ detail.internal_note || '-' }}</el-descriptions-item>
          <el-descriptions-item v-if="detail.placement_image" label="放置照片" :span="2">
            <el-image :src="detail.placement_image" style="max-width: 200px; max-height: 160px;" fit="cover" :preview-src-list="[detail.placement_image]" />
          </el-descriptions-item>
          <el-descriptions-item v-if="detail.pause_from" label="暂停配送" :span="2">
            {{ detail.pause_from }} ~ {{ detail.pause_to }}
          </el-descriptions-item>
          <el-descriptions-item label="配送进度" :span="2">
            {{ progressLabel(detail) }}。进度按每天配送日计算，在本周看板/配送清单或订单列表点“完成下一天”后自动累计；送满 {{ progressTarget(detail) }} 天后订单自动完成。
          </el-descriptions-item>
        </el-descriptions>
      </template>
    </el-dialog>

    <el-dialog
      v-model="refundDialogVisible"
      width="460"
      :show-close="false"
      :close-on-click-modal="!refundSubmitting"
      class="modern-refund-dialog"
    >
      <div v-if="refundTarget" class="refund-modal">
        <button class="refund-close" type="button" :disabled="refundSubmitting" @click="closeRefundDialog">×</button>
        <div class="refund-mark">
          <i class="fas fa-rotate-left"></i>
        </div>
        <h3>确认退款</h3>
        <p>
          退款后，这个订单会保留为退款记录，同时退出备餐、配送和收入统计。
          <span v-if="refundTarget.is_monthly_parent">关联的月卡配送周也会一起取消。</span>
        </p>
        <div class="refund-order-card">
          <div>
            <span>订单</span>
            <strong>{{ refundTarget.order_no }}</strong>
          </div>
          <div>
            <span>客户</span>
            <strong>{{ refundTarget.customer_name }}</strong>
          </div>
          <div>
            <span>原金额</span>
            <strong>${{ formatMoney(refundTarget.amount) }}</strong>
          </div>
        </div>
        <label class="refund-label">退款金额</label>
        <el-input-number
          v-model="refundForm.amount"
          :min="0"
          :step="10"
          controls-position="right"
          style="width: 100%;"
        />
        <label class="refund-label">退款原因</label>
        <el-input
          v-model="refundForm.reason"
          type="textarea"
          :rows="3"
          maxlength="120"
          show-word-limit
          placeholder="例如：客户取消 / 地址不在配送范围 / 付款退回"
        />
        <div class="refund-actions">
          <button type="button" class="ghost-action" :disabled="refundSubmitting" @click="closeRefundDialog">取消</button>
          <button type="button" class="danger-action" :disabled="refundSubmitting" @click="submitRefund">
            {{ refundSubmitting ? '处理中' : '确认退款' }}
          </button>
        </div>
      </div>
    </el-dialog>

    <el-dialog v-model="showManualOrder" title="后台手动加单" width="760" :close-on-click-modal="false">
      <div class="manual-order-tip">
        <span>已收款的线下转账/现金订单会直接进入生效中，并自动生成配送日；未收款订单会留在待确认。</span>
        <div class="manual-import-actions">
          <button type="button" @click="importManualOrderFromClipboard">从剪贴板导入</button>
          <button type="button" @click="showClipboardImport = true">手动粘贴</button>
        </div>
      </div>
      <section class="manual-assist-panel">
        <div class="assist-block customer-pick">
          <div class="assist-title">
            <strong>老客户快捷填入</strong>
            <span>选择客户后会带入资料和默认地址。</span>
          </div>
          <el-select
            v-model="manualSelectedUserId"
            filterable
            clearable
            placeholder="搜索姓名 / 手机 / 微信"
            style="width: 100%;"
            @change="selectManualUser"
          >
            <el-option
              v-for="u in manualUsers"
              :key="u.id"
              :label="[u.name, u.phone && !String(u.phone).startsWith('email_') ? u.phone : '', u.wechat].filter(Boolean).join(' · ')"
              :value="u.id"
            />
          </el-select>
          <div v-if="manualAddressLoading" class="address-loading">正在读取常用地址...</div>
          <div v-else-if="manualUserAddresses.length" class="address-chip-list">
            <button
              v-for="a in manualUserAddresses"
              :key="a.id"
              type="button"
              class="address-chip"
              @click="applyManualAddress(a)"
            >
              <strong>{{ a.label || '地址' }}</strong>
              <span>{{ [a.suburb, a.postcode].filter(Boolean).join(' ') || '已保存' }}</span>
              <em v-if="a.is_default">默认</em>
            </button>
          </div>
        </div>
        <div class="assist-block">
          <div class="assist-title">
            <strong>快捷操作</strong>
            <span>少点几下，减少手动录入错误。</span>
          </div>
          <div class="quick-actions">
            <button v-for="action in payQuickActions" :key="action.label" type="button" @click="applyPayQuickAction(action)">
              {{ action.label }}
            </button>
            <button type="button" @click="syncManualAmountToPlan">金额跟随套餐</button>
          </div>
        </div>
      </section>
      <div v-if="showClipboardImport" class="clipboard-import-panel">
        <div class="clipboard-import-head">
          <strong>粘贴客户信息</strong>
          <span>支持整段微信消息，系统会尽量识别姓名、电话、微信和地址。</span>
        </div>
        <el-input
          v-model="clipboardText"
          type="textarea"
          :rows="5"
          placeholder="例如：
姓名：张三
电话：0412 345 678
微信：zhangsan
地址：Unit 8, 62 Queen St, Parramatta NSW 2150
备注：放门口"
        />
        <div class="clipboard-import-actions">
          <el-button size="small" @click="showClipboardImport = false">收起</el-button>
          <el-button size="small" type="primary" @click="applyClipboardText">导入到表单</el-button>
        </div>
      </div>
      <el-form label-width="104px" class="manual-form">
        <el-row :gutter="12">
          <el-col :span="12">
            <el-form-item label="套餐">
              <el-select v-model="manualForm.plan_code" style="width: 100%;">
                <el-option v-for="p in plans" :key="p.id" :label="p.name" :value="p.code" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="配送周">
              <el-select v-model="manualForm.cycle_id" filterable placeholder="选择配送周" style="width: 100%;">
                <el-option
                  v-for="c in manualCycleOptions"
                  :key="c.id"
                  :label="`${c.name}（${c.start_date} ~ ${c.end_date}）`"
                  :value="c.id"
                />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>

        <el-row :gutter="12">
          <el-col :span="8"><el-form-item label="姓名"><el-input v-model="manualForm.customer_name" placeholder="客户姓名" /></el-form-item></el-col>
          <el-col :span="8"><el-form-item label="手机"><el-input v-model="manualForm.phone" placeholder="04xx xxx xxx" /></el-form-item></el-col>
          <el-col :span="8"><el-form-item label="微信"><el-input v-model="manualForm.wechat" placeholder="微信号/昵称" /></el-form-item></el-col>
        </el-row>

        <el-row :gutter="12">
          <el-col :span="8"><el-form-item label="Suburb"><el-input v-model="manualForm.suburb" placeholder="Parramatta" /></el-form-item></el-col>
          <el-col :span="8"><el-form-item label="邮编"><el-input v-model="manualForm.postcode" placeholder="2150" /></el-form-item></el-col>
          <el-col :span="8"><el-form-item label="州"><el-input v-model="manualForm.state" placeholder="NSW" /></el-form-item></el-col>
        </el-row>

        <el-form-item label="完整地址">
          <el-input v-model="manualForm.address" placeholder="Unit 1, 62 Queen St, Parramatta NSW 2150" />
        </el-form-item>
        <el-row :gutter="12">
          <el-col :span="16"><el-form-item label="街道门牌"><el-input v-model="manualForm.street_address" placeholder="62 Queen St" /></el-form-item></el-col>
          <el-col :span="8"><el-form-item label="Unit"><el-input v-model="manualForm.unit_number" placeholder="可选" /></el-form-item></el-col>
        </el-row>

        <el-form-item label="配送备注">
          <el-input v-model="manualForm.delivery_note" type="textarea" :rows="2" placeholder="放门口 / 不按门铃 / 前台等" />
          <div class="note-chip-list">
            <button v-for="note in noteQuickActions" :key="note" type="button" @click="appendManualNote(note)">
              {{ note }}
            </button>
          </div>
        </el-form-item>

        <el-row :gutter="12">
          <el-col :span="8">
            <el-form-item label="金额">
              <el-input-number v-model="manualForm.amount" :min="0" :step="10" style="width: 100%;" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="收款方式">
              <el-select v-model="manualForm.pay_method" style="width: 100%;">
                <el-option label="转账" value="transfer" />
                <el-option label="现金" value="cash" />
                <el-option label="手动记录" value="manual" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="收款状态">
              <el-select v-model="manualForm.pay_status" style="width: 100%;">
                <el-option label="已收款，直接生效" value="paid" />
                <el-option label="待收款，先待确认" value="cash_due" />
                <el-option label="待支付" value="pending" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>

        <el-form-item label="内部备注">
          <el-input v-model="manualForm.internal_note" placeholder="例如：客户微信转账，后台录入" />
        </el-form-item>
        <el-form-item label="保存地址">
          <div class="manual-save-address">
            <el-checkbox v-model="manualForm.save_address">保存到客户常用地址</el-checkbox>
            <el-input v-if="manualForm.save_address" v-model="manualForm.address_label" placeholder="地址名称：家 / 公司" />
          </div>
        </el-form-item>
        <div class="manual-summary-card" :class="{ ready: manualReady }">
          <div>
            <span>保存结果</span>
            <strong>{{ manualOrderSummary }}</strong>
          </div>
          <div v-if="manualMissingFields.length" class="manual-check warn">
            还缺：{{ manualMissingFields.join('、') }}
          </div>
          <div v-else class="manual-check ok">关键字段已齐，可以保存</div>
          <div v-if="manualRecommendedFields.length" class="manual-check soft">
            建议补充：{{ manualRecommendedFields.join('、') }}
          </div>
        </div>
      </el-form>

      <template #footer>
        <el-button @click="showManualOrder = false">取消</el-button>
        <el-button type="primary" :loading="manualSubmitting" :disabled="!manualReady" @click="createManualOrder">保存真实订单</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<style scoped>
.orders-page {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.page-head h2 {
  margin: 0 0 6px;
}

.page-head {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 12px;
}

.page-head p {
  margin: 0;
  font-size: 13px;
}

.order-kpis {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 12px;
}

.kpi-card {
  text-align: left;
  border: 1px solid var(--line);
  background: #fff;
  border-radius: 14px;
  padding: 14px 16px;
  cursor: pointer;
  box-shadow: var(--shadow-xs);
  transition: border-color var(--motion-fast), box-shadow var(--motion-fast), transform var(--motion-fast), background var(--motion-fast);
}

.kpi-card:hover,
.kpi-card.active {
  transform: translateY(-1px);
  border-color: rgba(47, 128, 237, 0.36);
  box-shadow: 0 14px 32px rgba(15, 23, 42, 0.08);
}

.kpi-card span,
.kpi-card em {
  display: block;
  color: #6b7280;
  font-size: 12px;
  font-style: normal;
  font-weight: 700;
}

.kpi-card strong {
  display: block;
  margin: 7px 0 4px;
  color: var(--text);
  font-size: 30px;
  line-height: 1;
}

.kpi-card.danger strong { color: #f56c6c; }
.kpi-card.primary strong { color: var(--brand); }
.kpi-card.danger.active {
  background: linear-gradient(180deg, rgba(254, 242, 242, 0.94), #fff);
  border-color: rgba(239, 68, 68, 0.28);
}

.week-scope-bar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px;
  padding: 10px 12px;
  border: 1px solid var(--line);
  border-radius: 14px;
  background: rgba(255, 255, 255, 0.8);
}

.week-scope-bar > span {
  color: var(--text);
  font-size: 13px;
  font-weight: 800;
}

.week-scope-bar small {
  color: #6b7280;
  font-weight: 600;
}

.filter-bar {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  align-items: center;
  margin-bottom: 0;
}

.filter-input {
  min-width: 220px;
  flex: 1;
}

.filter-select {
  min-width: 130px;
}

.filter-count {
  font-size: 13px;
  color: #999;
  white-space: nowrap;
  margin-left: auto;
}

.filter-note {
  color: #6b7280;
  font-size: 12px;
  font-weight: 600;
}

.batch-bar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
  margin-bottom: 0;
}

.selected-count {
  color: #6b7280;
  font-size: 13px;
}

.child-orders-panel {
  padding: 8px 16px 12px 48px;
}

.child-orders-title {
  margin: 0 0 8px;
  font-size: 13px;
  font-weight: 600;
  color: var(--el-text-color-regular);
}

.order-main,
.customer-cell,
.money-cell {
  display: flex;
  flex-direction: column;
  gap: 4px;
  line-height: 1.35;
}

.order-main strong,
.customer-cell strong,
.money-cell strong {
  color: var(--text);
  font-weight: 900;
}

.order-main span,
.customer-cell span,
.customer-cell small,
.money-cell small {
  color: #6b7280;
  font-size: 12px;
  font-weight: 650;
}

.refund-mini {
  color: #dc2626 !important;
}

.refund-tag {
  display: inline-flex;
  align-items: center;
  height: 26px;
  padding: 0 10px;
  border-radius: 999px;
  background: #fef2f2;
  color: #dc2626;
  font-size: 12px;
  font-weight: 850;
}

:deep(.modern-refund-dialog .el-dialog) {
  border-radius: 26px;
  overflow: hidden;
  box-shadow: 0 30px 90px rgba(15, 23, 42, 0.24);
}

:deep(.modern-refund-dialog .el-dialog__header) {
  display: none;
}

:deep(.modern-refund-dialog .el-dialog__body) {
  padding: 0;
}

.refund-modal {
  position: relative;
  padding: 28px;
  background:
    radial-gradient(circle at 12% 0%, rgba(239, 68, 68, 0.08), transparent 34%),
    linear-gradient(180deg, #fff, #fbfbfd);
}

.refund-close {
  position: absolute;
  top: 16px;
  right: 16px;
  width: 34px;
  height: 34px;
  border: 0;
  border-radius: 999px;
  background: #f4f4f5;
  color: #71717a;
  font-size: 24px;
  line-height: 1;
  cursor: pointer;
  transition: transform var(--motion-fast), background var(--motion-fast), color var(--motion-fast);
}

.refund-close:hover {
  transform: scale(1.04);
  background: #e4e4e7;
  color: #18181b;
}

.refund-mark {
  width: 48px;
  height: 48px;
  display: grid;
  place-items: center;
  border-radius: 16px;
  background: #fef2f2;
  color: #dc2626;
  font-size: 20px;
}

.refund-modal h3 {
  margin: 18px 0 8px;
  color: var(--text);
  font-size: 24px;
  font-weight: 950;
  letter-spacing: 0;
}

.refund-modal p {
  margin: 0 0 18px;
  color: #6b7280;
  font-size: 14px;
  font-weight: 650;
  line-height: 1.65;
}

.refund-order-card {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
  margin-bottom: 18px;
  padding: 14px;
  border: 1px solid rgba(15, 23, 42, 0.08);
  border-radius: 18px;
  background: rgba(255, 255, 255, 0.76);
}

.refund-order-card div:first-child {
  grid-column: 1 / -1;
}

.refund-order-card span,
.refund-label {
  display: block;
  color: #71717a;
  font-size: 12px;
  font-weight: 800;
}

.refund-order-card strong {
  display: block;
  margin-top: 3px;
  color: #18181b;
  font-size: 14px;
  font-weight: 900;
}

.refund-label {
  margin: 14px 0 8px;
}

.refund-actions {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
  margin-top: 20px;
}

.ghost-action,
.danger-action {
  height: 44px;
  border: 0;
  border-radius: 14px;
  font-size: 14px;
  font-weight: 900;
  cursor: pointer;
  transition: transform var(--motion-fast), box-shadow var(--motion-fast), background var(--motion-fast);
}

.ghost-action {
  background: #f4f4f5;
  color: #27272a;
}

.danger-action {
  background: #18181b;
  color: #fff;
  box-shadow: 0 12px 26px rgba(24, 24, 27, 0.16);
}

.ghost-action:hover,
.danger-action:hover {
  transform: translateY(-1px);
}

.ghost-action:disabled,
.danger-action:disabled {
  opacity: 0.6;
  cursor: not-allowed;
  transform: none;
}

.progress-pill {
  width: fit-content;
  padding: 3px 8px;
  border-radius: 999px;
  background: rgba(47, 128, 237, 0.1);
  color: #2563eb;
  font-size: 12px;
  font-weight: 850;
  line-height: 1.2;
}

.progress-pill.complete {
  background: rgba(22, 163, 74, 0.1);
  color: #15803d;
}

.cycle-cell {
  display: flex;
  flex-direction: column;
  gap: 2px;
  line-height: 1.35;
}

.cycle-cell strong {
  color: var(--text);
  font-size: 12px;
  font-weight: 800;
}

.cycle-cell span {
  color: var(--text);
  font-size: 12px;
  font-weight: 800;
}

.cycle-cell small {
  color: #6b7280;
  font-size: 12px;
}

.manual-order-tip {
  margin-bottom: 16px;
  padding: 10px 12px;
  border: 1px solid rgba(47, 128, 237, 0.16);
  background: rgba(47, 128, 237, 0.06);
  border-radius: 12px;
  color: #2563eb;
  font-size: 13px;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.manual-import-actions,
.clipboard-import-actions {
  display: inline-flex;
  align-items: center;
  justify-content: flex-end;
  gap: 8px;
  flex-wrap: wrap;
}

.manual-import-actions button {
  border: 1px solid rgba(37, 99, 235, 0.18);
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.82);
  color: #1d4ed8;
  padding: 7px 12px;
  font-size: 12px;
  font-weight: 800;
  cursor: pointer;
  box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
  transition: transform 0.2s cubic-bezier(0.22, 1, 0.36, 1), background 0.2s ease, border-color 0.2s ease;
}

.manual-import-actions button:hover {
  transform: translateY(-1px);
  background: #fff;
  border-color: rgba(37, 99, 235, 0.32);
}

.manual-assist-panel {
  display: grid;
  grid-template-columns: minmax(0, 1.35fr) minmax(220px, 0.9fr);
  gap: 12px;
  margin-bottom: 16px;
}

.assist-block {
  padding: 14px;
  border: 1px solid rgba(148, 163, 184, 0.22);
  border-radius: 18px;
  background:
    linear-gradient(180deg, rgba(255, 255, 255, 0.92), rgba(248, 250, 252, 0.88));
}

.assist-title {
  display: flex;
  flex-direction: column;
  gap: 3px;
  margin-bottom: 10px;
}

.assist-title strong {
  color: #111827;
  font-size: 14px;
  font-weight: 900;
}

.assist-title span,
.address-loading {
  color: #64748b;
  font-size: 12px;
}

.address-loading {
  margin-top: 8px;
}

.address-chip-list,
.quick-actions,
.note-chip-list {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}

.address-chip-list {
  margin-top: 10px;
}

.address-chip,
.quick-actions button,
.note-chip-list button {
  border: 1px solid rgba(148, 163, 184, 0.24);
  background: #fff;
  color: #334155;
  border-radius: 999px;
  cursor: pointer;
  transition: transform 0.2s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.2s ease, box-shadow 0.2s ease;
}

.address-chip:hover,
.quick-actions button:hover,
.note-chip-list button:hover {
  transform: translateY(-1px);
  border-color: rgba(37, 99, 235, 0.28);
  box-shadow: 0 6px 18px rgba(15, 23, 42, 0.06);
}

.address-chip {
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 2px;
  min-width: 138px;
  max-width: 220px;
  padding: 9px 12px;
  border-radius: 14px;
  text-align: left;
}

.address-chip strong {
  color: #111827;
  font-size: 13px;
  font-weight: 850;
}

.address-chip span {
  color: #64748b;
  font-size: 12px;
}

.address-chip em {
  position: absolute;
  top: 8px;
  right: 10px;
  color: #2563eb;
  font-size: 11px;
  font-style: normal;
  font-weight: 900;
}

.quick-actions button,
.note-chip-list button {
  padding: 7px 11px;
  font-size: 12px;
  font-weight: 800;
}

.note-chip-list {
  width: 100%;
  margin-top: 8px;
}

.clipboard-import-panel {
  margin: -4px 0 16px;
  padding: 14px;
  border-radius: 16px;
  background: #f8fafc;
  border: 1px solid rgba(148, 163, 184, 0.24);
}

.clipboard-import-head {
  display: flex;
  flex-direction: column;
  gap: 3px;
  margin-bottom: 10px;
}

.clipboard-import-head strong {
  color: #111827;
  font-size: 14px;
}

.clipboard-import-head span {
  color: #64748b;
  font-size: 12px;
}

.clipboard-import-actions {
  margin-top: 10px;
}

.manual-form :deep(.el-form-item) {
  margin-bottom: 14px;
}

.manual-save-address {
  display: grid;
  grid-template-columns: auto minmax(180px, 260px);
  align-items: center;
  gap: 12px;
  width: 100%;
}

.manual-summary-card {
  display: grid;
  gap: 8px;
  margin-top: 2px;
  padding: 14px;
  border-radius: 18px;
  background: #fff7ed;
  border: 1px solid rgba(251, 146, 60, 0.18);
}

.manual-summary-card.ready {
  background: #f0fdf4;
  border-color: rgba(34, 197, 94, 0.18);
}

.manual-summary-card span {
  display: block;
  color: #64748b;
  font-size: 12px;
  font-weight: 800;
}

.manual-summary-card strong {
  display: block;
  margin-top: 3px;
  color: #111827;
  font-size: 14px;
  font-weight: 900;
  line-height: 1.5;
}

.manual-check {
  width: fit-content;
  padding: 4px 9px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 850;
}

.manual-check.warn {
  background: rgba(251, 146, 60, 0.14);
  color: #c2410c;
}

.manual-check.ok {
  background: rgba(34, 197, 94, 0.14);
  color: #15803d;
}

.manual-check.soft {
  background: rgba(100, 116, 139, 0.1);
  color: #475569;
}

@media (max-width: 1000px) {
  .order-kpis {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .page-head {
    flex-direction: column;
  }

  .manual-save-address {
    grid-template-columns: 1fr;
  }

  .manual-assist-panel {
    grid-template-columns: 1fr;
  }

  .manual-order-tip {
    align-items: flex-start;
    flex-direction: column;
  }
}
</style>

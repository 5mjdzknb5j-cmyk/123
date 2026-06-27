<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted, nextTick, watch } from 'vue'
import { useRouter } from 'vue-router'
import { usePlansStore } from '@/stores/plans'
import { useOrdersStore } from '@/stores/orders'
import { useUserStore } from '@/stores/user'
import { publicApi } from '@/api/public'
import { paymentApi } from '@/api/payment'
import { userAuthApi } from '@/api/userAuth'
import { usePublicModalMotion } from '@/composables/useGsapMotion'
import { useStripe } from '@/composables/useStripe'
import ImageUploader from '@/components/ImageUploader.vue'
import AddressSearch from '@/components/AddressSearch.vue'

const STRIPE_STEP = 4
const SUCCESS_STEP = 5

const props = defineProps<{ defaultMonthly?: boolean }>()
const emit = defineEmits<{ close: []; order: [] }>()
const router = useRouter()

const plansStore = usePlansStore()
const ordersStore = useOrdersStore()
const userStore = useUserStore()
const { initStripe, createElements, mountPaymentElement, confirmPayment, stripeLoading, stripeError } =
  useStripe()

const step = ref(1)
const selectedPlan = ref(props.defaultMonthly ? 'monthly' : 'weekly')
const selectedCycle = ref<number | null>(null)
const showPlanPicker = ref(false)
const stripeContainerRef = ref<HTMLElement | null>(null)
const stripeStepLoading = ref(false)
const modalOverlayRef = ref<HTMLElement | null>(null)
const modalCardRef = ref<HTMLElement | null>(null)

const form = ref({
  customer_name: '',
  phone: '',
  email: '',
  wechat: '',
  suburb: '',
  address: '',
  unit_number: '',
  street_address: '',
  postcode: '',
  state: '',
  country: '',
  delivery_note: '',
  placement_image: '',
  drink_choice: 'water',
})

const addressFields = ref({
  suburb: '',
  address: '',
  street_address: '',
  unit_number: '',
  postcode: '',
  state: '',
  country: '',
})

watch(
  addressFields,
  (val) => {
    form.value.suburb = val.suburb
    form.value.address = val.address
    form.value.street_address = val.street_address
    form.value.unit_number = val.unit_number
    form.value.postcode = val.postcode
    form.value.state = val.state
    form.value.country = val.country
  },
  { deep: true },
)

const payMethod = ref<'stripe' | 'redeem' | 'transfer' | 'cash'>('transfer')
const redeemCode = ref('')
const redeemResult = ref<any>(null)
const redeemChecking = ref(false)
const redeemSectionRef = ref<HTMLElement | null>(null)
const redeemInputRef = ref<HTMLInputElement | null>(null)
const submitting = ref(false)
const orderResult = ref<any>(null)

const stripeEnabled = ref(false)
const publishableKey = ref('')
const paymentError = ref('')
const stripeReady = ref(false)

const savedAddresses = ref<any[]>([])
const walletCoupons = ref<any[]>([])
const selectedAddrId = ref<number | null>(null)
const isLoggedIn = computed(() => !!localStorage.getItem('user_token'))
const saveAddress = ref(true)
const addressLabel = ref('家')
const showAddressSearch = ref(false)

const fieldErrors = ref<Record<string, string>>({})

const stepLabels = ['选日期', '填信息', '支付'] as const
let lockedScrollY = 0
let previousBodyOverflow = ''
let previousBodyPosition = ''
let previousBodyTop = ''
let previousBodyWidth = ''
let documentScrollLocked = false

usePublicModalMotion(modalOverlayRef, modalCardRef, step)

const progressPercent = computed(() => {
  if (step.value >= STRIPE_STEP) return '100%'
  if (step.value === 3) return '100%'
  if (step.value === 2) return '50%'
  return '0%'
})

function changePlan(code: string) {
  selectedPlan.value = code
  selectedCycle.value = null
  showPlanPicker.value = false
}

function closeFromBackdrop() {
  if (window.innerWidth <= 640) return
  closeModal()
}

function lockDocumentScroll() {
  lockedScrollY = window.scrollY
  previousBodyOverflow = document.body.style.overflow
  previousBodyPosition = document.body.style.position
  previousBodyTop = document.body.style.top
  previousBodyWidth = document.body.style.width
  document.body.style.overflow = 'hidden'
  document.body.style.position = 'fixed'
  document.body.style.top = `-${lockedScrollY}px`
  document.body.style.width = '100%'
  documentScrollLocked = true
}

function unlockDocumentScroll() {
  if (!documentScrollLocked) return
  document.body.style.overflow = previousBodyOverflow
  document.body.style.position = previousBodyPosition
  document.body.style.top = previousBodyTop
  document.body.style.width = previousBodyWidth
  window.scrollTo(0, lockedScrollY)
  documentScrollLocked = false
}

function closeModal() {
  unlockDocumentScroll()
  emit('close')
}

async function closeAndGoMyOrders() {
  closeModal()
  await nextTick()
  await router.push('/my/orders')
  requestAnimationFrame(() => window.scrollTo({ top: 0, left: 0, behavior: 'auto' }))
}

function applySavedAddress(a: any) {
  if (!a) return
  selectedAddrId.value = a.id ?? null
  showAddressSearch.value = false
  saveAddress.value = false
  form.value.customer_name = a.contact_name || form.value.customer_name
  applySafePhone(a.contact_phone || form.value.phone)
  form.value.wechat = a.contact_wechat || form.value.wechat
  form.value.delivery_note = a.delivery_note || form.value.delivery_note
  form.value.placement_image = a.placement_image || form.value.placement_image
  addressFields.value = {
    ...addressFields.value,
    suburb: a.suburb ?? '',
    address: a.address ?? '',
    street_address: a.street_address ?? a.address ?? '',
    unit_number: a.unit_number ?? '',
    postcode: a.postcode ?? '',
    state: a.state ?? '',
    country: a.country ?? '',
  }
}

const selectedSavedAddress = computed(() =>
  savedAddresses.value.find((a: any) => a.id === selectedAddrId.value) || null,
)

const shouldShowAddressSearch = computed(() =>
  !isLoggedIn.value || !savedAddresses.value.length || showAddressSearch.value || !selectedSavedAddress.value,
)

function startNewAddress() {
  selectedAddrId.value = null
  showAddressSearch.value = true
  saveAddress.value = true
  addressFields.value = {
    suburb: '',
    address: '',
    street_address: '',
    unit_number: '',
    postcode: '',
    state: '',
    country: '',
  }
  delete fieldErrors.value.address
}

function selectedAddressMeta(a: any) {
  return [a?.suburb, a?.state, a?.postcode].filter(Boolean).join(' ')
}

function selectedAddressContact(a: any) {
  return [
    a?.contact_name,
    a?.contact_phone,
    a?.contact_wechat ? `微信：${a.contact_wechat}` : '',
  ].filter(Boolean).join(' · ')
}

const filteredCycles = computed(() => plansStore.cycles.filter((c: any) => c.plan_code === selectedPlan.value))
const currentPlan = computed(() => plansStore.plans.find((p: any) => p.code === selectedPlan.value))
const planPrice = computed(() => Number(currentPlan.value?.price ?? 0))
const hasValidRedeem = computed(() => !!redeemResult.value && !redeemResult.value.error)
const redeemDiscountAmount = computed(() => {
  if (!hasValidRedeem.value) return 0
  if (redeemResult.value.type === 'full' || redeemResult.value.type === 'cash_paid' || redeemResult.value.type === 'cash_due') {
    return planPrice.value
  }
  return Math.min(planPrice.value, Number(redeemResult.value.discount ?? 0))
})
const redeemDiscountLabel = computed(() => {
  if (!hasValidRedeem.value) return '兑换码抵扣'
  if (redeemResult.value.type === 'cash_paid' || redeemResult.value.type === 'cash_due') return '兑换码现金已收'
  return '优惠抵扣'
})
const availableWalletCoupons = computed(() =>
  walletCoupons.value.filter((c: any) =>
    c.status === 'available' && (!c.applies_to || c.applies_to === 'all' || c.applies_to === selectedPlan.value),
  ),
)
const selectedCouponCode = computed(() => redeemCode.value.trim().toUpperCase())
const selectedWalletCoupon = computed(() =>
  availableWalletCoupons.value.find((c: any) => String(c.code || '').toUpperCase() === selectedCouponCode.value) || null,
)

const orderAmount = computed(() => {
  if (hasValidRedeem.value) return Math.max(0, planPrice.value - redeemDiscountAmount.value)
  return planPrice.value
})

const isRedeemZeroOrder = computed(
  () => !!redeemResult.value && !redeemResult.value.error && orderAmount.value === 0,
)

const isMonthly = computed(() => selectedPlan.value === 'monthly')

const monthlyStartCycles = computed(() => {
  return filteredCycles.value
})

const monthlyCycles = computed(() => {
  if (!isMonthly.value || !selectedCycle.value) return []
  const cycles = filteredCycles.value
  const idx = cycles.findIndex((c: any) => c.id === selectedCycle.value)
  if (idx === -1 || cycles.length - idx < 4) return []
  return cycles.slice(idx, idx + 4)
})

const selectedCycleInfo = computed(() => filteredCycles.value.find((c: any) => c.id === selectedCycle.value))

const fullAddressFormatted = computed(() => {
  const u = form.value.unit_number?.trim()
  const parts = [
    u ? `Unit ${u}` : '',
    form.value.street_address?.trim(),
    form.value.suburb?.trim(),
    [form.value.state, form.value.postcode].filter(Boolean).join(' ').trim(),
    form.value.country?.trim(),
  ].filter(Boolean)
  const line = parts.join(', ')
  return line || [form.value.suburb, form.value.address].filter(Boolean).join(', ')
})

const drinkOptions = [
  { value: 'water', label: '水/饮品（默认）' },
  { value: 'soup', label: '换汤' },
  { value: 'either', label: '无所谓' },
] as const

const addressLabelOptions = [
  { label: '家', icon: 'fas fa-house' },
  { label: '公司', icon: 'fas fa-briefcase' },
  { label: '学校/宿舍', icon: 'fas fa-graduation-cap' },
  { label: '其他', icon: 'fas fa-location-dot' },
] as const

const notePresets = ['放门口', '放门口左侧', '不要按门铃', '到门口请发微信'] as const

function drinkLabel(v: string) {
  return drinkOptions.find((d) => d.value === v)?.label ?? v
}

function setAddressLabel(label: string) {
  addressLabel.value = label
}

function iconForAddressLabel(label?: string) {
  const normalized = label === '学校' ? '学校/宿舍' : label
  return addressLabelOptions.find((item) => item.label === normalized)?.icon || 'fas fa-location-dot'
}

function applyDeliveryNotePreset(note: string) {
  form.value.delivery_note = note
  delete fieldErrors.value.delivery_note
}

function money(v: number) {
  const n = Number(v || 0)
  return Number.isInteger(n) ? String(n) : n.toFixed(2)
}

function couponValueLabel(coupon: any) {
  if (coupon.type === 'full') return '全额抵扣'
  if (coupon.type === 'cash_paid' || coupon.type === 'cash_due') return '兑换码现金已收'
  return coupon.amount ? `$${money(Number(coupon.amount))} 抵扣` : '可使用'
}

function couponSubLabel(coupon: any) {
  if (coupon.expires_at) return `有效期至 ${String(coupon.expires_at).slice(0, 10)}`
  return '长期有效'
}

function readableApiError(error: any, fallback = '网络异常，请稍后重试') {
  const data = error?.response?.data
  if (typeof data === 'string' && data.trim()) {
    return error?.response?.status >= 500 ? '服务器处理订单时出错，请稍后再试' : data.trim()
  }
  const candidates = [data?.msg, data?.detail]
  for (const item of candidates) {
    if (typeof item === 'string' && item.trim()) return item
  }
  if (error?.response?.status >= 500) return '服务器处理订单时出错，请稍后再试'
  if (typeof error?.message === 'string' && !/^Request failed with status code/i.test(error.message)) {
    return error.message
  }
  return fallback
}

function completeCreatedOrder(data: any) {
  orderResult.value = data
  if (payMethod.value === 'redeem' && isRedeemZeroOrder.value) {
    orderResult.value = { ...orderResult.value, amount: 0, pay_method: 'redeem', pay_status: 'paid' }
  }
  step.value = SUCCESS_STEP
  emit('order')
  void saveCurrentAddressIfNeeded().catch(() => {})
}

function normalizePhone(raw: string) { return raw.replace(/[\s-]/g, '') }
function looksLikeEmail(raw?: string | null): boolean {
  return !!raw && raw.includes('@')
}
function validatePhone(raw: string): boolean {
  return /^(\+?61|0)?4\d{8}$|^1[3-9]\d{9}$|^\+?861[3-9]\d{9}$/.test(normalizePhone(raw))
}
function applySafePhone(raw?: string | null) {
  const phone = String(raw || '').trim()
  if (phone && !looksLikeEmail(phone) && validatePhone(phone)) {
    form.value.phone = form.value.phone || phone
  } else if (looksLikeEmail(form.value.phone)) {
    form.value.phone = ''
  }
}

watch(
  () => form.value.phone,
  (value) => {
    if (looksLikeEmail(value)) {
      form.value.phone = ''
    }
  },
)

function onPhoneInput() {
  if (looksLikeEmail(form.value.phone)) form.value.phone = ''
  delete fieldErrors.value.phone
}

function sameAddress(a: any) {
  const currentStreet = (form.value.street_address || form.value.address || '').trim().toLowerCase()
  const currentPostcode = (form.value.postcode || '').trim().toLowerCase()
  const currentSuburb = (form.value.suburb || '').trim().toLowerCase()
  return (
    ((a.street_address || a.address || '').trim().toLowerCase() === currentStreet) &&
    ((a.postcode || '').trim().toLowerCase() === currentPostcode) &&
    ((a.suburb || '').trim().toLowerCase() === currentSuburb)
  )
}

async function saveCurrentAddressIfNeeded() {
  if (!isLoggedIn.value) return
  if (!form.value.address?.trim() && !form.value.street_address?.trim()) return

  const currentPayload = {
    label: addressLabel.value.trim() || '常用地址',
    contact_name: form.value.customer_name || '',
    contact_phone: form.value.phone || '',
    contact_wechat: form.value.wechat || '',
    suburb: form.value.suburb || '',
    address: form.value.address || fullAddressFormatted.value,
    unit_number: form.value.unit_number || '',
    street_address: form.value.street_address || '',
    postcode: form.value.postcode || '',
    state: form.value.state || '',
    country: form.value.country || 'Australia',
    delivery_note: form.value.delivery_note || '',
    placement_image: form.value.placement_image || '',
  }

  if (selectedAddrId.value) {
    const selected = savedAddresses.value.find((a: any) => a.id === selectedAddrId.value)
    if (!selected) return
    const shouldPatch = [
      'contact_name',
      'contact_phone',
      'contact_wechat',
      'delivery_note',
      'placement_image',
    ].some((key) => String(selected[key] || '') !== String((currentPayload as any)[key] || ''))
    if (!shouldPatch) return
    try {
      const res = await userAuthApi.updateAddress(selectedAddrId.value, {
        ...currentPayload,
        label: selected.label || currentPayload.label,
        is_default: !!selected.is_default,
      })
      if (res.ok) {
        savedAddresses.value = savedAddresses.value.map((a: any) =>
          a.id === selectedAddrId.value ? { ...a, ...currentPayload, label: selected.label || currentPayload.label } : a,
        )
      }
    } catch {
      /* 地址补全失败不影响下单 */
    }
    return
  }

  if (!saveAddress.value) return
  if (savedAddresses.value.some(sameAddress)) return

  try {
    const res = await userAuthApi.createAddress({
      ...currentPayload,
      is_default: savedAddresses.value.length === 0,
    })
    if (res.ok && res.data) {
      savedAddresses.value = [res.data, ...savedAddresses.value]
      selectedAddrId.value = res.data.id
    }
  } catch {
    /* 地址记忆失败不影响下单 */
  }
}

onMounted(async () => {
  lockDocumentScroll()
  try {
    const res = await paymentApi.getConfig()
    if (res.ok && res.data.stripe_enabled) {
      stripeEnabled.value = true
      publishableKey.value = res.data.publishable_key
      payMethod.value = 'stripe'
      initStripe(res.data.publishable_key)
    } else {
      payMethod.value = 'redeem'
    }
  } catch { payMethod.value = 'redeem' }

  if (isLoggedIn.value) {
    if (!userStore.userInfo) {
      await userStore.fetchProfile()
    }
    if (userStore.userInfo) {
      const u = userStore.userInfo as any
      form.value.customer_name = form.value.customer_name || userStore.userInfo.name || ''
      applySafePhone(userStore.userInfo.phone)
      form.value.email = form.value.email || userStore.userInfo.email || ''
      form.value.wechat = form.value.wechat || u.wechat || ''
    }
    try {
      const addrRes = await userAuthApi.getAddresses()
      if (addrRes.ok) {
        savedAddresses.value = addrRes.data
        const defaultAddr = addrRes.data.find((a: any) => a.is_default)
        if (defaultAddr) {
          applySavedAddress(defaultAddr)
        } else if (addrRes.data[0]) {
          applySavedAddress(addrRes.data[0])
        } else {
          showAddressSearch.value = true
          saveAddress.value = true
        }
      }
    } catch { /* no addresses */ }
    try {
      const benefitsRes = await userAuthApi.request('GET', '/api/auth/benefits')
      if (benefitsRes.ok) walletCoupons.value = benefitsRes.data?.coupons || []
    } catch { /* no coupons */ }
  }
})

onUnmounted(() => {
  unlockDocumentScroll()
})

function validateStep1(): boolean { return selectedCycle.value != null }

function validateStep2(): boolean {
  const err: Record<string, string> = {}
  if (!form.value.customer_name?.trim()) err.customer_name = '请填写姓名'
  if (!form.value.phone?.trim()) err.phone = '请填写手机号'
  else if (!validatePhone(form.value.phone)) err.phone = '手机号格式不正确'
  if (!form.value.wechat?.trim()) err.wechat = '请填写微信昵称'
  if (!form.value.address?.trim()) err.address = '请填写配送地址'
  else if (!form.value.suburb?.trim()) err.address = '地址里需要包含 suburb'
  else if (!/^\d{4}$/.test(String(form.value.postcode || '').trim())) err.address = '地址里需要包含 4 位 postcode'
  if (!form.value.delivery_note?.trim()) err.delivery_note = '请填写放置位置'
  fieldErrors.value = err
  return Object.keys(err).length === 0
}

function goNext() {
  if (step.value === 1 && !validateStep1()) return
  if (step.value === 2 && !validateStep2()) return
  if (step.value < 3) step.value++
}

function goBack() {
  if (step.value === STRIPE_STEP) {
    step.value = 3
    elementMounted = false
    stripeReady.value = false
    stripeStepLoading.value = false
    return
  }
  if (step.value > 1) step.value--
}

function goToStep(n: number) {
  if (n < step.value) step.value = n
  else if (n === 2 && validateStep1()) step.value = 2
  else if (n === 3 && validateStep1() && validateStep2()) step.value = 3
}

let elementMounted = false
async function mountStripeElement(clientSecret: string) {
  if (elementMounted) return
  await initStripe(publishableKey.value)
  createElements(clientSecret)
  await nextTick()
  const container = stripeContainerRef.value
  if (!container) return
  const pe = mountPaymentElement(container)
  if (pe) {
    pe.on('ready', () => { stripeReady.value = true })
    elementMounted = true
    setTimeout(() => { stripeReady.value = true }, 5000)
  }
}

async function focusRedeemSection() {
  await nextTick()
  redeemSectionRef.value?.scrollIntoView({ behavior: 'smooth', block: 'nearest' })
  redeemInputRef.value?.focus()
}

function selectPaymentOption(mode: 'stripe' | 'redeem') {
  payMethod.value = mode
  if (mode === 'redeem') void focusRedeemSection()
}

function selectStripePayment() {
  if (!stripeEnabled.value) return
  selectPaymentOption('stripe')
}

async function validateRedeem() {
  const code = redeemCode.value.trim()
  if (!code) return
  redeemChecking.value = true
  paymentError.value = ''
  try {
    const res = await publicApi.validateRedeem(code, selectedPlan.value, currentPlan.value?.price, {
      phone: form.value.phone,
      email: form.value.email,
      customer_name: form.value.customer_name,
    })
    redeemResult.value = res.ok ? res.data : { error: res.msg || '兑换码不可用' }
    if (res.ok) payMethod.value = 'redeem'
  } catch (error: any) {
    redeemResult.value = { error: readableApiError(error, '兑换码验证失败，请稍后重试') }
  } finally {
    redeemChecking.value = false
  }
}

async function selectWalletCoupon(coupon: any) {
  redeemCode.value = String(coupon.code || '').toUpperCase()
  redeemResult.value = null
  paymentError.value = ''
  payMethod.value = 'redeem'
  await validateRedeem()
}

function onRedeemInput() {
  redeemCode.value = redeemCode.value.trim().toUpperCase()
  redeemResult.value = null
  paymentError.value = ''
}

function clearRedeem() {
  redeemCode.value = ''
  redeemResult.value = null
  redeemChecking.value = false
  paymentError.value = ''
  if (payMethod.value === 'redeem') {
    payMethod.value = stripeEnabled.value ? 'stripe' : 'transfer'
  }
}

function validateRedeemForSubmit(): boolean {
  if (payMethod.value !== 'redeem') return true
  if (!redeemCode.value.trim()) { paymentError.value = '请输入兑换码'; return false }
  if (!redeemResult.value || redeemResult.value.error) { paymentError.value = '请先验证兑换码'; return false }
  return true
}

async function submit() {
  paymentError.value = ''
  if (payMethod.value === 'redeem') {
    if (!validateRedeemForSubmit()) return
    await submitNormal()
  } else if (payMethod.value === 'stripe') {
    if (!stripeEnabled.value) {
      paymentError.value = '在线支付接口已保留，配置 Stripe 密钥后即可启用'
      return
    }
    await submitWithStripe()
  } else {
    await submitNormal()
  }
}

function buildOrderPayload() {
  return {
    plan_code: selectedPlan.value,
    cycle_id: selectedCycle.value,
    ...form.value,
    pay_method: payMethod.value,
    redeem_code: redeemCode.value.trim() || undefined,
  }
}

async function submitNormal() {
  submitting.value = true
  paymentError.value = ''
  try {
    const res = await ordersStore.createOrder({ ...buildOrderPayload(), pay_method: payMethod.value })
    if (res.ok) {
      completeCreatedOrder(res.data)
    } else {
      paymentError.value = res.msg || '下单失败，请重试'
    }
  } catch (error: any) { paymentError.value = readableApiError(error, '下单失败，请稍后重试') }
  finally { submitting.value = false }
}

async function submitWithStripe() {
  submitting.value = true
  paymentError.value = ''
  stripeReady.value = false
  stripeStepLoading.value = true
  step.value = STRIPE_STEP
  await nextTick()

  try {
    const orderRes = await ordersStore.createOrder({ ...buildOrderPayload(), pay_method: 'stripe' })
    if (!orderRes.ok) {
      paymentError.value = orderRes.msg || '下单失败'
      step.value = 3; stripeStepLoading.value = false; return
    }

    orderResult.value = { ...orderRes.data, _awaitingPayment: true }
    void saveCurrentAddressIfNeeded().catch(() => {})

    const intentRes = await paymentApi.createPaymentIntent(orderRes.data.order_no)
    if (!intentRes.ok) {
      paymentError.value = intentRes.msg || '创建支付失败'
      orderResult.value = orderRes.data
      step.value = SUCCESS_STEP; emit('order'); stripeStepLoading.value = false; return
    }

    orderResult.value._clientSecret = intentRes.data.client_secret
    stripeStepLoading.value = false
    await nextTick()
    await mountStripeElement(intentRes.data.client_secret)
  } catch (error: any) {
    paymentError.value = readableApiError(error, '下单失败，请稍后重试')
    step.value = 3
  } finally {
    stripeStepLoading.value = false
    submitting.value = false
  }
}

async function confirmStripePayment() {
  submitting.value = true
  paymentError.value = ''
  const result = await confirmPayment()
  if (result.error) { submitting.value = false; paymentError.value = result.error.message || '支付失败'; return }
  try {
    const orderNo = orderResult.value?.order_no
    const piId = (result as any).paymentIntent?.id
    if (orderNo) await paymentApi.verifyPayment(orderNo, piId)
  } catch { /* webhook fallback */ }
  submitting.value = false
  if (orderResult.value) orderResult.value.pay_status = 'paid'
  step.value = SUCCESS_STEP
  emit('order')
}

async function goToCheckout() {
  if (!orderResult.value?.order_no) return
  submitting.value = true
  const res = await paymentApi.createCheckoutSession(orderResult.value.order_no)
  submitting.value = false
  if (res.ok) window.location.href = res.data.checkout_url
  else paymentError.value = res.msg || '创建支付页面失败'
}

function fmtCycleDate(d: string) {
  if (!d) return ''
  const [, m, day] = d.split('-')
  return `${parseInt(m!)}/${parseInt(day!)}`
}
</script>

<template>
  <div ref="modalOverlayRef" class="modal-overlay" @click.self="closeFromBackdrop">
    <div ref="modalCardRef" class="modal-card">
      <button class="close-btn" type="button" @click="closeModal"><i class="fas fa-times" /></button>

      <!-- Header -->
      <div v-if="step <= 3" class="booking-header">
        <h2>预约下单</h2>
        <p>只需 3 步 · 全程不到 1 分钟</p>
      </div>

      <!-- Progress bar (3 steps) -->
      <div v-if="step <= 3" class="booking-progress" :style="{ '--progress': progressPercent }">
        <div
          v-for="(label, idx) in stepLabels" :key="idx"
          class="progress-step"
          :class="{ active: step === idx + 1, done: step > idx + 1 }"
          @click="goToStep(idx + 1)"
        >
          <div class="progress-circle">
            <i v-if="step > idx + 1" class="fas fa-check" style="font-size:11px;" />
            <span v-else>{{ idx + 1 }}</span>
          </div>
          <div class="progress-label">{{ label }}</div>
        </div>
      </div>

      <!-- Plan summary bar (shown on all 3 steps) -->
      <div v-if="step <= 3 && currentPlan" class="plan-summary-bar">
        <span class="plan-tag">{{ isMonthly ? '月卡' : '基础' }}</span>
        <div class="plan-summary-info">
          <div class="plan-summary-name">{{ currentPlan.name }}</div>
          <div class="plan-summary-sub">{{ isMonthly ? '4 周 · 20 餐' : '5 天 · 5 餐' }}</div>
        </div>
        <div class="plan-summary-right">
          <div class="plan-summary-price">${{ currentPlan.price }}</div>
          <button type="button" class="change-plan-link" @click="showPlanPicker = !showPlanPicker">更换套餐</button>
        </div>
      </div>

      <!-- Plan picker overlay -->
      <div v-if="showPlanPicker" class="plan-picker">
        <button
          v-for="p in plansStore.plans" :key="p.code"
          type="button"
          class="plan-pick-item"
          :class="{ active: selectedPlan === p.code }"
          @click="changePlan(p.code)"
        >
          <span class="plan-pick-name">{{ p.name }}</span>
          <span class="plan-pick-price">${{ p.price }}</span>
        </button>
      </div>

      <!-- ===== Step 1: 选日期 ===== -->
      <div v-if="step === 1" class="step-content">
        <h3>选择起始周</h3>
        <p class="step-desc">{{ isMonthly ? '从此周开始，连续 4 周配送' : '选择你想要开始送餐的那一周' }}</p>

        <div v-if="(isMonthly ? monthlyStartCycles : filteredCycles).length" class="weeks-list">
          <div
            v-for="c in (isMonthly ? monthlyStartCycles : filteredCycles)" :key="c.id"
            class="week-option" :class="{ selected: selectedCycle === c.id }"
            @click="selectedCycle = c.id"
          >
            <div class="week-info">
              <div class="week-dates">{{ fmtCycleDate(c.start_date) }} - {{ fmtCycleDate(c.end_date) }}（周一起）</div>
              <div class="week-meta">5 天配送 · 周一到周五</div>
            </div>
            <div class="week-check"><i class="fas fa-check" style="font-size:11px;"></i></div>
          </div>
        </div>
        <p v-else class="empty-hint">{{ isMonthly ? '当前没有可用的 4 周连续起始周' : '当前套餐暂无可选周期' }}</p>

        <div class="step-actions">
          <button class="btn-back" type="button" @click="closeModal">返回套餐</button>
          <button class="btn-next" type="button" :disabled="!validateStep1()" @click="goNext">
            下一步 <i class="fas fa-arrow-right"></i>
          </button>
        </div>
      </div>

      <!-- ===== Step 2: 填信息 ===== -->
      <div v-else-if="step === 2" class="step-content">
        <h3>填写配送信息</h3>
        <p class="step-desc">姓名、手机号、地址必填，准确才能准时送到。</p>

        <div class="form-grid-2">
          <div class="form-row">
            <label>姓名 *</label>
            <input v-model="form.customer_name" name="customer_name" autocomplete="name" placeholder="您的称呼" :class="{ 'input-error': fieldErrors.customer_name }" @input="delete fieldErrors.customer_name" />
            <span v-if="fieldErrors.customer_name" class="field-error">{{ fieldErrors.customer_name }}</span>
          </div>
          <div class="form-row">
            <label>手机号 *</label>
            <input v-model="form.phone" name="phone" autocomplete="tel" type="tel" placeholder="04XX XXX XXX" inputmode="tel" :class="{ 'input-error': fieldErrors.phone }" @input="onPhoneInput" />
            <span v-if="fieldErrors.phone" class="field-error">{{ fieldErrors.phone }}</span>
          </div>
        </div>

        <div class="form-row">
          <label>微信昵称 * <span class="hint">用于核对订单</span></label>
          <input v-model="form.wechat" name="wechat" autocomplete="off" placeholder="微信号或微信昵称" :class="{ 'input-error': fieldErrors.wechat }" @input="delete fieldErrors.wechat" />
          <span v-if="fieldErrors.wechat" class="field-error">{{ fieldErrors.wechat }}</span>
        </div>

        <div class="form-row">
          <label>配送地址 * <span class="hint">{{ shouldShowAddressSearch ? '搜索完整地址后自动识别 suburb 和 postcode' : '已使用你的默认地址' }}</span></label>

          <div v-if="!shouldShowAddressSearch && selectedSavedAddress" class="selected-address-panel">
            <div class="selected-address-icon">
              <i :class="iconForAddressLabel(selectedSavedAddress.label)"></i>
            </div>
            <div class="selected-address-copy">
              <strong>{{ selectedSavedAddress.label || '默认地址' }}</strong>
              <span>{{ selectedSavedAddress.address }}</span>
              <small>{{ selectedAddressMeta(selectedSavedAddress) }}</small>
              <em>{{ selectedAddressContact(selectedSavedAddress) }}</em>
            </div>
            <button type="button" class="selected-address-action" @click="startNewAddress">
              新增地址
            </button>
          </div>
          <p v-if="selectedSavedAddress && !selectedSavedAddress.contact_phone" class="address-inline-note">
            这个旧地址还缺联系电话，填完手机号后会自动补到这个地址里。
          </p>

          <div v-if="isLoggedIn && savedAddresses.length" class="saved-address-chips">
            <span>{{ shouldShowAddressSearch ? '也可以使用已保存地址' : '切换地址' }}</span>
            <button
              v-for="a in savedAddresses"
              :key="a.id"
              type="button"
              class="address-chip"
              :class="{ active: selectedAddrId === a.id }"
              @click="applySavedAddress(a)"
            >
              <i :class="iconForAddressLabel(a.label)"></i>
              <span>{{ a.label || '地址' }}</span>
              <small>{{ a.suburb || a.postcode || '已保存' }}</small>
              <b v-if="selectedAddrId === a.id" class="chip-check"><i class="fas fa-check"></i></b>
            </button>
          </div>

          <AddressSearch v-if="shouldShowAddressSearch" v-model="addressFields" />

          <div v-if="isLoggedIn && shouldShowAddressSearch" class="save-address-row">
            <label class="check-row">
              <input v-model="saveAddress" type="checkbox" />
              <span>保存为常用地址</span>
            </label>
            <div v-if="saveAddress" class="address-label-picker">
              <button
                v-for="item in addressLabelOptions"
                :key="item.label"
                type="button"
                :class="{ active: addressLabel === item.label }"
                @click="setAddressLabel(item.label)"
              >
                <i :class="item.icon"></i>
                {{ item.label }}
              </button>
              <input
                v-model="addressLabel"
                class="addr-label-input"
                autocomplete="off"
                placeholder="自定义"
              />
            </div>
          </div>
          <span v-if="fieldErrors.address" class="field-error">{{ fieldErrors.address }}</span>
        </div>

        <div class="form-row">
          <label>放置位置 * <span class="hint">必填，如：门口 / 前台 / 信箱旁</span></label>
          <textarea v-model="form.delivery_note" placeholder="例：门口左侧、前台、信箱旁" :class="{ 'input-error': fieldErrors.delivery_note }" @input="delete fieldErrors.delivery_note" />
          <div class="note-preset-chips">
            <button v-for="note in notePresets" :key="note" type="button" @click="applyDeliveryNotePreset(note)">
              {{ note }}
            </button>
          </div>
          <span v-if="fieldErrors.delivery_note" class="field-error">{{ fieldErrors.delivery_note }}</span>
        </div>

        <div class="form-row">
          <label>放置位置照片 <span class="hint">（可选，帮助配送员定位）</span></label>
          <ImageUploader v-model="form.placement_image" />
        </div>

        <div class="step-actions">
          <button class="btn-back" type="button" @click="goBack">上一步</button>
          <button class="btn-next" type="button" @click="goNext">
            下一步 <i class="fas fa-arrow-right"></i>
          </button>
        </div>
      </div>

      <!-- ===== Step 3: 核对·支付 ===== -->
      <div v-else-if="step === 3" class="step-content">
        <h3>核对订单 · 支付</h3>

        <div class="confirm-block">
          <h4>套餐</h4>
          <div class="confirm-row"><span class="label">套餐</span><span class="value">{{ currentPlan?.name }}</span></div>
          <div class="confirm-row">
            <span class="label">起始周</span>
            <span class="value">{{ fmtCycleDate(selectedCycleInfo?.start_date ?? '') }} - {{ fmtCycleDate(selectedCycleInfo?.end_date ?? '') }}</span>
          </div>
          <template v-if="isMonthly && monthlyCycles.length">
            <div class="confirm-row"><span class="label">配送</span><span class="value">20 天 · 共 40 餐</span></div>
          </template>
        </div>

        <div class="confirm-block">
          <h4>客户</h4>
          <div class="confirm-row"><span class="label">姓名</span><span class="value">{{ form.customer_name }}</span></div>
          <div class="confirm-row"><span class="label">手机</span><span class="value">{{ form.phone }}</span></div>
          <div v-if="form.wechat" class="confirm-row"><span class="label">微信</span><span class="value">{{ form.wechat }}</span></div>
        </div>

        <div class="confirm-block">
          <h4>配送</h4>
          <div class="confirm-row"><span class="label">地址</span><span class="value">{{ fullAddressFormatted }}</span></div>
          <div v-if="form.unit_number?.trim()" class="confirm-row"><span class="label">门牌</span><span class="value">{{ form.unit_number }}</span></div>
          <div class="confirm-row"><span class="label">放置位置</span><span class="value">{{ form.delivery_note }}</span></div>
        </div>

        <div class="confirm-total" :class="{ discounted: hasValidRedeem }">
          <div class="total-main">
            <span class="lbl">{{ hasValidRedeem ? '实付金额' : '应付金额' }}</span>
            <div class="total-price-row">
              <span v-if="hasValidRedeem" class="original-price">${{ money(planPrice) }}</span>
              <span class="amt">${{ money(orderAmount) }}</span>
            </div>
          </div>
          <div v-if="hasValidRedeem" class="discount-detail">
            <div><span>订单原价</span><b>${{ money(planPrice) }}</b></div>
            <div><span>{{ redeemDiscountLabel }}</span><b>- ${{ money(redeemDiscountAmount) }}</b></div>
            <div><span>{{ isRedeemZeroOrder ? '本次还需支付' : '抵扣后实付' }}</span><b>${{ money(orderAmount) }}</b></div>
          </div>
        </div>

        <!-- 兑换码 -->
        <div ref="redeemSectionRef" class="form-row">
          <label>兑换码 <span class="hint">（可选，全额或部分抵扣）</span></label>
          <div v-if="availableWalletCoupons.length" class="wallet-coupon-head">
            <div>
              <strong>我的券包</strong>
              <span>{{ availableWalletCoupons.length }} 张可用券</span>
            </div>
            <small v-if="hasValidRedeem">
              已选择 {{ redeemDiscountLabel }} · {{ selectedCouponCode }}
            </small>
            <small v-else>点选后会自动带入本单</small>
          </div>
          <div v-if="availableWalletCoupons.length" class="wallet-coupons">
            <button
              v-for="coupon in availableWalletCoupons"
              :key="coupon.code"
              type="button"
              class="wallet-coupon"
              :class="{
                selected: hasValidRedeem && selectedCouponCode === String(coupon.code || '').toUpperCase(),
                checking: redeemChecking && selectedCouponCode === String(coupon.code || '').toUpperCase(),
              }"
              @click="selectWalletCoupon(coupon)"
            >
              <span class="wallet-coupon-cut left"></span>
              <span class="wallet-coupon-cut right"></span>
              <span class="wallet-coupon-check"><i class="fas fa-check"></i></span>
              <span class="wallet-coupon-kicker">{{ couponValueLabel(coupon) }}</span>
              <strong>{{ coupon.code }}</strong>
              <small>{{ couponSubLabel(coupon) }}</small>
            </button>
          </div>
          <div v-if="hasValidRedeem" class="selected-coupon-card">
            <div class="selected-coupon-icon"><i class="fas fa-ticket"></i></div>
            <div class="selected-coupon-copy">
              <span>已选择优惠券</span>
              <strong>{{ redeemDiscountLabel }} ${{ money(redeemDiscountAmount) }}</strong>
              <small>
                {{ selectedCouponCode }}
                <template v-if="isRedeemZeroOrder"> · 本单无需再支付</template>
                <template v-else> · 抵扣后实付 ${{ money(orderAmount) }}</template>
              </small>
            </div>
            <button type="button" class="selected-coupon-clear" @click.stop="clearRedeem">取消使用</button>
            <div class="selected-coupon-done"><i class="fas fa-check"></i></div>
          </div>
          <div v-else-if="selectedCouponCode && !redeemResult?.error" class="selected-coupon-card pending">
            <div class="selected-coupon-icon"><i class="fas fa-ticket"></i></div>
            <div class="selected-coupon-copy">
              <span>{{ redeemChecking ? '正在验证优惠券' : '优惠券待验证' }}</span>
              <strong>{{ selectedCouponCode }}</strong>
              <small>{{ redeemChecking ? '验证通过后会自动抵扣本单' : '点击“使用”后查看抵扣金额' }}</small>
            </div>
          </div>
          <div class="redeem-row">
            <input ref="redeemInputRef" v-model="redeemCode" placeholder="FSF-XXXX-XXXX-XXXX" @input="onRedeemInput" />
            <button type="button" :disabled="redeemChecking" @click="validateRedeem">
              {{ redeemChecking ? '验证中' : '使用' }}
            </button>
          </div>
          <div v-if="isRedeemZeroOrder" class="redeem-ok">
            <i class="fas fa-check-circle" /> 兑换成功，{{ redeemDiscountLabel }} ${{ money(redeemDiscountAmount) }}，本次无需再支付。
          </div>
          <div v-else-if="redeemResult && !redeemResult.error" class="redeem-ok">
            <i class="fas fa-check-circle" /> 兑换码有效，已抵扣 ${{ money(redeemDiscountAmount) }}，实付 ${{ money(orderAmount) }}。
          </div>
          <div v-if="redeemResult?.error" class="redeem-error">
            <i class="fas fa-times-circle" /> {{ redeemResult.error }}
          </div>
        </div>

        <!-- 支付方式 -->
        <h4 class="pay-title">支付方式</h4>
        <div class="pay-methods">
          <div
            class="pay-method"
            :class="{ selected: payMethod === 'stripe', disabled: !stripeEnabled }"
            :aria-disabled="!stripeEnabled"
            @click="selectStripePayment"
          >
            <div class="pm-icon stripe-icon"><i class="fab fa-cc-stripe"></i></div>
            <div class="pm-info">
              <div class="pm-name">
                在线支付
                <span v-if="!stripeEnabled" class="pm-badge">待配置</span>
              </div>
              <div class="pm-desc">{{ stripeEnabled ? 'Apple Pay · Google Pay · 信用卡' : 'Stripe 接口已保留，配置密钥后自动启用' }}</div>
            </div>
            <i v-if="payMethod === 'stripe'" class="fas fa-check-circle" style="color:var(--brand);"></i>
          </div>
          <div class="pay-method" :class="{ selected: payMethod === 'redeem' }" @click="selectPaymentOption('redeem')">
            <div class="pm-icon cash-icon"><i class="fas fa-money-bill-wave"></i></div>
            <div class="pm-info">
              <div class="pm-name">现金 + 兑换码</div>
              <div class="pm-desc">使用已领取到券包的兑换码</div>
            </div>
            <i v-if="payMethod === 'redeem'" class="fas fa-check-circle" style="color:var(--brand);"></i>
          </div>
        </div>

        <div v-if="paymentError" class="payment-error">
          <i class="fas fa-exclamation-circle" /> {{ paymentError }}
        </div>

        <div class="step-actions">
          <button class="btn-back" type="button" @click="goBack">上一步</button>
          <button class="btn-next" type="button" :disabled="submitting" @click="submit">
            {{ submitting ? '处理中...' : '确认下单' }} <i v-if="!submitting" class="fas fa-lock" style="font-size:12px;"></i>
          </button>
        </div>
      </div>

      <!-- ===== Stripe Payment ===== -->
      <div v-else-if="step === STRIPE_STEP" class="step-content">
        <h3>完成支付</h3>

        <!-- 订单创建中 -->
        <div v-if="stripeStepLoading" class="stripe-creating">
          <div class="creating-spinner"><i class="fas fa-spinner fa-spin" /></div>
          <p>正在创建订单...</p>
          <p class="creating-sub">请稍候，马上就好</p>
        </div>

        <!-- 订单已创建，显示支付表单 -->
        <template v-else>
          <p v-if="orderResult" class="stripe-order-info">
            订单号：<b>{{ orderResult.order_no }}</b> · 金额：<b>${{ orderResult.amount }}</b>
          </p>
          <div class="stripe-element-wrap">
            <div ref="stripeContainerRef" class="stripe-element-container" />
            <div v-if="!stripeReady" class="stripe-skeleton">
              <div class="skel-row skel-title"></div>
              <div class="skel-tabs"><div class="skel-tab active"></div><div class="skel-tab"></div><div class="skel-tab"></div></div>
              <div class="skel-row skel-input"></div>
              <div class="skel-grid"><div class="skel-input"></div><div class="skel-input"></div></div>
              <div class="skel-row skel-input"></div>
              <p class="skel-hint"><i class="fas fa-lock" /> 安全加密连接中...</p>
            </div>
          </div>
        </template>

        <div v-if="stripeError" class="payment-error"><i class="fas fa-exclamation-circle" /> {{ stripeError }}</div>
        <div v-if="paymentError" class="payment-error"><i class="fas fa-exclamation-circle" /> {{ paymentError }}</div>
        <div class="step-actions">
          <button class="btn-back" type="button" @click="goBack">返回修改</button>
          <button class="btn-next" type="button" :disabled="submitting || !stripeReady || stripeStepLoading" @click="confirmStripePayment">
            {{ submitting ? '支付中...' : '确认支付' }}
          </button>
        </div>
        <div v-if="!stripeStepLoading" class="stripe-alt-link">
          <a href="#" @click.prevent="goToCheckout"><i class="fas fa-external-link-alt" /> 使用 Stripe 安全页面支付</a>
        </div>
      </div>

      <!-- ===== Success ===== -->
      <div v-else-if="step === SUCCESS_STEP" class="step-content success">
        <div class="success-icon"><i class="fas fa-check-circle" /></div>
        <h3>下单成功！</h3>
        <p>订单号：<b>{{ orderResult?.order_no }}</b></p>
        <p>金额：<b>${{ orderResult?.amount }}</b></p>
        <p v-if="orderResult?.pay_method === 'redeem'">支付方式：<b>兑换码支付</b></p>
        <p>
          支付状态：
          <span :style="{ color: orderResult?.pay_status === 'paid' ? '#34C759' : '#f59e0b', fontWeight: 600 }">
            {{ orderResult?.pay_status === 'paid' ? '已支付' : '待支付' }}
          </span>
        </p>
        <div class="success-extra">
          <p><b>加热建议：</b>微波炉中火 2-3 分钟或蒸锅加热 5 分钟</p>
        </div>
        <div class="success-actions">
          <button class="btn-next" type="button" @click="closeModal">完成</button>
          <button v-if="isLoggedIn" type="button" class="btn-link" @click="closeAndGoMyOrders">
            <i class="fas fa-list" /> 查看我的订单
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.modal-overlay {
  position: fixed; inset: 0;
  background: rgba(0,0,0,0.45);
  display: flex; align-items: center; justify-content: center;
  z-index: 2000;
  backdrop-filter: blur(6px);
  -webkit-backdrop-filter: blur(6px);
}
.modal-card {
  background: #fff;
  border-radius: var(--r-lg);
  padding: 28px 24px;
  width: 92%; max-width: 540px;
  max-height: 88vh; overflow-y: auto;
  position: relative;
  border: 1px solid var(--line);
  box-shadow: var(--shadow-lg);
  scrollbar-width: none;
  -ms-overflow-style: none;
  transform-origin: center bottom;
  will-change: transform, opacity;
}
.modal-card::-webkit-scrollbar { display: none; }
.close-btn {
  position: absolute; top: 14px; right: 14px;
  width: 32px; height: 32px; border-radius: 50%;
  background: var(--gray-100, #F5F5F7); border: none;
  font-size: 16px; cursor: pointer; color: var(--gray-500);
  display: flex; align-items: center; justify-content: center;
  transition: background var(--motion-fast), transform var(--motion-fast) var(--ease-out);
  z-index: 10;
}
.close-btn:hover { background: var(--gray-200, #E5E5EA); }
.close-btn:active { transform: scale(0.94); }

@media (max-width: 640px) {
  .modal-overlay { align-items: flex-end; }
  .modal-card {
    width: 100%; max-width: 100%;
    border-radius: 24px 24px 0 0;
    max-height: 94vh;
    padding: 24px 20px calc(env(safe-area-inset-bottom, 0px) + 20px);
  }
}

/* Header */
.booking-header { text-align: center; margin-bottom: 20px; }
.booking-header h2 {
  font-size: 26px;
  font-weight: 700; letter-spacing: 0; margin: 0 0 4px;
}
.booking-header p { font-size: 14px; color: var(--text-secondary); margin: 0; }

/* Progress bar */
.booking-progress {
  position: relative;
  display: flex; justify-content: space-between; align-items: center;
  margin: 0 auto 22px; max-width: 320px; padding: 0 10px;
}
.booking-progress::before {
  content: ''; position: absolute; top: 14px;
  left: 28px; right: 28px; height: 2px;
  background: var(--gray-200); z-index: 0;
}
.booking-progress::after {
  content: ''; position: absolute; top: 14px;
  left: 28px; height: 2px;
  width: var(--progress, 0%);
  background: var(--brand); z-index: 1;
  transition: width var(--motion) var(--ease-spring);
}
.progress-step {
  position: relative; z-index: 2;
  display: flex; flex-direction: column; align-items: center; gap: 6px;
  cursor: pointer;
}
.progress-circle {
  width: 28px; height: 28px; border-radius: 50%;
  background: var(--gray-200); color: var(--gray-500);
  display: flex; align-items: center; justify-content: center;
  font-size: 13px; font-weight: 700;
  transition: background var(--motion-fast) var(--ease-out), color var(--motion-fast), box-shadow var(--motion-fast), transform var(--motion-fast) var(--ease-out);
}
.progress-step:active .progress-circle { transform: scale(0.94); }
.progress-step.active .progress-circle {
  background: var(--brand); color: #fff;
  box-shadow: 0 4px 12px rgba(10,132,255,0.18);
}
.progress-step.done .progress-circle { background: var(--brand); color: #fff; }
.progress-label { font-size: 11px; color: var(--text-secondary); font-weight: 500; }
.progress-step.active .progress-label { color: var(--brand); font-weight: 700; }

/* Plan summary bar */
.plan-summary-bar {
  display: flex; align-items: center; gap: 12px;
  padding: 14px 16px;
  background: var(--brand-tint, #eef7ff);
  border-radius: var(--r-md, 14px);
  margin-bottom: 22px;
}
.plan-tag {
  font-size: 11px; font-weight: 700; color: var(--brand-dark, #0066d6);
  background: rgba(255,255,255,0.7);
  padding: 4px 10px; border-radius: var(--r-full, 999px);
}
.plan-summary-info { flex: 1; }
.plan-summary-name { font-weight: 700; font-size: 15px; }
.plan-summary-sub { font-size: 12px; color: var(--text-secondary); }
.plan-summary-right { text-align: right; }
.plan-summary-price { font-weight: 700; font-size: 16px; color: var(--brand-dark, #0066d6); }
.change-plan-link {
  font-size: 12px; color: var(--brand-dark, #0066d6);
  text-decoration: underline; cursor: pointer;
  background: none; border: none;
}

/* Plan picker */
.plan-picker {
  display: flex; gap: 10px; margin-bottom: 20px;
}
.plan-pick-item {
  flex: 1; padding: 14px; text-align: center;
  border: 1px solid var(--gray-200); border-radius: var(--r-md);
  background: #fff; cursor: pointer; transition: background var(--motion-fast), border-color var(--motion-fast), transform var(--motion-fast) var(--ease-out);
}
.plan-pick-item.active { border-color: var(--brand); background: var(--brand-tint, #eef7ff); }
.plan-pick-item:active { transform: scale(0.98); }
.plan-pick-name { display: block; font-weight: 600; font-size: 14px; }
.plan-pick-price { font-size: 13px; color: var(--text-secondary); }

/* Step content */
.step-content { transform: translateZ(0); }
.step-content h3 { font-size: 18px; font-weight: 700; margin: 0 0 8px; letter-spacing: 0; }
.step-desc { font-size: 13.5px; color: var(--text-secondary); margin: 0 0 18px; }
.empty-hint { font-size: 14px; color: var(--text-secondary); margin-bottom: 16px; }

/* Weeks list */
.weeks-list { display: grid; grid-template-columns: 1fr; gap: 10px; margin-bottom: 20px; }
.week-option {
  display: flex; align-items: center; justify-content: space-between;
  padding: 16px 18px; background: #fff;
  border: 1px solid var(--gray-200); border-radius: var(--r-md);
  cursor: pointer; transition: transform var(--motion-fast) var(--ease-out), border-color var(--motion-fast), background var(--motion-fast);
}
.week-option:hover { border-color: var(--brand-light, #58a6ff); transform: translateY(-1px); }
.week-option:active { transform: translateY(0) scale(0.99); }
.week-option.selected {
  border-color: var(--brand); background: var(--brand-tint, #eef7ff);
  box-shadow: 0 4px 14px rgba(10,132,255,0.10);
}
.week-info { display: flex; flex-direction: column; gap: 3px; }
.week-dates { font-weight: 600; font-size: 15px; }
.week-meta { font-size: 12px; color: var(--text-secondary); }
.week-check {
  width: 22px; height: 22px; border-radius: 50%;
  border: 2px solid var(--gray-300);
  display: flex; align-items: center; justify-content: center;
  transition: background var(--motion-fast), border-color var(--motion-fast), color var(--motion-fast); color: transparent;
}
.week-option.selected .week-check {
  background: var(--brand); border-color: var(--brand); color: #fff;
}

/* Form */
.form-grid-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.form-row { margin-bottom: 16px; }
.form-row label { display: block; font-size: 13px; font-weight: 600; margin-bottom: 6px; color: var(--text); }
.hint { font-size: 12px; color: var(--text-secondary); font-weight: 400; margin-left: 4px; }
.form-row input, .form-row select, .form-row textarea, .addr-select {
  width: 100%; padding: 13px 14px;
  border: 1px solid var(--gray-200); border-radius: var(--r-md);
  background: #fff; font-size: 15px; font-family: inherit;
  transition: border-color var(--motion-fast), box-shadow var(--motion-fast);
}
.form-row input:focus, .form-row textarea:focus {
  outline: none; border-color: var(--brand);
  box-shadow: 0 0 0 3px rgba(10,132,255,0.12);
}
.form-row textarea { resize: vertical; min-height: 80px; }
.field-error { font-size: 12px; color: #dc2626; margin-top: 4px; display: block; }
.input-error { border-color: #dc2626 !important; background: rgba(239,68,68,0.03); }
.selected-address-panel {
  display: grid;
  grid-template-columns: 44px minmax(0, 1fr) auto;
  gap: 12px;
  align-items: center;
  padding: 14px;
  border-radius: 18px;
  border: 1px solid rgba(124, 58, 237, 0.16);
  background:
    radial-gradient(circle at 12% 0%, rgba(168, 85, 247, 0.12), transparent 36%),
    linear-gradient(135deg, rgba(255,255,255,0.96), rgba(245,243,255,0.84) 48%, rgba(239,246,255,0.72));
  box-shadow:
    0 14px 32px rgba(88, 28, 135, 0.055),
    inset 0 1px 0 rgba(255,255,255,0.82);
}
.selected-address-icon {
  width: 44px;
  height: 44px;
  border-radius: 15px;
  display: grid;
  place-items: center;
  background: linear-gradient(145deg, #f5f3ff, #eef4ff);
  color: #7c3aed;
  font-size: 17px;
}
.selected-address-copy {
  min-width: 0;
  display: grid;
  gap: 3px;
}
.selected-address-copy strong {
  font-size: 14px;
  font-weight: 680;
  color: var(--text);
}
.selected-address-copy span {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  font-size: 13px;
  font-weight: 600;
  color: var(--text);
}
.selected-address-copy small,
.selected-address-copy em {
  font-size: 12px;
  font-style: normal;
  color: var(--text-secondary);
  font-weight: 650;
}
.selected-address-action {
  min-height: 34px;
  padding: 0 12px;
  border-radius: var(--r-full);
  border: 1px solid rgba(124,58,237,0.18);
  background: #fff;
  color: #6d28d9;
  font-size: 12px;
  font-weight: 660;
  cursor: pointer;
  transition: transform var(--motion-fast) var(--ease-out), border-color var(--motion-fast), background var(--motion-fast);
}
.selected-address-action:hover {
  border-color: rgba(124,58,237,0.32);
  background: rgba(245,243,255,0.72);
}
.selected-address-action:active {
  transform: scale(0.96);
}
.address-inline-note {
  margin: 8px 2px 0;
  color: #b45309;
  font-size: 12px;
  font-weight: 600;
  line-height: 1.45;
}
.saved-address-chips {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
  margin-top: 10px;
}
.saved-address-chips > span {
  color: var(--text-secondary);
  font-size: 12px;
  font-weight: 700;
}
.address-chip {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  border: 1px solid var(--line);
  background: #fff;
  color: var(--text);
  border-radius: var(--r-full);
  padding: 8px 11px;
  font-size: 12px;
  font-weight: 700;
  cursor: pointer;
  transition: background var(--motion-fast), border-color var(--motion-fast), color var(--motion-fast), transform var(--motion-fast) var(--ease-out);
}
.address-chip small {
  color: var(--text-secondary);
  font-weight: 650;
}
.address-chip:hover {
  border-color: rgba(124,58,237,0.28);
  background: rgba(245,243,255,0.78);
}
.address-chip.active {
  border-color: rgba(124,58,237,0.30);
  background:
    linear-gradient(135deg, rgba(255,255,255,0.94), rgba(245,243,255,0.94));
  color: #5b21b6;
  box-shadow: 0 8px 18px rgba(124,58,237,0.08);
}
.chip-check {
  width: 18px;
  height: 18px;
  display: inline-grid;
  place-items: center;
  border-radius: 999px;
  background: linear-gradient(135deg, #8b5cf6, #6d28d9);
  color: #fff;
  font-size: 10px;
}
.address-chip:active { transform: scale(0.98); }
.save-address-row {
  margin-top: 10px;
  display: grid;
  grid-template-columns: minmax(132px, auto) 1fr;
  align-items: center;
  gap: 10px;
}
.check-row {
  display: inline-flex !important;
  align-items: center;
  gap: 8px;
  margin: 0 !important;
  color: var(--text-secondary) !important;
  font-size: 13px !important;
  font-weight: 600 !important;
  white-space: nowrap;
}
.check-row input {
  width: 16px !important;
  height: 16px;
  padding: 0 !important;
  accent-color: var(--brand);
}
.addr-label-input {
  padding: 10px 12px !important;
  font-size: 13px !important;
}

.address-label-picker {
  display: flex;
  flex-wrap: wrap;
  gap: 7px;
  align-items: center;
}

.address-label-picker button,
.note-preset-chips button {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 8px 10px;
  border-radius: var(--r-full);
  background: var(--gray-50);
  border: 1px solid var(--line);
  color: var(--text-secondary);
  font-size: 12px;
  font-weight: 640;
  transition: background var(--motion-fast), border-color var(--motion-fast), color var(--motion-fast), transform var(--motion-fast) var(--ease-out);
}

.address-label-picker button.active {
  background: var(--brand-tint);
  border-color: rgba(0, 113, 227,0.22);
  color: var(--brand);
}

.address-label-picker .addr-label-input {
  flex: 1 1 96px;
  min-width: 90px;
}

.note-preset-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 7px;
  margin-top: 8px;
}

/* Confirm blocks */
.confirm-block {
  padding: 14px 16px; background: var(--gray-50, #FAFAFB);
  border-radius: var(--r-md); margin-bottom: 12px;
  border: 1px solid var(--line);
}
.confirm-block h4 {
  font-size: 12px; font-weight: 700; text-transform: uppercase;
  letter-spacing: 0; color: var(--text-secondary); margin: 0 0 8px;
}
.confirm-row { display: flex; justify-content: space-between; padding: 4px 0; font-size: 14px; }
.confirm-row .label { color: var(--text-secondary); }
.confirm-row .value { font-weight: 600; text-align: right; max-width: 65%; }
.confirm-total {
  display: grid;
  gap: 12px;
  padding: 16px 18px;
  background: #fff;
  color: var(--text);
  border-radius: 20px;
  border: 1px solid rgba(228,231,238,0.92);
  margin: 18px 0;
  box-shadow: 0 12px 28px rgba(15,23,42,0.05);
}
.confirm-total.discounted {
  background:
    linear-gradient(180deg, rgba(255,255,255,0.98), rgba(248,251,255,0.98));
  border-color: rgba(10,132,255,0.14);
  box-shadow: 0 14px 32px rgba(15,23,42,0.06);
}
.total-main {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  gap: 14px;
}
.confirm-total .lbl {
  font-size: 14px;
  color: var(--text-secondary);
  font-weight: 640;
}
.confirm-total .amt {
  font-size: 30px;
  font-weight: 680;
  letter-spacing: 0;
  color: var(--text);
}
.total-price-row {
  display: flex;
  align-items: baseline;
  gap: 10px;
}
.original-price {
  color: var(--text-tertiary);
  font-size: 17px;
  font-weight: 700;
  text-decoration: line-through;
}
.discount-detail {
  display: grid;
  gap: 8px;
  padding-top: 12px;
  border-top: 1px solid rgba(228,231,238,0.92);
}
.discount-detail div {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
  color: var(--text-secondary);
  font-size: 13px;
  font-weight: 700;
}
.discount-detail b {
  color: var(--text);
  font-weight: 660;
}
.discount-detail div:nth-child(2) b {
  color: #16a06b;
}
.discount-detail div:last-child {
  padding-top: 7px;
  border-top: 1px dashed rgba(148,163,184,0.32);
}
.discount-detail div:last-child span,
.discount-detail div:last-child b {
  color: var(--text);
  font-weight: 680;
}

/* Redeem */
.wallet-coupon-head {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 14px;
  margin: 4px 0 10px;
}
.wallet-coupon-head div {
  display: grid;
  gap: 3px;
}
.wallet-coupon-head strong {
  font-size: 15px;
  font-weight: 660;
  letter-spacing: 0;
  color: var(--text);
}
.wallet-coupon-head span,
.wallet-coupon-head small {
  color: var(--text-secondary);
  font-size: 12px;
  font-weight: 700;
}
.wallet-coupon-head small {
  text-align: right;
}
.wallet-coupons {
  display: flex;
  gap: 10px;
  overflow-x: auto;
  padding: 2px 2px 12px;
  margin-bottom: 6px;
  -webkit-overflow-scrolling: touch;
  scrollbar-width: none;
}
.wallet-coupons::-webkit-scrollbar { display: none; }
.wallet-coupon {
  position: relative;
  flex: 0 0 auto;
  min-width: 188px;
  text-align: left;
  border: 1px solid rgba(209, 213, 219, 0.9);
  background:
    linear-gradient(135deg, rgba(255,255,255,0.98), rgba(247,250,255,0.92));
  border-radius: 18px;
  padding: 13px 38px 13px 14px;
  color: var(--text);
  box-shadow: 0 10px 26px rgba(15,23,42,0.045), inset 0 1px 0 rgba(255,255,255,0.78);
  overflow: hidden;
  transition:
    transform 0.28s cubic-bezier(.22,1,.36,1),
    border-color 0.28s cubic-bezier(.22,1,.36,1),
    box-shadow 0.28s cubic-bezier(.22,1,.36,1),
    background 0.28s cubic-bezier(.22,1,.36,1);
}
.wallet-coupon::after {
  content: '';
  position: absolute;
  top: 0;
  bottom: 0;
  right: 34px;
  width: 1px;
  background: repeating-linear-gradient(
    to bottom,
    rgba(148,163,184,0.22) 0 5px,
    transparent 5px 10px
  );
}
.wallet-coupon-cut {
  position: absolute;
  top: 50%;
  width: 20px;
  height: 20px;
  border-radius: 999px;
  background: var(--modal-bg, #fff);
  transform: translateY(-50%);
  z-index: 1;
  box-shadow:
    inset 0 0 0 1px rgba(209, 213, 219, 0.45),
    0 0 0 1px rgba(255,255,255,0.7);
}
.wallet-coupon-cut.left {
  left: -11px;
}
.wallet-coupon-cut.right {
  right: -11px;
}
.wallet-coupon:active { transform: scale(0.985); }
.wallet-coupon.selected {
  border-color: rgba(10,132,255,0.58);
  background:
    linear-gradient(135deg, rgba(255,255,255,0.99), rgba(235,245,255,0.96));
  box-shadow: 0 14px 34px rgba(10,132,255,0.12), inset 0 1px 0 rgba(255,255,255,0.86);
}
.wallet-coupon.checking {
  border-color: rgba(10,132,255,0.42);
  background:
    linear-gradient(135deg, rgba(255,255,255,0.99), rgba(241,248,255,0.95));
}
.wallet-coupon-check {
  position: absolute;
  top: 12px;
  right: 12px;
  width: 22px;
  height: 22px;
  border-radius: 999px;
  display: grid;
  place-items: center;
  color: #fff;
  background: #0a84ff;
  font-size: 10px;
  opacity: 0;
  transform: scale(0.72);
  transition: opacity 0.24s ease, transform 0.24s cubic-bezier(.22,1,.36,1);
}
.wallet-coupon.selected .wallet-coupon-check {
  opacity: 1;
  transform: scale(1);
}
.wallet-coupon.checking .wallet-coupon-check {
  opacity: 0.42;
  transform: scale(0.92);
}
.wallet-coupon-kicker {
  display: block;
  color: var(--brand);
  font-size: 12px;
  font-weight: 660;
  letter-spacing: 0;
}
.wallet-coupon strong {
  display: block;
  margin-top: 5px;
  font-size: 13px;
  font-weight: 660;
  letter-spacing: 0.01em;
}
.wallet-coupon small {
  display: block;
  margin-top: 5px;
  color: var(--text-secondary);
  font-size: 11px;
  font-weight: 700;
}
.selected-coupon-card {
  position: relative;
  display: flex;
  align-items: center;
  gap: 12px;
  border: 1px solid rgba(10,132,255,0.18);
  border-radius: 18px;
  padding: 12px 14px;
  margin: 0 0 10px;
  background:
    linear-gradient(135deg, rgba(255,255,255,0.98), rgba(239,247,255,0.94));
  box-shadow: 0 12px 28px rgba(10,132,255,0.07), inset 0 1px 0 rgba(255,255,255,0.78);
  overflow: hidden;
}
.selected-coupon-card::before,
.selected-coupon-card::after {
  content: '';
  position: absolute;
  top: 50%;
  width: 20px;
  height: 20px;
  border-radius: 999px;
  background: var(--modal-bg, #fff);
  box-shadow:
    inset 0 0 0 1px rgba(10,132,255,0.08),
    0 0 0 1px rgba(255,255,255,0.7);
  transform: translateY(-50%);
}
.selected-coupon-card::before { left: -11px; }
.selected-coupon-card::after { right: -11px; }
.selected-coupon-card.pending {
  border-color: rgba(148,163,184,0.28);
  background:
    linear-gradient(135deg, rgba(255,255,255,0.98), rgba(248,250,252,0.96));
  box-shadow: 0 10px 24px rgba(15,23,42,0.045), inset 0 1px 0 rgba(255,255,255,0.78);
}
.selected-coupon-icon,
.selected-coupon-done {
  width: 34px;
  height: 34px;
  border-radius: 999px;
  display: grid;
  place-items: center;
  flex: 0 0 auto;
}
.selected-coupon-icon {
  color: #0a84ff;
  background: rgba(10,132,255,0.11);
}
.selected-coupon-done {
  width: 26px;
  height: 26px;
  margin-left: auto;
  background: #34c759;
  color: #fff;
  font-size: 11px;
}
.selected-coupon-copy {
  min-width: 0;
  display: grid;
  gap: 3px;
}
.selected-coupon-copy span {
  color: var(--text-secondary);
  font-size: 12px;
  font-weight: 600;
}
.selected-coupon-copy strong {
  color: var(--text);
  font-size: 15px;
  font-weight: 680;
}
.selected-coupon-copy small {
  color: var(--text-secondary);
  font-size: 12px;
  font-weight: 700;
}
.selected-coupon-clear {
  position: relative;
  z-index: 1;
  flex: 0 0 auto;
  border: 1px solid rgba(148,163,184,0.28);
  background: rgba(255,255,255,0.72);
  color: var(--text-secondary);
  border-radius: 999px;
  padding: 7px 10px;
  font-size: 12px;
  font-weight: 640;
  cursor: pointer;
  transition: color 0.22s ease, border-color 0.22s ease, background 0.22s ease;
}
.selected-coupon-clear:hover {
  color: var(--text);
  border-color: rgba(148,163,184,0.48);
  background: #fff;
}
.redeem-row { display: flex; gap: 8px; }
.redeem-row input {
  flex: 1; padding: 12px 14px;
	  border: 1px solid var(--gray-200); border-radius: var(--r-md);
  font-size: 15px;
}
.redeem-row button {
  padding: 12px 18px; background: var(--text, #1D1D1F);
	  color: #fff; border-radius: var(--r-md);
  font-weight: 600; font-size: 14px;
  border: none; cursor: pointer;
}
.redeem-row button:disabled {
  opacity: 0.58;
  cursor: wait;
}
.redeem-ok {
  padding: 10px 14px; background: rgba(52,199,89,0.1);
	  color: #1E7A35; border-radius: var(--r-md);
  margin-top: 8px; font-size: 13px;
}
.redeem-error {
  padding: 10px 14px; background: rgba(255,59,48,0.1);
	  color: #dc2626; border-radius: var(--r-md);
  margin-top: 8px; font-size: 13px;
}

/* Pay methods */
.pay-title {
  font-size: 13px; font-weight: 700; text-transform: uppercase;
	  letter-spacing: 0; color: var(--text-secondary);
  margin: 18px 0 10px;
}
.pay-methods { display: grid; grid-template-columns: 1fr; gap: 10px; margin-bottom: 18px; }
.pay-method {
  display: flex; align-items: center; gap: 12px;
	  padding: 16px 18px; border: 1px solid var(--gray-200);
	  border-radius: var(--r-md); cursor: pointer;
	  transition: background var(--motion-fast), border-color var(--motion-fast), transform var(--motion-fast); background: #fff;
}
.pay-method:hover { border-color: var(--brand-light, #58a6ff); }
.pay-method.selected { border-color: var(--brand); background: var(--brand-tint, #eef7ff); }
.pay-method:active { transform: scale(0.99); }
.pay-method.disabled {
  cursor: default;
  background: rgba(245, 247, 250, 0.72);
  color: var(--text-secondary);
}
.pay-method.disabled:hover { border-color: var(--gray-200); }
.pay-method.disabled:active { transform: none; }
.pm-icon {
  width: 38px; height: 38px; border-radius: 10px;
  display: flex; align-items: center; justify-content: center;
  font-size: 18px; color: #fff;
}
.stripe-icon { background: #eef2ff; color: #4f46e5; }
.cash-icon { background: var(--c-kitchen-bg); color: var(--c-kitchen); }
.pm-info { flex: 1; }
.pm-name { font-weight: 600; font-size: 15px; }
.pm-desc { font-size: 12px; color: var(--text-secondary); }
.pm-badge {
  display: inline-flex;
  align-items: center;
  margin-left: 7px;
  padding: 2px 7px;
  border-radius: var(--r-full);
  background: rgba(142, 142, 147, 0.12);
  color: var(--text-secondary);
  font-size: 11px;
  font-weight: 700;
}

/* Errors */
.payment-error {
  padding: 10px 14px; background: rgba(255,59,48,0.1);
  color: #dc2626; border-radius: var(--r-md, 14px);
  margin-bottom: 16px; font-size: 13px;
}

/* Step actions */
.step-actions { display: flex; gap: 10px; margin-top: 22px; }
.btn-back {
  padding: 14px 22px; background: var(--gray-100, #F5F5F7);
  color: var(--text); border-radius: var(--r-full, 999px);
  font-weight: 600; font-size: 15px; border: none; cursor: pointer;
  transition: background var(--motion-fast), transform var(--motion-fast) var(--ease-out);
}
.btn-back:active { transform: scale(0.98); }
.btn-next {
  flex: 1; padding: 14px;
  background: var(--brand, #0a84ff); color: #fff;
  border-radius: var(--r-full, 999px); font-size: 15px;
  font-weight: 600; border: none; cursor: pointer;
  display: flex; align-items: center; justify-content: center; gap: 8px;
  transition: background var(--motion-fast), transform var(--motion-fast), box-shadow var(--motion-fast);
}
.btn-next:hover { background: var(--brand-dark, #0066d6); transform: translateY(-1px); box-shadow: var(--shadow-sm); }
.btn-next:active { transform: translateY(0) scale(0.985); }
.btn-next:disabled { opacity: 0.5; cursor: not-allowed; transform: none; }

/* Stripe */
.stripe-creating {
  text-align: center; padding: 40px 20px;
}
.creating-spinner {
  font-size: 28px; color: var(--brand);
  margin-bottom: 16px;
}
.stripe-creating p {
  font-size: 16px; font-weight: 600; margin: 0 0 4px;
}
.creating-sub {
  font-size: 13px !important; font-weight: 400 !important;
  color: var(--text-secondary);
}
.stripe-element-wrap { position: relative; margin-bottom: 16px; overflow: hidden; }
.stripe-element-container {
  min-height: 260px; padding: 16px;
	  border: 1px solid var(--gray-200); border-radius: var(--r-md);
  background: #fff;
}
.stripe-skeleton {
  position: absolute; inset: 0; z-index: 2;
  padding: 20px; background: #fff;
  border-radius: var(--r-md, 14px);
  animation: skeletonPulse 1.5s ease-in-out infinite;
}
@keyframes skeletonPulse { 0%, 100% { opacity: 1; } 50% { opacity: 0.6; } }
.skel-row { border-radius: 6px; background: var(--gray-100, #F5F5F7); }
.skel-title { height: 14px; width: 40%; margin-bottom: 14px; }
.skel-tabs { display: flex; gap: 8px; margin-bottom: 16px; }
.skel-tab { flex: 1; height: 40px; border-radius: 8px; background: var(--gray-100, #F5F5F7); }
.skel-tab.active { background: var(--gray-200, #E5E5EA); }
.skel-input { height: 44px; border-radius: 8px; background: var(--gray-100, #F5F5F7); margin-bottom: 10px; }
.skel-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
.skel-hint {
  text-align: center; font-size: 13px; color: var(--gray-400);
  margin: 12px 0 0; display: flex; align-items: center; justify-content: center; gap: 6px;
}
.stripe-order-info {
  font-size: 14px; color: var(--text-secondary); margin-bottom: 16px;
  padding: 12px; background: var(--gray-50, #FAFAFB); border-radius: var(--r-md, 14px);
}
.stripe-alt-link { text-align: center; margin-top: 16px; font-size: 13px; }
.stripe-alt-link a { color: var(--gray-400); text-decoration: none; }
.stripe-alt-link a:hover { color: var(--brand); }

/* Success */
.success { text-align: center; }
.success-icon { font-size: 48px; color: #34C759; margin-bottom: 16px; }
.success p { font-size: 15px; margin: 8px 0; }
.success-extra {
  text-align: left; background: var(--gray-50, #FAFAFB);
  border-radius: var(--r-md, 14px); padding: 14px 16px;
  margin: 16px 0; font-size: 13px; color: var(--text-secondary); line-height: 1.6;
}
.success-extra p { margin: 6px 0; font-size: 13px; }
.success-actions { display: flex; flex-direction: column; gap: 10px; margin-top: 20px; }
.btn-link {
  background: none; border: none; color: var(--brand);
  font-size: 14px; cursor: pointer; padding: 8px;
  display: flex; align-items: center; justify-content: center; gap: 6px;
}
.btn-link:hover { text-decoration: underline; }

/* ===== Mobile ===== */
@media (max-width: 640px) {
  .booking-header h2 { font-size: 22px; }
  .booking-progress { max-width: 280px; }
  .progress-circle { width: 26px; height: 26px; font-size: 12px; }
  .plan-summary-bar { flex-wrap: wrap; gap: 8px; padding: 12px 14px; }
  .plan-summary-right { display: flex; align-items: center; gap: 10px; }
  .form-grid-2 { grid-template-columns: 1fr; }
  .step-content h3 { font-size: 17px; }
  .form-row input, .form-row textarea, .form-row select { font-size: 16px; padding: 14px; }
  .save-address-row {
    grid-template-columns: 1fr;
    align-items: start;
  }
  .week-option { padding: 14px; }
  .week-dates { font-size: 14px; }
  .confirm-total {
    align-items: stretch;
    flex-direction: column;
  }
  .confirm-total .amt { font-size: 24px; }
  .discount-detail {
    min-width: 0;
  }
  .wallet-coupon-head {
    align-items: flex-start;
    flex-direction: column;
    gap: 6px;
  }
  .wallet-coupon-head small {
    text-align: left;
  }
  .wallet-coupon {
    min-width: min(220px, 76vw);
  }
  .selected-coupon-card {
    align-items: flex-start;
    flex-wrap: wrap;
  }
  .selected-coupon-copy {
    flex: 1 1 180px;
  }
  .selected-coupon-clear {
    margin-left: 46px;
  }
  .selected-coupon-done {
    margin-top: 2px;
  }
  .redeem-row {
    align-items: stretch;
  }
  .redeem-row button {
    flex: 0 0 76px;
  }
  .pay-method { padding: 14px; }
  .pm-icon { width: 34px; height: 34px; font-size: 16px; }
  .step-actions { position: sticky; bottom: 0; padding: 14px 0 2px; background: #fff; z-index: 5; }
  .btn-next { padding: 16px; font-size: 16px; }
  .btn-back { padding: 16px 18px; font-size: 14px; }
}

</style>

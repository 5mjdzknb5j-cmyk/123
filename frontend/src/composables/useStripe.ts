import { ref, shallowRef } from 'vue'
import { loadStripe, type Stripe, type StripeElements } from '@stripe/stripe-js'

const stripeInstance = shallowRef<Stripe | null>(null)
const stripeLoading = ref(false)
const stripeError = ref('')

export function useStripe() {
  const elements = shallowRef<StripeElements | null>(null)

  async function initStripe(publishableKey: string) {
    if (stripeInstance.value) return stripeInstance.value
    stripeLoading.value = true
    stripeError.value = ''
    try {
      const stripe = await loadStripe(publishableKey)
      if (!stripe) throw new Error('Stripe 加载失败')
      stripeInstance.value = stripe
      return stripe
    } catch (e: any) {
      stripeError.value = e.message || 'Stripe 初始化失败'
      return null
    } finally {
      stripeLoading.value = false
    }
  }

  function createElements(clientSecret: string) {
    if (!stripeInstance.value) return null
    const els = stripeInstance.value.elements({
      clientSecret,
      appearance: {
        theme: 'stripe',
        variables: {
          colorPrimary: '#1a1a1a',
          borderRadius: '8px',
          fontFamily: '"Inter", "Noto Sans SC", system-ui, sans-serif',
        },
      },
    })
    elements.value = els
    return els
  }

  function mountPaymentElement(container: string | HTMLElement) {
    if (!elements.value) return null
    const paymentElement = elements.value.create('payment', {
      layout: 'tabs',
    })
    paymentElement.mount(container)
    return paymentElement
  }

  async function confirmPayment(returnUrl?: string) {
    if (!stripeInstance.value || !elements.value) {
      return { error: { message: 'Stripe 未初始化' } }
    }
    const result = await stripeInstance.value.confirmPayment({
      elements: elements.value,
      confirmParams: {
        return_url: returnUrl || window.location.href,
      },
      redirect: 'if_required',
    })
    return result
  }

  return {
    stripeInstance,
    stripeLoading,
    stripeError,
    elements,
    initStripe,
    createElements,
    mountPaymentElement,
    confirmPayment,
  }
}

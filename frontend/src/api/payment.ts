import client from './client'

export const paymentApi = {
  async getConfig() {
    const { data } = await client.get('/api/payment/config')
    return data
  },

  async createCheckoutSession(orderNo: string) {
    const baseUrl = window.location.origin
    const { data } = await client.post('/api/payment/create-session', {
      order_no: orderNo,
      base_url: baseUrl,
    })
    return data
  },

  async createPaymentIntent(orderNo: string) {
    const { data } = await client.post('/api/payment/create-intent', {
      order_no: orderNo,
    })
    return data
  },

  async verifyPayment(orderNo: string, paymentIntentId?: string) {
    const { data } = await client.post('/api/payment/verify', {
      order_no: orderNo,
      payment_intent_id: paymentIntentId || '',
    })
    return data
  },
}

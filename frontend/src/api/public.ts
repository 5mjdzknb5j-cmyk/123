import client from './client'

export const publicApi = {
  async getConfig() {
    try {
      const { data } = await client.get('/api/config')
      return data
    } catch { return { ok: false, data: { google_places_api_key: '' } } }
  },
  async getAuthConfig() {
    try {
      const { data } = await client.get('/api/auth/config')
      return data
    } catch { return { ok: false, data: { methods: ['email'], require_login_to_order: true, allow_dev_login: false } } }
  },
  async getPlans() {
    const { data } = await client.get('/api/plans')
    return data
  },
  async getCycles(planCode?: string) {
    const { data } = await client.get('/api/cycles', { params: { plan: planCode } })
    return data
  },
  async getCurrentMenu() {
    const { data } = await client.get('/api/menus/current')
    return data
  },
  async getMenus(week?: string) {
    const { data } = await client.get('/api/menus', { params: { week } })
    return data
  },
  async getDeliveryAreas() {
    const { data } = await client.get('/api/delivery-areas')
    return data
  },
  async getContent(group?: string) {
    const { data } = await client.get('/api/content', { params: group ? { group } : {} })
    return data
  },
  async validateRedeem(code: string, planCode?: string, amount?: number, customer?: { phone?: string; email?: string; customer_name?: string }) {
    const { data } = await client.post('/api/redeem/validate', {
      code,
      plan_code: planCode,
      amount,
      phone: customer?.phone,
      email: customer?.email,
      customer_name: customer?.customer_name,
    })
    return data
  },
  async createOrder(body: any) {
    const { data } = await client.post('/api/orders', body)
    return data
  },
  async getPaymentStatus(orderNo: string) {
    const { data } = await client.get('/api/payment/status', { params: { order_no: orderNo } })
    return data
  },
  async lookupOrder(orderNo: string, phone: string) {
    const { data } = await client.get('/api/orders/lookup', { params: { order_no: orderNo, phone } })
    return data
  },
  async myOrders(phone: string) {
    const { data } = await client.get('/api/orders/mine', { params: { phone } })
    return data
  },
}

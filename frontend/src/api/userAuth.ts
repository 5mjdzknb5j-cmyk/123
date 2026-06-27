import client from './client'

export const userAuthApi = {
  async request(method: string, url: string, data?: any) {
    try {
      const res = await client.request({ method, url, data })
      return res.data
    } catch (e: any) {
      return e.response?.data || { ok: false, msg: '请求失败' }
    }
  },
  async sendSms(phone: string) {
    const { data } = await client.post('/api/auth/sms/send', { phone })
    return data
  },
  async verifySms(phone: string, code: string) {
    const { data } = await client.post('/api/auth/sms/verify', { phone, code })
    return data
  },
  async sendEmailCode(email: string) {
    const { data } = await client.post('/api/auth/email/send', { email })
    return data
  },
  async verifyEmailCode(email: string, code: string) {
    const { data } = await client.post('/api/auth/email/verify', { email, code })
    return data
  },
  async googleLogin(id_token: string) {
    const { data } = await client.post('/api/auth/google', { id_token })
    return data
  },
  async appleLogin(id_token: string, authorization_code?: string) {
    const { data } = await client.post('/api/auth/apple', { id_token, authorization_code })
    return data
  },
  async getProfile() {
    const { data } = await client.get('/api/auth/me')
    return data
  },
  async updateProfile(body: any) {
    const { data } = await client.put('/api/auth/me', body)
    return data
  },
  async getMyOrders() {
    const { data } = await client.get('/api/auth/orders')
    return data
  },
  async claimCoupon(code: string) {
    const { data } = await client.post('/api/auth/coupons/claim', { code })
    return data
  },

  async getAddresses() {
    const { data } = await client.get('/api/auth/addresses')
    return data
  },
  async createAddress(body: {
    label?: string
    contact_name?: string
    contact_phone?: string
    contact_wechat?: string
    suburb: string
    address: string
    unit_number?: string
    street_address?: string
    postcode?: string
    state?: string
    country?: string
    delivery_note?: string
    placement_image?: string
    is_default?: boolean
  }) {
    const { data } = await client.post('/api/auth/addresses', body)
    return data
  },
  async updateAddress(id: number, body: {
    label?: string
    contact_name?: string
    contact_phone?: string
    contact_wechat?: string
    suburb?: string
    address?: string
    unit_number?: string
    street_address?: string
    postcode?: string
    state?: string
    country?: string
    delivery_note?: string
    placement_image?: string
    is_default?: boolean
  }) {
    const { data } = await client.put(`/api/auth/addresses/${id}`, body)
    return data
  },
  async deleteAddress(id: number) {
    const { data } = await client.delete(`/api/auth/addresses/${id}`)
    return data
  },
  async setDefaultAddress(id: number) {
    const { data } = await client.patch(`/api/auth/addresses/${id}/default`)
    return data
  },

  async pauseOrder(orderNo: string, pauseFrom: string, pauseTo: string) {
    const { data } = await client.post(`/api/auth/orders/${orderNo}/pause`, { pause_from: pauseFrom, pause_to: pauseTo })
    return data
  },
  async cancelPause(orderNo: string) {
    const { data } = await client.delete(`/api/auth/orders/${orderNo}/pause`)
    return data
  },
  async changeOrderAddress(orderNo: string, body: any) {
    const { data } = await client.patch(`/api/auth/orders/${orderNo}/address`, body)
    return data
  },
}

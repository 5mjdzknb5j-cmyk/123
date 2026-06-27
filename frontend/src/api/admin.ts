import client from './client'

export const adminApi = {
  async request(method: string, url: string, data?: any) {
    try {
      const res = await client.request({ method, url, data })
      return res.data
    } catch (e: any) {
      return e.response?.data || { ok: false, msg: '请求失败' }
    }
  },
  async login(username: string, password: string) {
    const { data } = await client.post('/api/admin/login', { username, password })
    return data
  },
  async getDashboard() {
    const { data } = await client.get('/api/admin/dashboard')
    return data
  },
  async getOrders(params?: any) {
    const { data } = await client.get('/api/admin/orders', { params })
    return data
  },
  async createManualOrder(body: any) {
    const { data } = await client.post('/api/admin/orders/manual', body)
    return data
  },
  async getWeekBoard(week_start?: string) {
    const { data } = await client.get('/api/admin/week-board', {
      params: week_start ? { week_start } : {},
    })
    return data
  },
  async updateOrder(id: number, body: any) {
    const { data } = await client.patch(`/api/admin/orders/${id}`, body)
    return data
  },
  async completeNextDeliveryDay(id: number) {
    const { data } = await client.post(`/api/admin/orders/${id}/complete-next-day`)
    return data
  },
  async undoLastDeliveryDay(id: number) {
    const { data } = await client.post(`/api/admin/orders/${id}/undo-last-delivery-day`)
    return data
  },
  async updateDeliveryDay(id: number, body: any) {
    const { data } = await client.patch(`/api/admin/delivery-days/${id}`, body)
    return data
  },
  async previewBatch(body: any) {
    const { data } = await client.post('/api/admin/batch/preview', body)
    return data
  },
  async executeBatch(body: any) {
    const { data } = await client.post('/api/admin/batch/execute', body)
    return data
  },
  async undoBatch(batchId: string) {
    const { data } = await client.post(`/api/admin/batch/${batchId}/undo`)
    return data
  },
  async cancelOrder(id: number) {
    const { data } = await client.delete(`/api/admin/orders/${id}`)
    return data
  },
  async refundOrder(id: number, body?: any) {
    const { data } = await client.post(`/api/admin/orders/${id}/refund`, body || {})
    return data
  },
  async getPlans() {
    const { data } = await client.get('/api/admin/plans')
    return data
  },
  async updatePlan(id: number, body: any) {
    const { data } = await client.patch(`/api/admin/plans/${id}`, body)
    return data
  },
  async addPlanFeature(body: any) {
    const { data } = await client.post('/api/admin/plan-features', body)
    return data
  },
  async updatePlanFeature(id: number, body: any) {
    const { data } = await client.patch(`/api/admin/plan-features/${id}`, body)
    return data
  },
  async deletePlanFeature(id: number) {
    const { data } = await client.delete(`/api/admin/plan-features/${id}`)
    return data
  },
  async getCycles() {
    const { data } = await client.get('/api/admin/cycles')
    return data
  },
  async createCycle(body: any) {
    const { data } = await client.post('/api/admin/cycles', body)
    return data
  },
  async updateCycle(id: number, body: any) {
    const { data } = await client.patch(`/api/admin/cycles/${id}`, body)
    return data
  },
  async deleteCycle(id: number) {
    const { data } = await client.delete(`/api/admin/cycles/${id}`)
    return data
  },
  async getMenus() {
    const { data } = await client.get('/api/admin/menus')
    return data
  },
  async upsertMenu(body: any) {
    const { data } = await client.post('/api/admin/menus', body)
    return data
  },
  async deleteMenu(id: number) {
    const { data } = await client.delete(`/api/admin/menus/${id}`)
    return data
  },
  async getRedeemCodes() {
    const { data } = await client.get('/api/admin/redeem-codes')
    return data
  },
  async createRedeemCode(body: any) {
    const { data } = await client.post('/api/admin/redeem-codes', body)
    return data
  },
  async batchCreateRedeem(body: any) {
    const { data } = await client.post('/api/admin/redeem-codes/batch', body)
    return data
  },
  async updateRedeemCode(id: number, body: any) {
    const { data } = await client.patch(`/api/admin/redeem-codes/${id}`, body)
    return data
  },
  async revokeRedeemCode(id: number) {
    const { data } = await client.patch(`/api/admin/redeem-codes/${id}/revoke`)
    return data
  },
  async fetchRedeemCodesExportBlob() {
    const { data } = await client.get('/api/admin/redeem-codes/export', { responseType: 'blob' })
    return data as Blob
  },
  async getPrepSummary(date: string) {
    const { data } = await client.get('/api/admin/prep-summary', { params: { date } })
    return data
  },
  async getDelivery(date?: string) {
    const { data } = await client.get('/api/admin/delivery', { params: { date } })
    return data
  },
  async patchOrderRouteAssign(body: {
    order_ids?: number[]
    delivery_day_ids?: number[]
    route_group?: string | null
    stop_orders?: Record<string, number>
    driver_id?: number | null
  }) {
    const { data } = await client.patch('/api/admin/delivery-days/route-assign', body)
    return data
  },
  async postDeliveryAssignDriver(body: { route_group: string; driver_id: number; date?: string }) {
    const { data } = await client.post('/api/admin/delivery/assign-driver', body)
    return data
  },
  async fetchDeliveryExportBlob(date?: string) {
    const { data } = await client.get('/api/admin/delivery/export', {
      params: date ? { date } : {},
      responseType: 'blob',
    })
    return data as Blob
  },
  async getUsers() {
    const { data } = await client.get('/api/admin/users')
    return data
  },
  async updateUser(id: number, body: any) {
    const { data } = await client.patch(`/api/admin/users/${id}`, body)
    return data
  },
  async getUserAddresses(id: number) {
    const { data } = await client.get(`/api/admin/users/${id}/addresses`)
    return data
  },
  async createUserAddress(id: number, body: any) {
    const { data } = await client.post(`/api/admin/users/${id}/addresses`, body)
    return data
  },
  async updateUserAddress(userId: number, addressId: number, body: any) {
    const { data } = await client.patch(`/api/admin/users/${userId}/addresses/${addressId}`, body)
    return data
  },
  async deleteUserAddress(userId: number, addressId: number) {
    const { data } = await client.delete(`/api/admin/users/${userId}/addresses/${addressId}`)
    return data
  },
  async getFinance() {
    const { data } = await client.get('/api/admin/finance')
    return data
  },
  async getContent(group?: string) {
    const { data } = await client.get('/api/admin/content', { params: group ? { group } : {} })
    return data
  },
  async upsertContent(
    key: string,
    value: string,
    meta?: { group?: string; sort_order?: number; category?: string },
  ) {
    const { data } = await client.put(`/api/admin/content/${key}`, { value, ...meta })
    return data
  },
  async getAreas() {
    const { data } = await client.get('/api/admin/areas')
    return data
  },
  async createArea(body: any) {
    const { data } = await client.post('/api/admin/areas', body)
    return data
  },
  async updateArea(id: number, body: any) {
    const { data } = await client.patch(`/api/admin/areas/${id}`, body)
    return data
  },
  async reorderAreas(items: Array<{ id: number; sort_order: number }>) {
    const { data } = await client.patch('/api/admin/areas/reorder', { items })
    return data
  },
  async deleteArea(id: number) {
    const { data } = await client.delete(`/api/admin/areas/${id}`)
    return data
  },

  async listSmsConfig() {
    const { data } = await client.get('/api/admin/sms-config')
    return data
  },
  async upsertSmsConfig(body: any) {
    const { data } = await client.post('/api/admin/sms-config', body)
    return data
  },
  async activateSmsConfig(id: number) {
    const { data } = await client.patch(`/api/admin/sms-config/${id}/activate`)
    return data
  },
  async testSmsSend(phone: string) {
    const { data } = await client.post('/api/admin/sms-config/test', { phone })
    return data
  },
}

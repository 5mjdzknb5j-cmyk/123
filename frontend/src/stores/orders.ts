import { defineStore } from 'pinia'
import { ref } from 'vue'
import { publicApi } from '@/api/public'

export const useOrdersStore = defineStore('orders', () => {
  const lastOrder = ref<any>(null)

  async function createOrder(data: any) {
    const res = await publicApi.createOrder(data)
    if (res.ok) lastOrder.value = res.data
    return res
  }

  async function lookupOrder(orderNo: string, phone: string) {
    return publicApi.lookupOrder(orderNo, phone)
  }

  return { lastOrder, createOrder, lookupOrder }
})

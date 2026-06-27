import { defineStore } from 'pinia'
import { ref } from 'vue'
import { publicApi } from '@/api/public'

export const useContentStore = defineStore('content', () => {
  const content = ref<Record<string, string>>({})
  const areas = ref<any[]>([])
  const menus = ref<any[]>([])

  async function fetchContent(group?: string) {
    const res = await publicApi.getContent(group)
    if (res.ok) {
      if (group) {
        content.value = { ...content.value, ...res.data }
      } else {
        content.value = res.data
      }
    }
  }

  async function fetchAreas() {
    const res = await publicApi.getDeliveryAreas()
    if (res.ok) areas.value = res.data
  }

  async function fetchMenus(week?: string) {
    const res = week ? await publicApi.getMenus(week) : await publicApi.getCurrentMenu()
    if (res.ok) menus.value = res.data
  }

  return { content, areas, menus, fetchContent, fetchAreas, fetchMenus }
})

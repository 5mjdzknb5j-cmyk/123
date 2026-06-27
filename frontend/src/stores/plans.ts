import { defineStore } from 'pinia'
import { ref } from 'vue'
import { publicApi } from '@/api/public'

const fallbackPlans = [
  {
    id: 1,
    code: 'weekly',
    name: '基础周计划',
    subtitle: 'Basic',
    price: 140,
    original_price: 140,
    per_meal_price: 14,
    weeks: 1,
    days_per_week: 5,
    rice_per_day: 2,
    description: '先试一周，适合第一次下单。',
    features: [
      { icon: 'far fa-clock', content: '周一到周五每日配送｜固定工作日安排，不用每天重复点餐' },
      { icon: 'fas fa-utensils', content: '每天 2 道菜 + 2 盒米饭｜覆盖当日晚餐和次日午餐' },
      { icon: 'fas fa-mug-hot', content: '含 1 份汤 / 饮品｜每日随餐搭配，更完整' },
      { icon: 'fas fa-truck-fast', content: '免费配送上门｜适合先体验一周' },
    ],
  },
  {
    id: 2,
    code: 'monthly',
    name: '四周月计划',
    subtitle: 'Premium',
    price: 530,
    original_price: 560,
    per_meal_price: 13.25,
    weeks: 4,
    days_per_week: 5,
    rice_per_day: 2,
    description: '连续四周，更省心，也更划算。',
    features: [
      { icon: 'far fa-clock', content: '周一到周五每日配送｜四周连续安排，省去反复下单' },
      { icon: 'fas fa-utensils', content: '每天 2 道菜 + 2 盒米饭｜每日两餐安排，工作日更省心' },
      { icon: 'fas fa-mug-hot', content: '含 1 份汤 / 饮品｜每天随餐搭配' },
      { icon: 'fas fa-calendar-check', content: '固定周期安排｜按工作日稳定配送，适合长期吃饭' },
      { icon: 'fas fa-dollar-sign', content: '比周付共省 $30｜长期吃饭更划算' },
    ],
  },
]

export const usePlansStore = defineStore('plans', () => {
  const plans = ref<any[]>(fallbackPlans)
  const cycles = ref<any[]>([])
  const loading = ref(false)

  async function fetchPlans() {
    loading.value = true
    try {
      const res = await publicApi.getPlans()
      if (res.ok && Array.isArray(res.data) && res.data.length) plans.value = res.data
    } catch {
      if (!plans.value.length) plans.value = fallbackPlans
    } finally {
      loading.value = false
    }
  }

  async function fetchCycles(planCode?: string) {
    try {
      const res = await publicApi.getCycles(planCode)
      if (res.ok) cycles.value = res.data
    } catch {
      cycles.value = []
    }
  }

  return { plans, cycles, loading, fetchPlans, fetchCycles }
})

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { userAuthApi } from '@/api/userAuth'

const card = ref<any>(null)
const loading = ref(true)

onMounted(async () => {
  try {
    const res = await userAuthApi.request('GET', '/api/auth/monthly-card')
    if (res.ok) card.value = res.data
  } catch {
    /* ignore */
  }
  loading.value = false
})
</script>

<template>
  <div class="page">
    <div class="container">
      <h2>我的月卡</h2>
      <div v-if="loading" class="loading">加载中...</div>
      <div v-else-if="!card" class="empty">
        <i class="fas fa-credit-card"></i>
        <p>暂无活跃月卡</p>
        <router-link to="/" class="btn-primary-sm">去订阅</router-link>
      </div>
      <div v-else class="card-info">
        <div class="card-header">
          <h3>{{ card.plan_name }}</h3>
          <span class="status-tag">{{ card.status }}</span>
        </div>
        <div class="card-detail">
          <div><span>周期</span><b>{{ card.cycle_start }} ~ {{ card.cycle_end }}</b></div>
          <div v-if="card.progress"><span>进度</span><b>{{ card.progress.label }}，剩余 {{ card.progress.remaining }} 天</b></div>
          <div v-if="card.pause_from"><span>暂停</span><b>{{ card.pause_from }} ~ {{ card.pause_to }}</b></div>
        </div>
        <div v-if="card.delivery_days?.length" class="day-grid">
          <span v-for="d in card.delivery_days" :key="d.delivery_date" :class="['day-item', d.status]">
            {{ d.delivery_date.slice(5) }}
          </span>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.page {
  padding: 80px 0 40px;
  min-height: 100vh;
  background: var(--gray-50);
}
.container {
  max-width: 600px;
  margin: 0 auto;
  padding: 0 1.5rem;
}
h2 {
  font-size: 24px;
  margin-bottom: 24px;
}
.loading,
.empty {
  text-align: center;
  padding: 60px 0;
  color: var(--gray-400);
}
.empty i {
  font-size: 48px;
  margin-bottom: 16px;
  display: block;
}
.empty p {
  margin-bottom: 16px;
}
.btn-primary-sm {
  display: inline-block;
  padding: 10px 24px;
  background: var(--primary);
  color: #fff;
  border-radius: var(--radius-pill);
  font-size: 14px;
  font-weight: 600;
  text-decoration: none;
}
.card-info {
  background: #fff;
  border-radius: var(--radius-lg);
  padding: 24px;
  border: 1px solid var(--gray-200);
}
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}
.card-header h3 {
  font-size: 18px;
}
.status-tag {
  padding: 4px 12px;
  border-radius: var(--radius-pill);
  font-size: 12px;
  font-weight: 600;
  background: rgba(0, 0, 0, 0.05);
  color: var(--gray-600);
}
.card-detail {
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.card-detail div {
  display: flex;
  justify-content: space-between;
  font-size: 14px;
}
.card-detail span {
  color: var(--gray-500);
}
.day-grid {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 8px;
  margin-top: 18px;
}
.day-item {
  text-align: center;
  padding: 7px 0;
  border-radius: 6px;
  background: var(--gray-50);
  color: var(--gray-600);
  font-size: 12px;
}
.day-item.delivered {
  background: rgba(34, 197, 94, 0.12);
  color: #15803d;
}
.day-item.paused {
  background: rgba(245, 158, 11, 0.12);
  color: #b45309;
}
.day-item.exception {
  background: rgba(239, 68, 68, 0.12);
  color: #b91c1c;
}
</style>

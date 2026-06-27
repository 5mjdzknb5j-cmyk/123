<!-- [future-use] Driver tasks — reserved for driver mobile app -->
<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import client from '@/api/client'

const router = useRouter()
const tasks = ref<any[]>([])
const loading = ref(true)
const driverName = ref(localStorage.getItem('driver_name') || '配送员')
const lightboxSrc = ref('')

function getHeaders() {
  const token = localStorage.getItem('driver_token')
  return token ? { Authorization: `Bearer ${token}` } : {}
}

async function fetchTasks() {
  loading.value = true
  try {
    const res = await client.get('/api/driver/tasks', { headers: getHeaders() })
    if (res.data.ok) tasks.value = res.data.data
    else router.push('/driver/login')
  } catch (e: any) {
    if (e.response?.status === 401) localStorage.removeItem('driver_token')
    router.push('/driver/login')
  }
  loading.value = false
}

async function markDelivered(orderId: number) {
  await client.patch(`/api/driver/tasks/${orderId}/status`, { status: 'delivering' }, { headers: getHeaders() })
  fetchTasks()
}

function logout() {
  localStorage.removeItem('driver_token')
  localStorage.removeItem('driver_name')
  ElMessage.success('已退出登录')
  router.push('/driver/login')
}

onMounted(fetchTasks)
</script>

<template>
  <div class="driver-page">
    <div class="driver-header">
      <div>
        <h2>今日配送</h2>
        <span class="driver-label">{{ driverName }} · {{ tasks.length }} 单</span>
      </div>
      <div class="header-actions">
        <button class="refresh-btn" type="button" @click="fetchTasks"><i class="fas fa-sync-alt"></i></button>
        <button class="logout-btn" type="button" @click="logout">退出</button>
      </div>
    </div>

    <div v-if="loading" class="loading">加载中...</div>
    <div v-else-if="!tasks.length" class="empty">暂无配送任务</div>

    <div class="task-list">
      <div v-for="t in tasks" :key="t.order_id" class="task-card">
        <div class="task-top">
          <span v-if="t.stop_order" class="stop-badge">{{ t.stop_order }}</span>
          <span v-if="t.route_group" class="route-tag">{{ t.route_group }}</span>
          <span class="status-tag" :class="t.status">{{ t.status === 'delivering' ? '配送中' : t.status }}</span>
        </div>
        <div class="task-customer">
          <b>{{ t.customer_name }}</b>
          <a :href="'tel:' + t.phone" class="phone-link"><i class="fas fa-phone"></i> {{ t.phone }}</a>
        </div>
        <div class="task-address">
          <i class="fas fa-map-marker-alt"></i>
          <div>
            <span v-if="t.unit_number">{{ t.unit_number }}, </span>{{ t.address }}
            <span class="suburb-tag">{{ t.suburb }}</span>
          </div>
        </div>
        <div v-if="t.delivery_note" class="task-note">
          <i class="fas fa-sticky-note"></i> {{ t.delivery_note }}
        </div>
        <div v-if="t.today_menu" class="task-menu">
          <span>{{ t.today_menu.dish1 }}</span> · <span>{{ t.today_menu.dish2 }}</span>
          <span v-if="t.drink_choice === 'soup'" class="drink-tag">换汤</span>
        </div>
        <div v-if="t.placement_image" class="task-photo" @click="lightboxSrc = t.placement_image">
          <img :src="t.placement_image" alt="放置位置" />
        </div>
        <button v-if="t.status !== 'delivering'" type="button" class="deliver-btn" @click="markDelivered(t.order_id)">
          <i class="fas fa-check"></i> 标记已送达
        </button>
      </div>
    </div>

    <div v-if="lightboxSrc" class="lightbox" @click="lightboxSrc = ''">
      <img :src="lightboxSrc" alt="" />
      <button type="button" class="lightbox-close" @click.stop="lightboxSrc = ''"><i class="fas fa-times"></i></button>
    </div>
  </div>
</template>

<style scoped>
.driver-page {
  min-height: 100vh;
  background: var(--gray-50);
  padding: 16px;
  padding-bottom: 80px;
}
.driver-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}
.driver-header h2 {
  font-size: 20px;
  margin: 0;
}
.driver-label {
  font-size: 12px;
  color: var(--gray-400);
}
.header-actions {
  display: flex;
  gap: 8px;
}
.refresh-btn,
.logout-btn {
  padding: 8px 14px;
  border: 1px solid var(--gray-200);
  background: #fff;
  border-radius: var(--radius-sm);
  font-size: 13px;
  cursor: pointer;
}
.loading,
.empty {
  text-align: center;
  padding: 60px 0;
  color: var(--gray-400);
}
.task-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.task-card {
  background: #fff;
  border-radius: var(--radius-md);
  padding: 16px;
  border: 1px solid var(--gray-200);
}
.task-top {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 10px;
}
.stop-badge {
  width: 28px;
  height: 28px;
  border-radius: 50%;
  background: var(--primary);
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 13px;
  font-weight: 700;
}
.route-tag {
  font-size: 11px;
  padding: 2px 8px;
  background: var(--gray-100);
  border-radius: var(--radius-pill);
  font-weight: 600;
}
.status-tag {
  font-size: 11px;
  padding: 2px 8px;
  border-radius: var(--radius-pill);
  margin-left: auto;
}
.status-tag.confirmed {
  background: rgba(0, 0, 0, 0.05);
  color: var(--gray-600);
}
.status-tag.delivering {
  background: rgba(61, 122, 90, 0.1);
  color: var(--accent);
}
.task-customer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}
.task-customer b {
  font-size: 15px;
}
.phone-link {
  font-size: 13px;
  color: var(--primary);
  text-decoration: none;
}
.task-address {
  display: flex;
  gap: 8px;
  font-size: 13px;
  color: var(--gray-600);
  margin-bottom: 8px;
}
.task-address i {
  color: var(--primary);
  margin-top: 2px;
}
.suburb-tag {
  font-size: 11px;
  background: var(--gray-100);
  padding: 1px 6px;
  border-radius: 4px;
  margin-left: 4px;
}
.task-note {
  font-size: 12px;
  color: var(--gray-500);
  padding: 8px 10px;
  background: var(--gray-50);
  border-radius: var(--radius-sm);
  margin-bottom: 8px;
}
.task-menu {
  font-size: 13px;
  color: var(--gray-600);
  margin-bottom: 8px;
}
.drink-tag {
  font-size: 11px;
  background: rgba(0, 0, 0, 0.05);
  padding: 1px 6px;
  border-radius: 4px;
  margin-left: 4px;
}
.task-photo {
  margin-bottom: 10px;
  cursor: pointer;
}
.task-photo img {
  width: 80px;
  height: 60px;
  object-fit: cover;
  border-radius: 6px;
  border: 1px solid var(--gray-200);
}
.deliver-btn {
  width: 100%;
  padding: 10px;
  background: var(--primary);
  color: #fff;
  border: none;
  border-radius: var(--radius-sm);
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
}
.lightbox {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.9);
  z-index: 3000;
  display: flex;
  align-items: center;
  justify-content: center;
}
.lightbox img {
  max-width: 95%;
  max-height: 90vh;
  object-fit: contain;
}
.lightbox-close {
  position: absolute;
  top: 20px;
  right: 20px;
  background: none;
  border: none;
  color: #fff;
  font-size: 24px;
  cursor: pointer;
}
</style>

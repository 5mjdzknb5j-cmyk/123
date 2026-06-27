<script setup lang="ts">
import '@/assets/admin-theme.css'
import { nextTick, ref, onMounted, onUnmounted, watch } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { useRouter, useRoute } from 'vue-router'
import { ElMessageBox } from 'element-plus'
import { adminApi } from '@/api/admin'
import { useAdminDialogMotion, useAdminGsapMotion } from '@/composables/useGsapMotion'
import { logoutConfirmOptions, showCenteredToast } from '@/utils/feedback'
import {
  Menu as IconMenu,
  DataBoard,
  ShoppingCart,
  Food,
  Calendar,
  Ticket,
  List,
  Van,
  UserFilled,
  Money,
  Document,
  MapLocation,
  ChatDotRound,
} from '@element-plus/icons-vue'

const authStore = useAuthStore()
const router = useRouter()
const route = useRoute()

const isCollapsed = ref(false)
const isMobile = ref(false)
const mobileOpen = ref(false)
const sidebarWidth = ref('220px')
const badges = ref<Record<string, number>>({})
const adminPageRef = ref<HTMLElement | null>(null)
const { play: playAdminMotion } = useAdminGsapMotion(adminPageRef)
useAdminDialogMotion()
let badgeTimer: ReturnType<typeof setInterval> | null = null
let resizeFrame = 0

function applyShellLayout() {
  const width = window.innerWidth
  const nextMobile = width <= 760
  const nextCollapsed = !nextMobile && width <= 1200
  const nextSidebarWidth = nextMobile ? '264px' : nextCollapsed ? '64px' : '220px'

  if (isMobile.value !== nextMobile) {
    isMobile.value = nextMobile
    if (!nextMobile) mobileOpen.value = false
  }
  if (isCollapsed.value !== nextCollapsed) isCollapsed.value = nextCollapsed
  if (sidebarWidth.value !== nextSidebarWidth) sidebarWidth.value = nextSidebarWidth
}

function handleResize() {
  if (resizeFrame) return
  resizeFrame = requestAnimationFrame(() => {
    resizeFrame = 0
    applyShellLayout()
  })
}

onMounted(() => {
  applyShellLayout()
  window.addEventListener('resize', handleResize, { passive: true })
  fetchBadges()
  badgeTimer = setInterval(fetchBadges, 30000)
  playAdminMotion()
})
onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  if (resizeFrame) cancelAnimationFrame(resizeFrame)
  if (badgeTimer) clearInterval(badgeTimer)
})

watch(() => route.path, () => {
  mobileOpen.value = false
  fetchBadges()
  nextTick(() => playAdminMotion())
})

const menuItems = [
  { path: '/admin/dashboard', label: '数据看板', icon: DataBoard },
  { path: '/admin/schedule', label: '本周看板', icon: Calendar },
  { path: '/admin/orders', label: '订单管理', icon: ShoppingCart },
  { path: '/admin/menus', label: '菜单管理', icon: Food },
  { path: '/admin/dish-library', label: '菜品库', icon: Food },
  { path: '/admin/plans', label: '套餐管理', icon: List },
  { path: '/admin/cycles', label: '周期管理', icon: Calendar },
  { path: '/admin/redeem', label: '兑换码', icon: Ticket },
  { path: '/admin/prep', label: '备餐统计', icon: IconMenu },
  { path: '/admin/delivery', label: '配送清单', icon: Van },
  { path: '/admin/drivers', label: '配送员', icon: Van },
  { path: '/admin/users', label: '用户管理', icon: UserFilled },
  { path: '/admin/finance', label: '财务统计', icon: Money },
  { path: '/admin/areas', label: '配送区域', icon: MapLocation },
  { path: '/admin/content', label: '内容管理', icon: Document },
  { path: '/admin/sms-config', label: '短信配置', icon: ChatDotRound },
]

async function fetchBadges() {
  try {
    const res = await adminApi.getDashboard()
    if (!res.ok) return
    const totals = res.data?.totals || {}
    badges.value = {
      '/admin/orders': Number(totals.pending_orders || 0),
      '/admin/schedule': Number(totals.exception_orders || 0),
    }
  } catch {
    /* badge refresh should never block navigation */
  }
}

function badgeFor(path: string) {
  return badges.value[path] || 0
}

async function handleLogout() {
  try {
    await ElMessageBox.confirm('确认退出后台账号？', '退出登录', logoutConfirmOptions)
  } catch {
    return
  }
  authStore.logout()
  showCenteredToast('已退出登录', 'success')
}
</script>

<template>
  <el-container class="admin-layout" :class="{ 'is-mobile-shell': isMobile }" style="height: 100vh;">
    <header v-if="isMobile" class="admin-mobile-topbar">
      <button class="mobile-icon-btn" type="button" @click="mobileOpen = true">
        <el-icon><IconMenu /></el-icon>
      </button>
      <div class="mobile-brand">
        <img src="/static/logo-chef.png" alt="饭师傅" />
        <strong>饭师傅 · 后台</strong>
        <span v-if="authStore.isReadonly" class="readonly-chip">只读</span>
      </div>
      <button class="mobile-icon-btn" type="button" aria-label="退出登录" @click="handleLogout">
        <span>退</span>
      </button>
    </header>

    <div v-if="isMobile && mobileOpen" class="sidebar-backdrop" @click="mobileOpen = false"></div>

    <el-aside
      :width="sidebarWidth"
      class="admin-sidebar"
      :class="{ 'mobile-open': mobileOpen }"
    >
      <div class="sidebar-header">
        <div v-show="sidebarWidth !== '64px'" class="brand-row">
          <span class="brand-logo">
            <img src="/static/logo-chef.png" alt="饭师傅" />
          </span>
          <div class="brand-text">
            <span class="brand-name">饭师傅后台</span>
            <span class="brand-user">{{ authStore.username }}</span>
            <span v-if="authStore.isReadonly" class="readonly-chip sidebar-readonly-chip">只读模式</span>
          </div>
        </div>
        <button v-if="isMobile" class="sidebar-close" type="button" @click="mobileOpen = false">×</button>
        <span v-show="sidebarWidth === '64px'" class="brand-logo brand-logo-mini">
          <img src="/static/logo-chef.png" alt="饭师傅" />
        </span>
      </div>
      <el-menu
        :default-active="route.path"
        :collapse="sidebarWidth === '64px'"
        :collapse-transition="false"
        background-color="transparent"
        text-color="#64748b"
        active-text-color="#2563eb"
        router
        class="admin-menu"
      >
        <el-menu-item v-for="item in menuItems" :key="item.path" :index="item.path">
          <el-icon><component :is="item.icon" /></el-icon>
          <template #title>
            <span class="menu-title-label">{{ item.label }}</span>
            <span v-if="badgeFor(item.path)" class="menu-badge">{{ badgeFor(item.path) }}</span>
          </template>
        </el-menu-item>
      </el-menu>
      <div class="sidebar-footer" v-show="sidebarWidth !== '64px'">
        <el-button class="logout-btn" size="small" @click="handleLogout">退出登录</el-button>
      </div>
    </el-aside>
    <el-main class="admin-main">
      <router-view v-slot="{ Component, route: childRoute }">
        <div ref="adminPageRef" class="admin-page-stage">
          <KeepAlive>
            <component :is="Component" :key="childRoute.name || childRoute.path" />
          </KeepAlive>
        </div>
      </router-view>
    </el-main>
  </el-container>
</template>

<style scoped>
.admin-sidebar {
  background: rgba(255, 255, 255, 0.96);
  backdrop-filter: saturate(140%) blur(18px);
  -webkit-backdrop-filter: saturate(140%) blur(18px);
  border-right: 1px solid var(--admin-border, rgba(15, 23, 42, 0.08));
  position: relative;
  transition: width 220ms var(--ease-out), transform 340ms cubic-bezier(0.22, 1, 0.36, 1), box-shadow 340ms var(--ease-out);
  overflow: hidden;
  display: flex;
  flex-direction: column;
  z-index: 20;
  will-change: width, transform;
}

.sidebar-header {
  padding: 20px 16px 16px;
  border-bottom: 1px solid rgba(15, 23, 42, 0.06);
  flex-shrink: 0;
  display: flex;
  justify-content: center;
  align-items: center;
  position: relative;
}

.brand-row {
  display: flex;
  align-items: center;
  gap: 10px;
}

.brand-logo {
  width: 42px;
  height: 42px;
  background: #fff;
  border-radius: 13px;
  border: 1px solid rgba(15, 23, 42, 0.08);
  box-shadow: 0 1px 2px rgba(16, 24, 40, 0.05);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  overflow: hidden;
}

.brand-logo img {
  width: 34px;
  height: 34px;
  object-fit: contain;
  display: block;
}

.brand-logo-mini {
  width: 36px;
  height: 36px;
  border-radius: 12px;
}

.brand-logo-mini img {
  width: 28px;
  height: 28px;
}

.brand-text {
  display: flex;
  flex-direction: column;
}

.brand-name {
  font-size: 16px;
  font-weight: 620;
  color: var(--text);
  line-height: 1.3;
}

.brand-user {
  font-size: 12px;
  color: var(--text-muted);
}

.readonly-chip {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: fit-content;
  min-height: 22px;
  padding: 4px 8px;
  border-radius: 999px;
  background: #f1f5f9;
  color: #475569;
  box-shadow: inset 0 0 0 1px rgba(15, 23, 42, 0.08);
  font-size: 11px;
  font-weight: 620;
  line-height: 1;
  white-space: nowrap;
}

.sidebar-readonly-chip {
  margin-top: 6px;
  background: #eff6ff;
  color: #2563eb;
  box-shadow: inset 0 0 0 1px rgba(37, 99, 235, 0.12);
}

.admin-menu {
  border-right: none !important;
  flex: 1;
  overflow-y: auto;
  padding: 10px 8px;
}

.admin-menu .el-menu-item {
  border-radius: 12px;
  margin: 3px 0;
  height: 42px;
  line-height: 42px;
  transition: background 160ms var(--ease-out), color 160ms var(--ease-out), box-shadow 160ms var(--ease-out), transform 160ms var(--ease-out);
  font-size: 14px;
  font-weight: 640;
}

.admin-menu .el-menu-item:hover {
  background: #f7f8fa !important;
  color: var(--text) !important;
  transform: none;
}

.admin-menu .el-menu-item.is-active {
  background: #eef4ff !important;
  color: var(--brand) !important;
  font-weight: 620;
  box-shadow: inset 0 0 0 1px rgba(37, 99, 235, 0.10);
}

.admin-menu .el-menu-item.is-active .el-icon {
  color: var(--brand) !important;
}

.menu-title-label {
  flex: 1;
}

.menu-badge {
  min-width: 20px;
  height: 20px;
  padding: 0 6px;
  border-radius: 999px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  background: #fef0f0;
  color: #f56c6c;
  font-size: 11px;
  font-weight: 660;
  line-height: 1;
  box-shadow: inset 0 0 0 1px rgba(245, 108, 108, 0.16);
}

.sidebar-footer {
  padding: 16px;
  border-top: 1px solid rgba(15, 23, 42, 0.06);
  flex-shrink: 0;
}

.logout-btn {
  width: 100%;
  border-radius: 14px;
  border: 1px solid var(--admin-border, rgba(15, 23, 42, 0.08));
  color: var(--text-secondary);
  background: #fff;
  font-weight: 500;
  transition: background var(--motion-fast), color var(--motion-fast), border-color var(--motion-fast);
}

.logout-btn:hover {
  color: var(--brand);
  border-color: rgba(10, 132, 255, 0.24);
  background: var(--brand-tint);
}

.admin-main {
  background: var(--admin-bg, #f6f7f9);
  padding: 28px 32px;
  overflow-y: auto;
  position: relative;
  isolation: isolate;
}

.admin-main::before {
  display: none;
}

.admin-mobile-topbar {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  height: 56px;
  z-index: 18;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 14px;
  background: rgba(255, 255, 255, 0.88);
  backdrop-filter: saturate(180%) blur(22px);
  -webkit-backdrop-filter: saturate(180%) blur(22px);
  border-bottom: 1px solid rgba(15, 23, 42, 0.07);
}

.admin-mobile-topbar strong {
  font-size: 17px;
  font-weight: 660;
  color: var(--text);
}

.mobile-brand {
  display: inline-flex;
  align-items: center;
  gap: 9px;
}

.mobile-brand img {
  width: 30px;
  height: 30px;
  object-fit: contain;
  border-radius: 9px;
  background: #fff;
  box-shadow: 0 8px 18px rgba(15, 23, 42, 0.07);
}

.mobile-icon-btn {
  width: 38px;
  height: 38px;
  display: grid;
  place-items: center;
  border-radius: 12px;
  color: var(--text);
  background: rgba(255,255,255,0.62);
  transition: background var(--motion-fast), transform var(--motion-fast);
}

.mobile-icon-btn:active { transform: scale(0.96); }

.sidebar-backdrop {
  position: fixed;
  inset: 0;
  z-index: 19;
  background: rgba(15, 23, 42, 0.38);
  backdrop-filter: blur(8px);
  -webkit-backdrop-filter: blur(8px);
  animation: adminFadeIn 0.28s var(--ease-out);
}

.sidebar-close {
  position: absolute;
  right: 12px;
  top: 18px;
  width: 38px;
  height: 38px;
  border-radius: 50%;
  background: #f5f6fa;
  color: var(--text-secondary);
  font-size: 28px;
  line-height: 1;
}

@media (max-width: 900px) {
  .admin-main { padding: 20px 16px; }
}

@media (max-width: 760px) {
  .admin-sidebar {
    position: fixed;
    top: 0;
    bottom: 0;
    left: 0;
    transform: translateX(-110%);
    box-shadow: 24px 0 70px rgba(15, 23, 42, 0.18);
    border-right: 1px solid rgba(228, 231, 238, 0.86);
    border-radius: 0 24px 24px 0;
  }

  .admin-sidebar.mobile-open {
    transform: translateX(0);
  }

  .admin-main {
    padding: calc(76px + env(safe-area-inset-top, 0px)) 12px 24px;
    width: 100vw;
  }
}

.admin-page-stage {
  min-height: 100%;
  transform-origin: 50% 24px;
}
</style>

<script setup lang="ts">
import { nextTick, ref, watch, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { useContactActions } from '@/composables/useContactActions'
import { shouldReduceMotion, smoothScrollToY, smoothScrollToTarget } from '@/composables/useGsapMotion'
import { logoutConfirmOptions } from '@/utils/feedback'
import { gsap } from 'gsap'
import { ElMessageBox } from 'element-plus'

const props = withDefaults(defineProps<{ interactionLocked?: boolean }>(), {
  interactionLocked: false,
})
const emit = defineEmits<{ order: []; login: [] }>()
const router = useRouter()
const userStore = useUserStore()
const { showAppToast } = useContactActions()

const mobileMenuOpen = ref(false)
const mobileMenuRef = ref<HTMLElement | null>(null)
let mobileMenuTween: gsap.core.Tween | gsap.core.Timeline | null = null

const navSections = [
  { id: 'plans', label: '套餐' },
  { id: 'menu', label: '菜单' },
  { id: 'delivery', label: '配送范围' },
  { id: 'about', label: '关于我们' },
]

function scrollElement(id: string) {
  smoothScrollToTarget(id)
}

function scrollTo(id: string) {
  if (props.interactionLocked) return
  mobileMenuOpen.value = false
  if (router.currentRoute.value.path !== '/') {
    router.push({ path: '/', hash: `#${id}` })
    return
  }
  scrollElement(id)
}

function startBooking() {
  if (props.interactionLocked) return
  mobileMenuOpen.value = false
  if (router.currentRoute.value.path === '/') {
    emit('order')
    return
  }
  router.push({ path: '/', query: { book: 'weekly' } })
}

function goTop() {
  if (props.interactionLocked) return
  mobileMenuOpen.value = false
  if (router.currentRoute.value.path !== '/') { router.push('/'); return }
  smoothScrollToY(0)
}

function toggleMobile() {
  if (props.interactionLocked) return
  mobileMenuOpen.value = !mobileMenuOpen.value
}

async function animateMobileMenu(open: boolean) {
  await nextTick()
  const menu = mobileMenuRef.value
  if (!menu) return
  const links = Array.from(menu.querySelectorAll<HTMLElement>('a, .mobile-group-label'))
  mobileMenuTween?.kill()
  gsap.killTweensOf([menu, ...links])

  if (shouldReduceMotion()) {
    gsap.set(menu, {
      autoAlpha: open ? 1 : 0,
      y: 0,
      scale: 1,
      pointerEvents: open ? 'auto' : 'none',
    })
    return
  }

  if (open) {
    gsap.set(menu, {
      visibility: 'visible',
      pointerEvents: 'auto',
      transformOrigin: '50% 0%',
    })
    gsap.set(links, { autoAlpha: 0, y: -4 })
    mobileMenuTween = gsap.timeline({
      defaults: { ease: 'power3.out' },
    })
      .fromTo(
        menu,
        { autoAlpha: 0, y: -18, scale: 0.985 },
        { autoAlpha: 1, y: 0, scale: 1, duration: 0.42, ease: 'expo.out' },
      )
      .to(
        links,
        { autoAlpha: 1, y: 0, duration: 0.28, stagger: 0.026, ease: 'power3.out' },
        '-=0.26',
      )
    return
  }

  mobileMenuTween = gsap.to(menu, {
    autoAlpha: 0,
    y: -12,
    scale: 0.992,
    duration: 0.24,
    ease: 'power2.inOut',
    onComplete: () => {
      gsap.set(menu, { pointerEvents: 'none' })
    },
  })
}

function goOrderLookup() {
  if (props.interactionLocked) return
  mobileMenuOpen.value = false
  pushPageTop('/order-lookup')
}

function goOrders() {
  if (props.interactionLocked) return
  mobileMenuOpen.value = false
  if (userStore.isLoggedIn) pushPageTop('/my/orders')
  else goOrderLookup()
}

function goAccount() {
  if (props.interactionLocked) return
  mobileMenuOpen.value = false
  if (userStore.isLoggedIn) pushPageTop('/my/profile')
  else emit('login')
}

function goMobileAccount() {
  if (props.interactionLocked) return
  mobileMenuOpen.value = false
  if (userStore.isLoggedIn) pushPageTop('/my/orders')
  else emit('login')
}

function pushPageTop(path: string) {
  router.push(path).then(() => {
    requestAnimationFrame(() => window.scrollTo({ top: 0, left: 0, behavior: 'auto' }))
  })
}

async function logout() {
  if (props.interactionLocked) return
  mobileMenuOpen.value = false
  try {
    await ElMessageBox.confirm('确认退出当前账号？', '退出登录', logoutConfirmOptions)
  } catch {
    return
  }
  userStore.logout()
  showAppToast('已退出登录', 'success')
  router.push('/')
}

onUnmounted(() => {
  mobileMenuTween?.kill()
})

watch(mobileMenuOpen, (open) => {
  void animateMobileMenu(open)
})
</script>

<template>
  <nav class="nav" id="nav">
    <div class="nav-inner">
      <a href="/" class="nav-brand" @click.prevent="goTop">
        <img src="/static/logo-chef.png" alt="饭师傅" class="nav-logo" width="32" height="32" />
        <span class="nav-brand-text">
          饭师傅 <span class="nav-sub">小饭桌</span>
        </span>
      </a>

      <div class="nav-links">
        <button
          v-for="s in navSections" :key="s.id"
          class="nav-link"
          type="button"
          :disabled="props.interactionLocked"
          @click="scrollTo(s.id)"
        >{{ s.label }}</button>

        <!-- 查询订单 -->
        <button class="nav-link" type="button" :disabled="props.interactionLocked" @click="goOrders">
          {{ userStore.isLoggedIn ? '我的订单' : '查询订单' }}
        </button>

        <button class="nav-account" type="button" title="我的账号" :disabled="props.interactionLocked" @click="goAccount">
          <i class="fas fa-user-circle"></i>
        </button>
        <button v-if="userStore.isLoggedIn" class="nav-link logout-link" type="button" :disabled="props.interactionLocked" @click="logout">退出</button>
        <button class="nav-cta" type="button" :disabled="props.interactionLocked" @click="startBooking">预约</button>
      </div>

      <div class="hide-desktop" style="display:flex;align-items:center;gap:4px;">
        <button class="nav-account" type="button" aria-label="我的订单" :disabled="props.interactionLocked" @click="goMobileAccount">
          <i class="fas fa-user-circle"></i>
        </button>
        <button v-if="userStore.isLoggedIn" class="nav-logout-icon" type="button" aria-label="退出登录" :disabled="props.interactionLocked" @click="logout">
          <i class="fas fa-arrow-right-from-bracket"></i>
        </button>
        <button class="nav-toggle" type="button" :disabled="props.interactionLocked" @click="toggleMobile" aria-label="菜单">
          <i :class="mobileMenuOpen ? 'fas fa-xmark' : 'fas fa-bars'"></i>
        </button>
      </div>
    </div>
  </nav>

  <div ref="mobileMenuRef" class="mobile-menu" :class="{ open: mobileMenuOpen }">
    <a v-for="s in navSections" :key="s.id" @click.prevent="scrollTo(s.id)">{{ s.label }}</a>
    <a @click.prevent="goOrders">
      {{ userStore.isLoggedIn ? '我的订单' : '查询订单' }}
    </a>
    <a @click.prevent="goAccount">我的账号</a>
    <a v-if="userStore.isLoggedIn" @click.prevent="logout">退出登录</a>
    <a @click.prevent="startBooking" style="color: var(--brand); font-weight: 640;">预约 →</a>
  </div>
</template>

<style scoped>
.nav {
  position: fixed; top: 0; left: 0; right: 0;
  height: var(--nav-h); z-index: 100;
  background: transparent;
  border-bottom: none;
  transition: background var(--motion) var(--ease-out);
  padding: 16px 0;
}
.nav-inner {
  max-width: 1160px; height: 100%; margin: 0 auto; padding: 0 10px 0 20px;
  display: flex; align-items: center; justify-content: space-between; gap: 12px;
  background: rgba(255,255,255,0.72);
  backdrop-filter: saturate(180%) blur(22px);
  -webkit-backdrop-filter: saturate(180%) blur(22px);
  border: 1px solid rgba(255,255,255,0.6);
  border-radius: var(--r-full);
  box-shadow: 0 12px 40px rgba(16, 24, 40, 0.08), 0 2px 6px rgba(16, 24, 40, 0.04), inset 0 1px 0 rgba(255,255,255,0.5);
  transform: translateZ(0);
  will-change: transform;
}
.nav-brand {
  display: flex; align-items: center; gap: 9px;
  font-weight: 640; font-size: 19px; letter-spacing: -0.01em; color: var(--text); text-decoration: none;
}
.nav-logo {
  width: 32px; height: 32px; border-radius: 10px; object-fit: cover;
  background: #fff; box-shadow: 0 1px 3px rgba(0,0,0,0.08);
}
.nav-brand-text { display: flex; align-items: baseline; gap: 5px; }
.nav-sub { font-size: 12px; font-weight: 500; color: var(--text-secondary); }

.nav-links { display: none; align-items: center; gap: 2px; }
.nav-link {
  padding: 9px 13px; font-size: 14.5px; font-weight: 520; color: var(--text-secondary);
  border-radius: var(--r-full); transition: background var(--motion-fast) var(--ease-out), color var(--motion-fast), transform var(--motion-fast) var(--ease-out);
  background: none; border: none; cursor: pointer; white-space: nowrap;
}
.nav-link:hover { color: var(--text); background: var(--gray-100); }
.nav-link:active { transform: scale(0.96); }
.logout-link { color: var(--c-danger); }
.logout-link:hover { color: var(--c-danger); background: #fff1f0; }
.nav-cta {
  padding: 10px 20px; background: var(--brand); background-image: var(--grad-brand); color: #fff !important;
  border-radius: var(--r-full); font-size: 15px; font-weight: 600; letter-spacing: 0.01em;
  margin-left: 8px; transition: transform var(--motion-fast) var(--ease-spring), box-shadow var(--motion) var(--ease-out), filter var(--motion-fast);
  border: none; cursor: pointer;
  box-shadow: var(--shadow-brand-sm);
  will-change: transform;
}
.nav-cta:hover { transform: translateY(-1px); box-shadow: var(--shadow-brand); filter: saturate(1.06); }
.nav-cta:active { transform: translateY(0) scale(0.96); }

.nav-toggle {
  width: 38px; height: 38px; display: flex; align-items: center; justify-content: center;
  color: var(--text); border-radius: var(--r-full); font-size: 18px; transition: background var(--motion-fast);
}
.nav-toggle:hover { background: var(--gray-100); }
.nav-account {
  width: 38px; height: 38px; display: flex; align-items: center; justify-content: center;
  color: var(--text); border-radius: var(--r-full); font-size: 17px; transition: background var(--motion-fast), transform var(--motion-fast) var(--ease-out);
  cursor: pointer; text-decoration: none; border: 0; background: transparent;
}
.nav-account:hover { background: var(--gray-100); color: var(--brand); }
.nav-account:active { transform: scale(0.94); }
.nav-account:disabled,
.nav-link:disabled,
.nav-cta:disabled,
.nav-toggle:disabled,
.nav-logout-icon:disabled {
  opacity: 0.52;
  cursor: default;
  transform: none;
}
.nav-logout-icon {
  width: 36px;
  height: 36px;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 0;
  border-radius: var(--r-full);
  background: rgba(254,242,242,0.82);
  color: #dc2626;
  transition: background var(--motion-fast), transform var(--motion-fast) var(--ease-out);
}
.nav-logout-icon:active { transform: scale(0.94); }

/* Contact dropdown */
.contact-wrap { position: relative; }
.contact-dropdown {
  position: absolute; top: 100%; right: 0; margin-top: 8px;
  background: #fff; border-radius: var(--r-lg); padding: 8px;
  box-shadow: var(--shadow-lg);
  border: 1px solid var(--line);
  min-width: 220px; z-index: 200;
  animation: fadeInDown var(--motion-fast) var(--ease-out);
  transform-origin: top right;
}
@keyframes fadeInDown { from { opacity: 0; transform: translate3d(0,-6px,0) scale(0.98); } to { opacity: 1; transform: translate3d(0,0,0) scale(1); } }
.contact-item {
  display: flex; align-items: center; gap: 10px; padding: 10px 12px;
  border-radius: var(--r-md); width: 100%; border: none; background: none;
  font-size: 14px; cursor: pointer; transition: background var(--motion-fast), transform var(--motion-fast) var(--ease-out); text-align: left;
}
.contact-item:hover { background: var(--gray-50); }
.contact-item:active { transform: scale(0.98); }
.contact-item i { font-size: 18px; width: 22px; text-align: center; }
.contact-item span { flex: 1; font-weight: 500; }
.contact-item small { font-size: 11px; color: var(--gray-400); white-space: nowrap; }

@media (min-width: 820px) {
  .nav-links { display: flex; }
  .nav-toggle { display: none; }
}

@media (max-width: 520px) {
  .nav {
    height: var(--nav-h);
    padding: 0;
    background: rgba(255,255,255,0.88);
    backdrop-filter: saturate(180%) blur(20px);
    -webkit-backdrop-filter: saturate(180%) blur(20px);
    border-bottom: 1px solid rgba(228,231,238,0.82);
  }
  .nav-inner {
    margin: 0;
    height: 100%;
    border-radius: 0;
    border: 0;
    padding: 0 12px;
    background: transparent;
    box-shadow: none;
    backdrop-filter: none;
    -webkit-backdrop-filter: none;
  }
  .nav-brand { gap: 8px; }
  .nav-logo { width: 30px; height: 30px; border-radius: 9px; }
  .nav-brand-text { font-size: 17px; }
  .nav-sub { display: none; }
  .nav-account,
  .nav-toggle {
    width: 32px;
    height: 32px;
  }
  .nav-logout-icon { width: 32px; height: 32px; }
}

/* 移动菜单 */
.mobile-menu {
  position: fixed; top: var(--nav-h); left: 0; right: 0;
  background: rgba(255,255,255,0.96);
  backdrop-filter: saturate(180%) blur(20px);
  -webkit-backdrop-filter: saturate(180%) blur(20px);
  border-bottom: 1px solid var(--line);
  z-index: 99;
  opacity: 0;
  visibility: hidden;
  pointer-events: none;
  transform: translateY(-14px);
  transition: none;
  will-change: opacity, transform;
  padding: 8px 16px 16px;
  max-height: calc(100vh - var(--nav-h));
  overflow-y: auto;
}
.mobile-menu.open {
  opacity: 1;
  visibility: visible;
  pointer-events: auto;
  transform: translateY(0);
}
.mobile-menu a {
  display: block; padding: 12px 8px; font-size: 16px; font-weight: 620;
  border-bottom: 1px solid var(--gray-100); color: var(--text);
  cursor: pointer; text-decoration: none;
}
.mobile-menu a:last-of-type { border-bottom: none; }
.mobile-contact-group {
  border-bottom: 1px solid var(--gray-100); padding-bottom: 4px;
}
.mobile-group-label {
  display: block; padding: 14px 8px 6px; font-size: 12px; font-weight: 600;
  color: var(--text-secondary); text-transform: uppercase; letter-spacing: 0;
}
.mobile-contact-group a {
  font-size: 15px; padding: 12px 8px 12px 16px;
}
.mobile-hint {
  float: right; font-size: 12px; color: var(--gray-400);
}
</style>

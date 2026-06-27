<script setup lang="ts">
import { ref, computed, onMounted, onBeforeUnmount, nextTick, watch } from 'vue'
import { publicApi } from '@/api/public'
import { useContentStore } from '@/stores/content'
import { animateSoftList, shouldReduceMotion } from '@/composables/useGsapMotion'
import { gsap } from 'gsap'

const allMenus = ref<any[]>([])
const weeks = computed(() => [nextWeekStart.value, thisWeekStart.value])
const activeIdx = ref(0)
const contentStore = useContentStore()
const c = computed(() => contentStore.content)

const dayNames = ['周一', '周二', '周三', '周四', '周五']
const tabRefs = ref<HTMLElement[]>([])
const menuPanelRef = ref<HTMLElement | null>(null)
const indicatorRef = ref<HTMLElement | null>(null)
const indicatorStyle = ref({ left: '0px', width: '0px' })
let resizeTimer: ReturnType<typeof setTimeout> | null = null

function getWeekStart(date: Date): string {
  const d = new Date(date)
  const dow = d.getDay()
  d.setDate(d.getDate() - dow + (dow === 0 ? -6 : 1))
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
}

const thisWeekStart = computed(() => getWeekStart(new Date()))
const nextWeekStart = computed(() => {
  const d = new Date(); d.setDate(d.getDate() + 7)
  return getWeekStart(d)
})

function parseDate(value: string) {
  const parts = value.split('-').map(Number)
  const y = parts[0] || new Date().getFullYear()
  const m = parts[1] || 1
  const d = parts[2] || 1
  return new Date(y, (m || 1) - 1, d || 1)
}

function addDays(value: string, days: number) {
  const d = parseDate(value)
  d.setDate(d.getDate() + days)
  return d
}

function fmtShort(d: Date) {
  return `${String(d.getMonth() + 1).padStart(2, '0')}/${String(d.getDate()).padStart(2, '0')}`
}

function weekRange(w: string) {
  return `${fmtShort(parseDate(w))} - ${fmtShort(addDays(w, 4))}`
}

function dayDate(w: string, dayIndex: number) {
  return fmtShort(addDays(w, dayIndex))
}

function dayAccent(dayIndex: number) {
  return ['#0a84ff', '#34c759', '#ff9500', '#af52de', '#ff3b30'][dayIndex] || '#0a84ff'
}

function daySoft(dayIndex: number) {
  return ['#eef6ff', '#eefaf1', '#fff7e8', '#f8f0ff', '#fff1f0'][dayIndex] || '#eef6ff'
}

function tabLabel(w: string) {
  if (w === nextWeekStart.value) return `下周菜单`
  if (w === thisWeekStart.value) return `本周菜单`
  return `菜单`
}

const currentWeek = computed(() => weeks.value[activeIdx.value] || nextWeekStart.value)
const currentMenus = computed(() =>
  allMenus.value
    .filter(m => m.week_start === currentWeek.value)
    .sort((a, b) => a.day_index - b.day_index)
)

function menuDishes(m: any) {
  return [m.dish1, m.dish2]
    .filter(Boolean)
    .map((name: string) => ({
      name,
      note: dishEnglishNote(name),
    }))
}

function dishEnglishNote(name: string) {
  const n = String(name || '')
  const notes: Record<string, string> = {
    红烧牛肋条: 'Slow-braised beef short rib',
    番茄炒鸡蛋: 'Tomato and egg stir-fry',
    宫保鸡丁: 'Kung pao chicken',
    肉末茄子: 'Minced pork with eggplant',
    鱼香肉丝: 'Yu xiang shredded pork',
    干锅花菜: 'Dry-pot cauliflower',
    三杯鸡: 'Three-cup chicken',
    麻婆豆腐: 'Mapo tofu',
    咖喱鸡: 'Curry chicken',
    辣椒炒肉: 'Stir-fried pork with chilli',
    土豆炖牛肉: 'Braised beef with potato',
    粉蒸排骨: 'Steamed pork ribs with rice flour',
    土豆红烧肉: 'Braised pork belly with potato',
    黄焖鸡: 'Braised yellow chicken',
    黄焖羊肉: 'Braised lamb stew',
    重庆鸡公煲: 'Chongqing chicken hotpot',
    干锅鸡翅: 'Dry-pot chicken wings',
    可乐鸡翅: 'Cola chicken wings',
    回锅肉: 'Twice-cooked pork',
    炒合菜: 'Mixed vegetable stir-fry',
    韭菜炒鸡蛋: 'Chive and egg stir-fry',
    炒青菜: 'Seasonal greens',
    家常豆腐: 'Home-style tofu',
    蒜炒西兰花: 'Garlic broccoli',
  }
  if (notes[n]) return notes[n]
  if (/鸡|凤爪|翅/.test(n)) return 'Chicken house special'
  if (/牛|羊/.test(n)) return 'Slow-cooked meat dish'
  if (/鱼|虾|海鲜/.test(n)) return 'Seafood house dish'
  if (/蛋/.test(n)) return 'Classic egg stir-fry'
  if (/豆腐/.test(n)) return 'Home-style tofu dish'
  if (/青菜|西兰花|生菜|娃娃菜|黄瓜|包菜|豆角|花菜|茄子|土豆|合菜|木耳|毛豆/.test(n)) return 'Seasonal vegetable dish'
  if (/猪|肉|排骨/.test(n)) return 'House-style pork dish'
  return 'Home-style Chinese meal'
}

function updateIndicator() {
  const el = tabRefs.value[activeIdx.value]
  if (!el) return
  const parent = el.parentElement
  if (!parent) return
  const pl = parent.getBoundingClientRect().left + parseFloat(getComputedStyle(parent).paddingLeft)
  const x = el.getBoundingClientRect().left - pl
  const width = el.offsetWidth
  indicatorStyle.value = {
    left: `${x}px`,
    width: `${width}px`,
  }
  const indicator = indicatorRef.value
  if (!indicator) return
  if (shouldReduceMotion()) {
    gsap.set(indicator, { x, width })
  } else {
    gsap.to(indicator, {
      x,
      width,
      duration: 0.38,
      ease: 'power3.out',
      overwrite: true,
    })
  }
}

async function switchTab(idx: number) {
  activeIdx.value = idx
  const w = weeks.value[idx]
  if (w && !allMenus.value.some(m => m.week_start === w)) {
    const res = await publicApi.getMenus(w)
    if (res.ok) allMenus.value.push(...res.data)
  }
  await nextTick()
  updateIndicator()
  animateSoftList(menuPanelRef.value, '.menu-day, .menu-empty, .menu-note')
}

function handleMenuWeekEvent(e: Event) {
  const detail = (e as CustomEvent).detail
  if (detail?.week === 'next') switchTab(0)
  if (detail?.week === 'this') switchTab(1)
}

function handleResize() {
  if (resizeTimer) window.clearTimeout(resizeTimer)
  resizeTimer = window.setTimeout(() => {
    void nextTick(updateIndicator)
  }, 120)
}

onMounted(async () => {
  window.addEventListener('fanshifu-menu-week', handleMenuWeekEvent)
  window.addEventListener('resize', handleResize, { passive: true })
  const [thisRes, nextRes] = await Promise.all([
    publicApi.getMenus(thisWeekStart.value),
    publicApi.getMenus(nextWeekStart.value),
  ])

  const rows = [
    ...(thisRes.ok ? thisRes.data : []),
    ...(nextRes.ok ? nextRes.data : []),
  ]
  allMenus.value = rows
  activeIdx.value = 0
  await nextTick()
  updateIndicator()
  animateSoftList(menuPanelRef.value, '.menu-day, .menu-empty, .menu-note')
})

onBeforeUnmount(() => {
  window.removeEventListener('fanshifu-menu-week', handleMenuWeekEvent)
  window.removeEventListener('resize', handleResize)
  if (resizeTimer) window.clearTimeout(resizeTimer)
})

watch(activeIdx, () => nextTick(updateIndicator))
</script>

<template>
  <section class="section" id="menu">
    <div class="container">
      <span class="section-eyebrow"><i class="fas fa-utensils"></i> 菜单开放</span>
      <h2 class="section-title">{{ c.menu_title || '下周吃什么，' }}<span>提前知道。</span></h2>
      <p class="section-sub">{{ c.menu_subtitle || '下周菜单优先展示，也可以切回本周。每周工作日五天，每天一送。' }}</p>

      <div class="menu-tabs">
        <button
          v-for="(w, i) in weeks" :key="w"
          :ref="(el) => { if (el) tabRefs[i] = el as HTMLElement }"
          class="menu-tab" :class="{ active: i === activeIdx }"
          @click="switchTab(i)"
        >
          <strong>{{ tabLabel(w) }}</strong>
          <small>{{ weekRange(w) }}</small>
        </button>
        <span ref="indicatorRef" class="menu-tab-indicator" :style="{ width: indicatorStyle.width }"></span>
      </div>

      <div ref="menuPanelRef" class="menu-panel active">
        <div v-if="currentMenus.length" class="menu-days">
          <div
            v-for="m in currentMenus"
            :key="m.id"
            class="menu-day"
            :style="{ '--day-accent': dayAccent(m.day_index), '--day-soft': daySoft(m.day_index) }"
          >
            <div class="menu-day-label">
              <span class="menu-day-title">{{ dayNames[m.day_index] || '周一' }}</span>
              <span class="menu-day-date">{{ dayDate(currentWeek, m.day_index) }}</span>
            </div>
            <ul class="menu-day-dishes">
              <li
                v-for="dish in menuDishes(m)"
                :key="dish.name"
                class="dish-line"
              >
                <span class="dish-main">
                  <span class="dish-name">{{ dish.name }}</span>
                  <span class="dish-note">{{ dish.note }}</span>
                </span>
              </li>
              <li v-if="m.drink" class="side">
                <span class="side-label">Drink / Soup</span>
                <span class="side-text">{{ m.drink }}</span>
              </li>
            </ul>
          </div>
        </div>
        <div v-else class="menu-empty">
          <i class="fas fa-utensils"></i>
          <p>{{ tabLabel(currentWeek) }}正在准备中</p>
          <span>{{ weekRange(currentWeek) }}</span>
        </div>
        <div class="menu-note">
          <i class="fas fa-info-circle"></i>
          <span>{{ c.menu_note || '菜单 = 每天 2 道菜 + 1 份汤或饮品。配送日：工作日（周一到周五）。' }}</span>
        </div>
      </div>
    </div>
  </section>
</template>

<style scoped>
.menu-tabs {
  display: inline-flex;
  position: relative;
  padding: 8px;
  background: var(--gray-100);
  border: 1px solid var(--line);
  border-radius: var(--r-full);
  margin-bottom: 52px;
  max-width: 100%;
  overflow-x: auto;
  -webkit-overflow-scrolling: touch;
  scrollbar-width: none;
}
.menu-tabs::-webkit-scrollbar { display: none; }
.menu-tab {
  position: relative;
  z-index: 2;
  padding: 13px 28px;
  font-weight: 900;
  color: var(--text-secondary);
  border-radius: var(--r-full);
  transition: color var(--motion-fast) var(--ease-out), transform var(--motion-fast) var(--ease-out);
  background: none; border: none; cursor: pointer;
  white-space: nowrap;
  display: grid;
  gap: 3px;
  text-align: center;
}
.menu-tab:active { transform: scale(0.97); }
.menu-tab strong {
  font-size: 20px;
  line-height: 1.1;
}
.menu-tab small {
  font-size: 13px;
  color: var(--text-tertiary);
  font-weight: 850;
}
.menu-tab.active { color: var(--text); }
.menu-tab.active small { color: var(--brand); }
.menu-tab-indicator {
  position: absolute;
  top: 8px;
  left: 0;
  height: calc(100% - 16px);
  background: #fff;
  border-radius: var(--r-full);
  box-shadow: var(--shadow-sm);
  transition: none;
  z-index: 1;
  will-change: transform, width;
}
.menu-panel { transform: translateZ(0); }

.menu-days {
  display: grid;
  grid-template-columns: 1fr;
  gap: 18px;
}
@media (min-width: 640px) { .menu-days { grid-template-columns: 1fr 1fr; } }
@media (min-width: 920px) { .menu-days { grid-template-columns: repeat(5, 1fr); gap: 18px; } }

.menu-day {
  --day-accent: var(--brand);
  --day-soft: var(--brand-tint);
  background: #fff;
  border-radius: 24px;
  padding: 28px 24px;
  border: 1px solid rgba(224, 228, 236, 0.9);
  box-shadow: 0 18px 46px rgba(20, 28, 43, 0.05);
  transition: transform var(--motion) var(--ease-out), box-shadow var(--motion), border-color var(--motion);
  will-change: transform;
}
.menu-day:hover {
  transform: translateY(-4px);
  box-shadow: 0 24px 62px rgba(20, 28, 43, 0.08);
  border-color: color-mix(in srgb, var(--day-accent) 20%, var(--line));
}
.menu-day:active { transform: translateY(-1px) scale(0.992); }
.menu-day-label {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 12px;
  font-size: 18px;
  font-weight: 900;
  color: var(--text);
  text-transform: uppercase;
  letter-spacing: 0;
  padding-bottom: 17px;
  border-bottom: 1px solid rgba(219, 224, 233, 0.82);
  margin-bottom: 7px;
}
.menu-day-num { color: var(--gray-500); font-size: 20px; font-weight: 900; }
.menu-day-title {
  position: relative;
  display: inline-flex;
  align-items: center;
}
.menu-day-title::before {
  content: '';
  width: 5px;
  height: 18px;
  border-radius: var(--r-full);
  background: var(--day-accent);
  margin-right: 10px;
  box-shadow: 0 8px 18px color-mix(in srgb, var(--day-accent) 22%, transparent);
}
.menu-day-date {
  color: var(--text-tertiary);
  font-size: 13px;
  font-weight: 850;
  letter-spacing: 0.03em;
}
.menu-day-dishes { list-style: none; padding: 0; margin: 0; }
.menu-day-dishes li {
  display: flex;
  align-items: center;
}
.dish-line {
  min-height: 62px;
  padding: 13px 0 12px;
  color: var(--text);
  border-bottom: 1px solid rgba(231, 234, 240, 0.78);
}
.dish-line:last-of-type {
  border-bottom: 0;
}
.dish-main {
  min-width: 0;
  width: 100%;
  display: grid;
  gap: 5px;
}
.dish-name {
  color: var(--text);
  font-size: 20px;
  line-height: 1.12;
  font-weight: 920;
}
.dish-note {
  color: var(--text-tertiary);
  font-family: "Avenir Next", "SF Pro Text", Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  font-size: 11.5px;
  line-height: 1.25;
  font-weight: 500;
  letter-spacing: 0.018em;
}
.menu-day-dishes li.side {
  justify-content: space-between;
  gap: 12px;
  min-height: 42px;
  padding-top: 12px;
  color: var(--text-secondary);
  border-top: 1px solid rgba(231, 234, 240, 0.78);
}
.side-label {
  font-family: "Avenir Next", "SF Pro Text", Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  font-size: 10px;
  line-height: 1;
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--day-accent);
}
.side-text {
  min-width: 0;
  color: var(--text-secondary);
  font-size: 15px;
  font-weight: 820;
  text-align: right;
}

.menu-note {
  margin-top: 18px;
  padding: 18px 22px;
  background: var(--c-menu-bg);
  border: 1px solid rgba(251, 113, 133, 0.14);
  border-radius: var(--r-md);
  font-size: 18px;
  font-weight: 800;
  color: var(--text-secondary);
  display: flex; align-items: center; gap: 8px;
}
.menu-note i { color: var(--c-menu); }
.menu-empty {
  text-align: center; padding: 58px 20px; color: var(--text-secondary); font-size: 20px;
  display: flex; flex-direction: column; align-items: center;
  background: #fff;
  border: 1px solid var(--line);
  border-radius: 28px;
}
.menu-empty i {
  font-size: 28px;
  color: var(--gray-300);
  margin-bottom: 12px;
}
.menu-empty p {
  margin: 0 0 6px;
  font-weight: 900;
  color: var(--text);
}
.menu-empty span {
  font-size: 14px;
  font-weight: 800;
  color: var(--text-tertiary);
}

.section-title span { color: var(--brand); }

@media (max-width: 520px) {
  #menu.section {
    padding-top: 58px;
    padding-bottom: 52px;
  }

  .menu-tabs {
    display: flex;
    width: 100%;
    max-width: 100%;
    margin-bottom: 18px;
    padding: 4px;
    border-radius: 18px;
  }
  .menu-tab {
    flex: 1 1 0;
    min-width: 0;
    padding: 8px 4px;
    border-radius: 15px;
    gap: 1px;
  }
  .menu-tab strong { font-size: 15px; }
  .menu-tab small { font-size: 10.5px; }
  .menu-tab-indicator {
    top: 4px;
    height: calc(100% - 8px);
  }
  .menu-days {
    grid-template-columns: 1fr;
    gap: 10px;
  }
  .menu-day {
    padding: 15px 16px;
    border-radius: 18px;
    min-height: 0;
  }
  .menu-day:hover {
    transform: none;
    box-shadow: var(--shadow-xs);
  }
  .menu-day-label {
    gap: 8px;
    font-size: 15px;
    padding-bottom: 10px;
    margin-bottom: 3px;
  }
  .menu-day-title::before {
    width: 4px;
    height: 15px;
    margin-right: 8px;
  }
  .menu-day-date { font-size: 14px; }
  .menu-day-dishes li {
    line-height: 1.28;
  }
  .menu-day-dishes li i { font-size: 6px; }
  .dish-line {
    min-height: 48px;
    padding: 8px 0;
  }
  .dish-main { gap: 3px; }
  .dish-name {
    font-size: 16px;
    line-height: 1.16;
  }
  .dish-note { font-size: 10.5px; }
  .menu-day-dishes li.side {
    min-height: 34px;
    padding-top: 9px;
  }
  .side-label { font-size: 9px; }
  .side-text { font-size: 12px; }
  .menu-note {
    align-items: flex-start;
    margin-top: 12px;
    padding: 12px 13px;
    border-radius: 16px;
    font-size: 13px;
    line-height: 1.45;
  }
  .menu-note i { margin-top: 3px; }
  .menu-empty {
    padding: 30px 16px;
    font-size: 16px;
    border-radius: 18px;
  }
}
</style>

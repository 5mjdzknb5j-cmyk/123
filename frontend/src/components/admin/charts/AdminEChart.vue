<script setup lang="ts">
import { nextTick, onBeforeUnmount, onMounted, ref, shallowRef, watch } from 'vue'

declare global {
  interface Window {
    echarts?: any
    __fanshifuEchartsPromise?: Promise<any>
  }
}

const props = withDefaults(defineProps<{
  option: Record<string, any>
  height?: string
  renderer?: 'canvas' | 'svg'
}>(), {
  height: '320px',
  renderer: 'canvas',
})

const chartEl = ref<HTMLElement | null>(null)
const chart = shallowRef<any>(null)
const failed = ref(false)
let resizeObserver: ResizeObserver | null = null
let disposed = false
let fallbackResize: (() => void) | null = null

function loadECharts() {
  if (window.echarts) return Promise.resolve(window.echarts)
  if (window.__fanshifuEchartsPromise) return window.__fanshifuEchartsPromise
  window.__fanshifuEchartsPromise = new Promise((resolve, reject) => {
    const script = document.createElement('script')
    script.src = '/vendor/echarts.min.js'
    script.async = true
    script.onload = () => window.echarts ? resolve(window.echarts) : reject(new Error('ECharts not available'))
    script.onerror = (error) => {
      window.__fanshifuEchartsPromise = undefined
      reject(error)
    }
    document.head.appendChild(script)
  })
  return window.__fanshifuEchartsPromise
}

async function mountChart() {
  await nextTick()
  const el = chartEl.value
  if (!el) return
  try {
    const echarts = await loadECharts()
    if (disposed || !chartEl.value) return
    chart.value = echarts.init(el, null, { renderer: props.renderer })
    chart.value.setOption(props.option || {}, true)
    if (typeof ResizeObserver !== 'undefined') {
      resizeObserver = new ResizeObserver(() => chart.value?.resize())
      resizeObserver.observe(el)
    } else {
      fallbackResize = () => chart.value?.resize()
      globalThis.addEventListener('resize', fallbackResize, { passive: true })
    }
  } catch {
    if (!disposed) failed.value = true
  }
}

watch(() => props.option, (option) => {
  if (!chart.value) return
  chart.value.setOption(option || {}, true)
}, { deep: true })

onMounted(mountChart)

onBeforeUnmount(() => {
  disposed = true
  resizeObserver?.disconnect()
  resizeObserver = null
  if (fallbackResize) globalThis.removeEventListener('resize', fallbackResize)
  fallbackResize = null
  chart.value?.dispose()
  chart.value = null
})
</script>

<template>
  <div class="admin-echart-shell" :style="{ height }">
    <div v-if="failed" class="chart-fallback">图表加载失败，数据仍可在下方表格查看</div>
    <div v-else ref="chartEl" class="admin-echart"></div>
  </div>
</template>

<style scoped>
.admin-echart-shell {
  width: 100%;
  min-height: 220px;
  position: relative;
}

.admin-echart {
  width: 100%;
  height: 100%;
}

.chart-fallback {
  height: 100%;
  min-height: 220px;
  display: grid;
  place-items: center;
  border: 1px dashed rgba(148, 163, 184, 0.4);
  border-radius: 18px;
  background: rgba(248, 250, 252, 0.66);
  color: var(--text-muted);
  font-size: 13px;
  font-weight: 600;
}
</style>

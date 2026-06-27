<script setup lang="ts">
import { computed } from 'vue'

interface DonutItem {
  label: string
  value: number
  valueLabel?: string
  color?: string
}

const props = withDefaults(defineProps<{
  items: DonutItem[]
  centerValue?: string | number
  centerLabel?: string
  emptyText?: string
}>(), {
  centerValue: '',
  centerLabel: '',
  emptyText: '暂无数据',
})

const radius = 43
const circumference = 2 * Math.PI * radius

const safeItems = computed(() =>
  (props.items || [])
    .map((item) => ({
      ...item,
      value: Math.max(0, Number(item.value || 0)),
      color: item.color || '#0a84ff',
    }))
    .filter((item) => item.value > 0),
)

const total = computed(() => safeItems.value.reduce((sum, item) => sum + item.value, 0))
const centerValueText = computed(() => props.centerValue || total.value)

const segments = computed(() => {
  let offset = 0
  return safeItems.value.map((item) => {
    const dash = total.value ? (item.value / total.value) * circumference : 0
    const segment = {
      ...item,
      dash,
      gap: Math.max(0, circumference - dash),
      offset: -offset,
      percent: total.value ? Math.round((item.value / total.value) * 100) : 0,
    }
    offset += dash
    return segment
  })
})
</script>

<template>
  <div class="donut-wrap" role="img" aria-label="后台占比统计图">
    <div v-if="total" class="donut-visual">
      <svg viewBox="0 0 120 120" aria-hidden="true">
        <circle class="donut-base" cx="60" cy="60" :r="radius" />
        <circle
          v-for="segment in segments"
          :key="segment.label"
          class="donut-segment"
          cx="60"
          cy="60"
          :r="radius"
          :stroke="segment.color"
          :stroke-dasharray="`${segment.dash} ${segment.gap}`"
          :stroke-dashoffset="segment.offset"
        />
      </svg>
      <div class="donut-center">
        <strong>{{ centerValueText }}</strong>
        <span>{{ centerLabel }}</span>
      </div>
    </div>
    <p v-else class="donut-empty">{{ emptyText }}</p>

    <div v-if="total" class="donut-legend">
      <div
        v-for="segment in segments"
        :key="segment.label"
        class="legend-item"
        :style="{ '--dot-color': segment.color }"
      >
        <span class="legend-dot"></span>
        <span class="legend-label">{{ segment.label }}</span>
        <strong>{{ segment.valueLabel || segment.value }}</strong>
        <small>{{ segment.percent }}%</small>
      </div>
    </div>
  </div>
</template>

<style scoped>
.donut-wrap {
  display: grid;
  grid-template-columns: minmax(142px, 168px) minmax(0, 1fr);
  gap: 18px;
  align-items: center;
}

.donut-visual {
  position: relative;
  aspect-ratio: 1;
  min-width: 142px;
}

.donut-visual svg {
  width: 100%;
  height: 100%;
  display: block;
  filter: drop-shadow(0 18px 32px rgba(15, 23, 42, 0.08));
}

.donut-base,
.donut-segment {
  fill: none;
  stroke-width: 15;
}

.donut-base {
  stroke: rgba(15, 23, 42, 0.055);
}

.donut-segment {
  stroke-linecap: round;
  transform: rotate(-90deg);
  transform-origin: 60px 60px;
  transition:
    stroke-dasharray 620ms cubic-bezier(0.22, 1, 0.36, 1),
    stroke-dashoffset 620ms cubic-bezier(0.22, 1, 0.36, 1);
}

.donut-center {
  position: absolute;
  inset: 28%;
  display: grid;
  place-items: center;
  text-align: center;
}

.donut-center strong {
  color: var(--text);
  font-size: 28px;
  font-weight: 960;
  line-height: 1;
}

.donut-center span {
  margin-top: 5px;
  color: var(--text-muted);
  font-size: 11px;
  font-weight: 760;
  white-space: nowrap;
}

.donut-legend {
  display: grid;
  gap: 10px;
}

.legend-item {
  display: grid;
  grid-template-columns: 10px minmax(0, 1fr) auto auto;
  gap: 9px;
  align-items: center;
  min-height: 30px;
  padding: 8px 10px;
  border-radius: 14px;
  background: rgba(248, 250, 252, 0.68);
  border: 1px solid rgba(226, 232, 240, 0.72);
}

.legend-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--dot-color);
  box-shadow: 0 0 0 4px color-mix(in srgb, var(--dot-color) 13%, transparent);
}

.legend-label {
  min-width: 0;
  color: var(--text-secondary);
  font-size: 12px;
  font-weight: 760;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.legend-item strong {
  color: var(--text);
  font-size: 13px;
  font-weight: 900;
}

.legend-item small {
  color: var(--text-muted);
  font-size: 11px;
  font-weight: 780;
}

.donut-empty {
  grid-column: 1 / -1;
  min-height: 126px;
  display: grid;
  place-items: center;
  margin: 0;
  color: var(--text-muted);
  font-size: 13px;
  font-weight: 750;
  border: 1px dashed rgba(148, 163, 184, 0.38);
  border-radius: 18px;
  background: rgba(248, 250, 252, 0.58);
}

@media (max-width: 560px) {
  .donut-wrap {
    grid-template-columns: 1fr;
  }

  .donut-visual {
    width: min(62vw, 172px);
    margin: 0 auto;
  }
}
</style>

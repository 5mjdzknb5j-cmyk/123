<script setup lang="ts">
import { computed } from 'vue'

interface ChartItem {
  label: string
  subLabel?: string
  value: number
  valueLabel?: string
  color?: string
}

const props = withDefaults(defineProps<{
  items: ChartItem[]
  max?: number
  valuePrefix?: string
  valueSuffix?: string
  emptyText?: string
}>(), {
  max: 0,
  valuePrefix: '',
  valueSuffix: '',
  emptyText: '暂无数据',
})

const safeItems = computed(() =>
  (props.items || []).map((item) => ({
    ...item,
    value: Math.max(0, Number(item.value || 0)),
    color: item.color || '#0a84ff',
  })),
)

const maxValue = computed(() => Math.max(1, Number(props.max || 0), ...safeItems.value.map((item) => item.value)))
const hasData = computed(() => safeItems.value.some((item) => item.value > 0))

function widthFor(value: number) {
  if (!value) return '0%'
  return `${Math.max(5, Math.round((value / maxValue.value) * 100))}%`
}
</script>

<template>
  <div class="metric-bars" role="img" aria-label="后台统计条形图">
    <template v-if="hasData">
      <div
        v-for="item in safeItems"
        :key="item.label"
        class="metric-row"
        :style="{ '--metric-color': item.color }"
      >
        <div class="metric-row-head">
          <div>
            <span>{{ item.label }}</span>
            <small v-if="item.subLabel">{{ item.subLabel }}</small>
          </div>
          <strong>{{ item.valueLabel || `${valuePrefix}${item.value}${valueSuffix}` }}</strong>
        </div>
        <div class="metric-track">
          <i :style="{ width: widthFor(item.value) }"></i>
        </div>
      </div>
    </template>
    <p v-else class="metric-empty">{{ emptyText }}</p>
  </div>
</template>

<style scoped>
.metric-bars {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.metric-row {
  display: grid;
  gap: 8px;
}

.metric-row-head {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 12px;
}

.metric-row-head div {
  min-width: 0;
}

.metric-row-head span {
  display: block;
  color: var(--text);
  font-size: 13px;
  font-weight: 660;
}

.metric-row-head small {
  display: block;
  margin-top: 3px;
  color: var(--text-muted);
  font-size: 11px;
  font-weight: 700;
}

.metric-row-head strong {
  color: var(--text);
  font-size: 14px;
  font-weight: 680;
  white-space: nowrap;
}

.metric-track {
  height: 12px;
  border-radius: 999px;
  background: rgba(15, 23, 42, 0.055);
  overflow: hidden;
  box-shadow: inset 0 1px 1px rgba(15, 23, 42, 0.04);
}

.metric-track i {
  display: block;
  height: 100%;
  width: 0%;
  border-radius: inherit;
  background:
    linear-gradient(90deg, rgba(255, 255, 255, 0.42), transparent 42%),
    linear-gradient(90deg, color-mix(in srgb, var(--metric-color) 58%, white), var(--metric-color));
  box-shadow: 0 8px 20px color-mix(in srgb, var(--metric-color) 18%, transparent);
  transition: width 620ms cubic-bezier(0.22, 1, 0.36, 1);
}

.metric-empty {
  min-height: 96px;
  display: grid;
  place-items: center;
  margin: 0;
  color: var(--text-muted);
  font-size: 13px;
  font-weight: 600;
  border: 1px dashed rgba(148, 163, 184, 0.38);
  border-radius: 18px;
  background: rgba(248, 250, 252, 0.58);
}
</style>

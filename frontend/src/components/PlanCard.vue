<script setup lang="ts">
import { computed } from 'vue'

const props = defineProps<{ plan: any }>()
const emit = defineEmits<{ order: [] }>()

const isMonth = computed(() => props.plan.code === 'monthly')
const planPrice = computed(() => Number(props.plan.price ?? 0))
const planOriginalPrice = computed(() => Number(props.plan.original_price ?? 0))
const planPerMealPrice = computed(() => Number(props.plan.per_meal_price ?? 0))
const totalDays = computed(() => Number(props.plan.weeks || (isMonth.value ? 4 : 1)) * Number(props.plan.days_per_week || 5))
const mealCount = computed(() => totalDays.value * Number(props.plan.rice_per_day || 2))
const savings = computed(() => Math.max(0, planOriginalPrice.value - planPrice.value))
const fallbackFeatures = computed(() => isMonth.value
  ? [
      { icon: 'far fa-clock', content: '周一到周五每日配送｜四周连续安排，省去反复下单' },
      { icon: 'fas fa-utensils', content: '每天 2 道菜 + 2 盒米饭｜每日两餐安排，工作日更省心' },
      { icon: 'fas fa-mug-hot', content: '含 1 份汤 / 饮品｜每天随餐搭配' },
      { icon: 'fas fa-calendar-check', content: '固定周期安排｜按工作日稳定配送，适合长期吃饭' },
      { icon: 'fas fa-dollar-sign', content: '比周付更划算｜长期吃饭更省心' },
    ]
  : [
      { icon: 'far fa-clock', content: '周一到周五每日配送｜固定工作日安排，不用每天重复点餐' },
      { icon: 'fas fa-utensils', content: '每天 2 道菜 + 2 盒米饭｜覆盖当日晚餐和次日午餐' },
      { icon: 'fas fa-mug-hot', content: '含 1 份汤 / 饮品｜每日随餐搭配，更完整' },
      { icon: 'fas fa-truck-fast', content: '免费配送上门｜适合先体验一周' },
    ])

const features = computed(() => {
  const source = props.plan.features?.length ? props.plan.features : fallbackFeatures.value
  const publicSafeFeatures = source.filter((feature: any) => {
    const content = String(feature?.content || '')
    return !/(忌口|过敏|暂停|顺延|客服|特殊要求|特殊备注)/.test(content)
  })
  const cleanedSource = publicSafeFeatures.length ? publicSafeFeatures : fallbackFeatures.value
  return cleanedSource.map((feature: any, idx: number) => {
    const { title, note } = splitFeatureContent(feature.content, idx)
    return { ...feature, title, note }
  })
})

function featureIcon(icon: string) {
  if (!icon?.includes('fa-')) return ''
  return icon.includes(' ') ? icon : `fas ${icon}`
}

function featureTone(idx: number | string) {
  return `feature-tone-${(Number(idx) % 6) + 1}`
}

function splitFeatureContent(content: string, idx: number) {
  const raw = String(content || '').trim()
  const parts = raw.split(/[｜|\n]/).map((part) => part.trim()).filter(Boolean)
  return {
    title: parts[0] || raw || '套餐包含',
    note: parts[1] || (idx === 0 ? '后台可编辑' : '套餐包含'),
  }
}

function money(value: number) {
  if (!Number.isFinite(value)) return '0'
  return value % 1 === 0 ? String(value) : value.toFixed(2).replace(/\.?0+$/, '')
}
</script>

<template>
  <article
    class="plan-card"
    :class="isMonth ? 'plan-month' : 'plan-basic'"
    role="button"
    tabindex="0"
    @click="emit('order')"
    @keydown.enter.prevent="emit('order')"
    @keydown.space.prevent="emit('order')"
  >
    <div class="plan-inner">
      <div class="plan-topline">
        <span class="plan-en-label">{{ props.plan.subtitle || (isMonth ? 'Premium' : 'Basic') }}</span>
        <div class="plan-top-badges">
          <span v-if="isMonth" class="plan-badge">推荐</span>
          <span class="plan-price-pill">${{ money(planPrice) }} / {{ isMonth ? '4 周' : '周' }}</span>
        </div>
      </div>

      <div class="plan-main">
        <div class="plan-title-row">
          <div class="plan-icon">
            <i :class="isMonth ? 'fas fa-crown' : 'far fa-calendar'"></i>
          </div>
          <div>
            <h3 class="plan-name">{{ props.plan.name }}</h3>
            <p class="plan-desc">{{ props.plan.description || (isMonth ? '连续四周，更省心，也更划算。' : '先试一周，适合第一次下单。') }}</p>
          </div>
        </div>

        <div class="price-box">
          <div class="plan-price">
            <span class="plan-price-currency">$</span>
            <span class="plan-price-amount">{{ money(planPrice) }}</span>
            <span class="plan-price-unit">/ {{ isMonth ? '4 周' : '周' }}</span>
          </div>
          <div class="price-meta">
            <span v-if="isMonth && savings && planOriginalPrice" class="original-price">${{ money(planOriginalPrice) }}</span>
            <span>约 ${{ money(planPerMealPrice || (planPrice / Math.max(mealCount, 1))) }} / 餐</span>
          </div>
          <div class="plan-chips">
            <span class="chip chip-blue">{{ totalDays }} 天配送</span>
            <span class="chip chip-green">共 {{ mealCount }} 餐</span>
            <span v-if="isMonth && savings" class="chip chip-gold">省 ${{ savings }}</span>
          </div>
        </div>
      </div>

      <div class="feature-grid">
        <div
          v-for="(feature, idx) in features"
          :key="feature.id || idx"
          class="feature-item"
          :class="featureTone(idx)"
        >
          <span>
            <i v-if="featureIcon(feature.icon)" :class="featureIcon(feature.icon)"></i>
            <b v-else>{{ feature.icon || '✓' }}</b>
          </span>
          <div><strong>{{ feature.title }}</strong><small>{{ feature.note }}</small></div>
        </div>
      </div>

      <span class="plan-cta">{{ isMonth ? '预约四周计划' : '预约周计划' }} · ${{ money(planPrice) }} <i class="fas fa-arrow-right"></i></span>
    </div>
  </article>
</template>

<style scoped>
.plan-card {
  position: relative;
  display: flex;
  background: rgba(255,255,255,0.9);
  border-radius: 24px;
  padding: 24px;
  box-shadow: var(--shadow-sm);
  border: 1px solid rgba(224,224,224,0.92);
  overflow: hidden;
  cursor: pointer;
  transition: transform var(--motion) var(--ease-out), box-shadow var(--motion), border-color var(--motion-fast), background var(--motion-fast);
  text-decoration: none;
  color: var(--text);
  will-change: transform;
  backdrop-filter: blur(18px);
  -webkit-backdrop-filter: blur(18px);
}
.plan-card::before {
  content: '';
  position: absolute;
  inset: 0;
  opacity: .68;
  pointer-events: none;
}
.plan-card::after {
  content: '';
  position: absolute;
  inset: 1px;
  border-radius: 23px;
  background: linear-gradient(180deg, rgba(255,255,255,0.82), transparent 38%);
  mask-image: linear-gradient(135deg, #000 0%, transparent 44%);
  opacity: .5;
  pointer-events: none;
}
.plan-card:hover {
  transform: translateY(-4px);
  box-shadow: var(--shadow-lg);
  border-color: rgba(0, 113, 227, 0.28);
}
.plan-card:focus-visible {
  outline: none;
  border-color: var(--plan-color, var(--brand));
  box-shadow: 0 0 0 4px rgba(0, 113, 227, 0.18), var(--shadow-lg);
}
.plan-card:active { transform: translateY(-1px) scale(0.992); }

.plan-basic {
  --plan-color: var(--c-plan-basic);
}
.plan-basic::before {
  background:
    radial-gradient(circle at 0% 0%, rgba(0,102,204,0.10), transparent 34%),
    linear-gradient(135deg, rgba(238,246,255,0.72), rgba(255,255,255,0.32) 54%, rgba(245,245,247,0.58));
}
.plan-month {
  --plan-color: #111827;
}
.plan-month::before {
  background:
    radial-gradient(circle at 4% 0%, rgba(184,135,45,0.10), transparent 34%),
    linear-gradient(135deg, rgba(255,248,231,0.66), rgba(255,255,255,0.34) 54%, rgba(245,245,247,0.62));
}
.plan-inner {
  position: relative;
  z-index: 1;
  width: 100%;
  display: flex;
  flex-direction: column;
}

.plan-topline {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 18px;
}

.plan-en-label {
  display: inline-flex;
  align-items: center;
  height: 34px;
  padding: 0 13px;
  font-size: 12px;
  font-weight: 680;
  letter-spacing: .08em;
  background: var(--c-plan-basic-bg);
  color: var(--c-plan-basic-dark);
  border: 1px solid rgba(37,99,235,0.16);
  border-radius: var(--r-full);
  text-transform: uppercase;
}
.plan-month .plan-en-label {
  background: #fff8e7;
  color: #b8872d;
  border-color: #f3ddb0;
}
.plan-badge {
  display: inline-flex;
  align-items: center;
  height: 34px;
  padding: 0 13px;
  border-radius: var(--r-full);
  background: #f4f1ff;
  border: 1px solid #e2dcff;
  color: #7c5cff;
  font-size: 13px;
  font-weight: 640;
}
.plan-top-badges {
  display: inline-flex;
  align-items: center;
  justify-content: flex-end;
  gap: 8px;
  flex-wrap: wrap;
}
.plan-price-pill {
  display: inline-flex;
  align-items: center;
  min-height: 34px;
  padding: 0 13px;
  border-radius: var(--r-full);
  background: rgba(255, 255, 255, 0.82);
  border: 1px solid rgba(37, 99, 235, 0.16);
  color: var(--plan-color, var(--brand));
  font-size: 13px;
  font-weight: 680;
  box-shadow: 0 8px 18px rgba(15,23,42,0.04);
}
.plan-main {
  display: grid;
  gap: 18px;
}
.plan-title-row {
  display: grid;
  grid-template-columns: 54px 1fr;
  gap: 14px;
  align-items: center;
}
.plan-icon {
  width: 54px;
  height: 54px;
  border-radius: 18px;
  display: grid;
  place-items: center;
  font-size: 22px;
  box-shadow: var(--shadow-sm);
  color: var(--c-plan-basic);
  background: linear-gradient(180deg,#f4f9ff,#eaf4ff);
  border: 1px solid rgba(0, 113, 227,0.18);
}
.plan-month .plan-icon {
  color: #b8872d;
  background: linear-gradient(180deg,#fffaf0,#fff2d2);
  border-color: #f3ddb0;
}
.plan-name {
  font-size: 30px;
  line-height: 1.12;
  font-weight: 680;
  margin: 0;
  letter-spacing: 0;
}
.plan-desc {
  font-size: 15px;
  line-height: 1.45;
  color: var(--text-secondary);
  margin: 5px 0 0;
  font-weight: 450;
}
.price-box {
  display: grid;
  gap: 12px;
  background: rgba(255,255,255,0.72);
  border: 1px solid rgba(228,231,238,0.86);
  border-radius: 22px;
  padding: 18px;
  box-shadow: inset 0 1px 0 rgba(255,255,255,0.78), 0 12px 28px rgba(15,23,42,0.04);
}
.plan-price {
  display: flex;
  align-items: flex-end;
  gap: 6px;
  flex-wrap: wrap;
}
.plan-price-amount {
  font-size: 72px;
  font-weight: 680;
  letter-spacing: 0;
  line-height: .9;
  color: var(--plan-color);
}
.plan-price-currency {
  font-size: 27px;
  line-height: 1;
  font-weight: 680;
  margin-right: -2px;
  color: var(--plan-color);
  transform: translateY(-8px);
}
.plan-price-unit {
  padding-bottom: 7px;
  font-size: 17px;
  color: var(--text-secondary);
  font-weight: 600;
}
.price-meta {
  display: flex;
  align-items: center;
  gap: 8px;
  color: var(--text-secondary);
  font-size: 13px;
  font-weight: 600;
}
.original-price {
  color: var(--text-tertiary);
  text-decoration: line-through;
  text-decoration-thickness: 1.5px;
}
.plan-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 9px;
}
.chip {
  display: inline-flex;
  align-items: center;
  min-height: 34px;
  padding: 8px 12px;
  border-radius: var(--r-full);
  font-size: 14px;
  font-weight: 660;
}
.chip-blue { background: #eef6ff; border: 1px solid #d7e8ff; color: #185ecb; }
.chip-green { background: #ecfdf5; border: 1px solid #ccefdc; color: #16a06b; }
.chip-gold { background: #fff8e7; border: 1px solid #f3ddb0; color: #b8872d; }

.feature-grid {
  display: grid;
  grid-template-columns: 1fr;
  gap: 10px;
  margin: 18px 0 20px;
  flex: 1;
  align-content: start;
}
.feature-item {
  display: grid;
  grid-template-columns: 36px 1fr;
  gap: 11px;
  align-items: center;
  min-height: 58px;
  padding: 11px 12px;
  border-radius: 18px;
  background: rgba(255,255,255,0.74);
  border: 1px solid rgba(228,231,238,0.82);
  box-shadow: 0 8px 18px rgba(15,23,42,0.035);
  transition: transform 220ms var(--ease-spring), border-color 200ms var(--ease-out), background 200ms var(--ease-out);
}
.plan-card:hover .feature-item {
  background: rgba(255,255,255,0.88);
}
.feature-item:hover {
  transform: translateX(2px);
  border-color: rgba(0, 113, 227,0.18);
}
.feature-item > span {
  width: 36px;
  height: 36px;
  display: grid;
  place-items: center;
  border-radius: 13px;
}
.feature-item strong {
  display: block;
  font-size: 15px;
  line-height: 1.25;
  font-weight: 660;
}
.feature-item small {
  display: block;
  margin-top: 2px;
  color: var(--text-secondary);
  font-size: 13px;
  line-height: 1.3;
  font-weight: 650;
}
.feature-item b {
  font-size: 15px;
  line-height: 1;
}
.feature-tone-1 > span { background: #eef6ff; color: var(--brand); }
.feature-tone-2 > span { background: #fff4e8; color: #f0832e; }
.feature-tone-3 > span { background: #ecfdf5; color: #16a06b; }
.feature-tone-4 > span { background: #f4f1ff; color: #7c5cff; }
.feature-tone-5 > span { background: #fff8e7; color: #b8872d; }
.feature-tone-6 > span { background: #fff1f5; color: #ef5d7a; }

.plan-month .plan-price-amount,
.plan-month .plan-price-currency {
  color: #172033;
}
.plan-cta {
  display: flex; align-items: center; justify-content: center;
  gap: 8px;
  width: 100%;
  min-height: 56px;
  margin-top: auto;
  padding: 15px 18px;
  background: var(--grad-brand);
  color: #fff;
  border-radius: var(--r-full);
  font-size: 17px;
  font-weight: 600;
  letter-spacing: 0.01em;
  box-shadow: var(--shadow-brand-sm);
  transition: transform var(--motion-fast) var(--ease-spring), box-shadow var(--motion) var(--ease-out), filter var(--motion-fast);
  will-change: transform;
}
.plan-month .plan-cta {
  background: linear-gradient(135deg,#2b2f3a,#14161c);
  box-shadow: 0 8px 22px rgba(16, 24, 40, 0.22);
}
.plan-card:hover .plan-cta { transform: translateY(-1px); box-shadow: var(--shadow-brand); filter: saturate(1.05); }
.plan-month:hover .plan-cta { box-shadow: 0 12px 30px rgba(16, 24, 40, 0.26); filter: none; }

@media (max-width: 520px) {
  .plan-card { padding: 16px; border-radius: 22px; }
  .plan-topline { margin-bottom: 12px; }
  .plan-top-badges { gap: 6px; }
  .plan-price-pill,
  .plan-badge,
  .plan-en-label {
    min-height: 30px;
    height: 30px;
    padding: 0 10px;
    font-size: 11.5px;
  }
  .plan-main { gap: 13px; }
  .plan-title-row {
    grid-template-columns: 42px 1fr;
    gap: 10px;
  }
  .plan-icon {
    width: 42px;
    height: 42px;
    border-radius: 14px;
    font-size: 18px;
  }
  .plan-name { font-size: 25px; }
  .plan-desc {
    font-size: 13px;
    line-height: 1.36;
  }
  .price-box {
    gap: 9px;
    padding: 13px;
    border-radius: 17px;
  }
  .plan-price-amount { font-size: 52px; }
  .plan-price-currency { font-size: 21px; }
  .plan-price-unit { font-size: 14px; padding-bottom: 5px; }
  .price-meta { font-size: 12px; }
  .plan-chips { gap: 6px; }
  .chip {
    min-height: 28px;
    padding: 5px 9px;
    font-size: 12px;
  }
  .feature-grid {
    gap: 7px;
    margin: 12px 0 14px;
  }
  .feature-item {
    min-height: 47px;
    padding: 8px 10px;
    border-radius: 15px;
  }
  .feature-item { grid-template-columns: 31px 1fr; gap: 9px; }
  .feature-item > span { width: 31px; height: 31px; border-radius: 12px; }
  .feature-item strong { font-size: 13.5px; }
  .feature-item small { font-size: 11.5px; }
  .plan-cta {
    min-height: 50px;
    font-size: 16px;
  }
}

@media (max-width: 380px) {
  .plan-card { padding: 16px; }
  .plan-name { font-size: 24px; }
  .plan-price-amount { font-size: 54px; }
}
</style>

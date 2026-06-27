<script setup lang="ts">
import { ref, computed, nextTick, watch } from 'vue'
import { useContentStore } from '@/stores/content'
import { animateSoftList } from '@/composables/useGsapMotion'

const contentStore = useContentStore()
const postcode = ref('')
const resultType = ref<'ok' | 'no' | ''>('')
const selectedArea = ref<any>(null)
const resultKey = ref(0)
const deliveryCardRef = ref<HTMLElement | null>(null)

const c = computed(() => contentStore.content)
const openAreas = computed(() => contentStore.areas.filter((a: any) => a.status === 'open'))

function checkPostcode() {
  const code = postcode.value.trim()
  if (!code) { resultType.value = ''; selectedArea.value = null; return }
  const found = contentStore.areas.find((a: any) => String(a.postcode || '') === code && a.status === 'open')
  selectedArea.value = found || null
  resultType.value = found ? 'ok' : 'no'
  resultKey.value += 1
}

function selectArea(area: any) {
  postcode.value = String(area.postcode || '').trim()
  selectedArea.value = area
  resultType.value = 'ok'
  resultKey.value += 1
}

watch(resultKey, async () => {
  await nextTick()
  animateSoftList(deliveryCardRef.value, '.suburb-result', 2)
})
</script>

<template>
  <section class="section" id="delivery">
    <div class="container">
      <div class="delivery-head">
        <span class="section-eyebrow delivery-eyebrow"><i class="fas fa-truck-fast"></i> 配送范围</span>
        <h2 class="section-title">{{ c.delivery_title || '送到你家' }}<span>{{ c.delivery_title_accent || '门口。' }}</span></h2>
        <p class="section-sub">{{ c.delivery_subtitle || '悉尼西区工作日免费配送，每天 18:00 前送到家门口。' }}</p>
      </div>

      <div ref="deliveryCardRef" class="delivery-card reveal">
        <div class="suburb-check">
          <input
            v-model="postcode"
            type="text"
            placeholder="Postcode 例如 2145"
            maxlength="4"
            inputmode="numeric"
            @keyup.enter="checkPostcode"
          />
          <button @click="checkPostcode">检查</button>
        </div>

        <div v-if="resultType === 'ok'" :key="`ok-${resultKey}`" class="suburb-result ok">
          <i class="fas fa-check-circle"></i>
          <span>
            可以配送！{{ selectedArea?.suburb || '该区域' }}<b v-if="selectedArea?.postcode"> {{ selectedArea.postcode }}</b> 已开通饭师傅配送服务。
          </span>
        </div>
        <div v-if="resultType === 'no'" :key="`no-${resultKey}`" class="suburb-result no">
          <i class="fas fa-times-circle"></i> 暂不在配送范围内，可选择已开通区域再预约。
        </div>

        <div class="area-list-wrap">
          <div class="area-list-label">已覆盖悉尼西区主要区域：</div>
          <div class="suburbs-list">
            <button
              v-for="a in openAreas"
              :key="a.id"
              class="suburb-pill"
              :class="{ active: selectedArea?.id === a.id }"
              @click="selectArea(a)"
            >
              {{ a.suburb }} <b v-if="a.postcode">{{ a.postcode }}</b>
            </button>
          </div>
        </div>
      </div>

      <div class="delivery-points">
        <div class="point-time"><i class="far fa-clock"></i><strong>18:00 前</strong><span>当天送到家</span></div>
        <div class="point-free"><i class="fas fa-truck"></i><strong>免费配送</strong><span>零额外收费</span></div>
        <div class="point-area">
          <span class="point-symbol map-symbol" aria-hidden="true">
            <span class="map-path path-a"></span>
            <span class="map-path path-b"></span>
            <span class="map-pin"></span>
          </span>
          <strong>范围可查</strong><span>输入邮编确认</span>
        </div>
        <div class="point-week">
          <i class="far fa-calendar-days"></i>
          <strong>周一到周五</strong><span>工作日每天</span>
        </div>
      </div>
    </div>
  </section>
</template>

<style scoped>
.delivery-eyebrow { color: var(--c-delivery); }
.delivery-head {
  text-align: center;
  max-width: 860px;
  margin: 0 auto 60px;
}
.delivery-head .section-eyebrow { justify-content: center; color: var(--brand); }
.delivery-head .section-title span { color: var(--brand); }
.delivery-head .section-sub { margin-left: auto; margin-right: auto; }

.delivery-card {
  background: #fff;
  border-radius: 34px;
  padding: 44px 42px;
  border: 1px solid var(--line);
  box-shadow: var(--shadow-sm);
  max-width: 960px;
  margin: 0 auto 34px;
}
.suburb-check {
  display: flex; flex-wrap: wrap; gap: 14px;
}
.suburb-check input {
  flex: 1;
  min-width: 200px;
  padding: 22px 26px;
  border: 2px solid var(--gray-300);
  border-radius: 22px;
  background: #fff;
  font-size: 24px;
  font-weight: 680;
  transition: border-color var(--motion-fast), box-shadow var(--motion-fast);
}
.suburb-check input:focus {
  outline: none;
  border-color: var(--c-delivery);
  box-shadow: 0 0 0 3px rgba(124, 58, 237, 0.10);
}
.suburb-check button {
  padding: 20px 34px;
  background: var(--brand);
  color: #fff;
  border-radius: 22px;
  font-weight: 680;
  font-size: 22px;
  transition: transform var(--motion-fast), box-shadow var(--motion-fast);
  border: none; cursor: pointer;
  will-change: transform;
}
.suburb-check button:hover { transform: translateY(-1px); box-shadow: var(--shadow-sm); }
.suburb-check button:active { transform: translateY(0) scale(0.98); }

.suburb-result {
  margin-top: 14px;
  padding: 16px 20px;
  border-radius: 18px;
  font-size: 18px;
  font-weight: 680;
  display: flex; align-items: center; gap: 8px;
  animation: deliveryResultIn 760ms cubic-bezier(.22,1,.36,1) both;
  will-change: transform, opacity;
}
.suburb-result b {
  color: inherit;
}
.suburb-result.ok {
  background:
    radial-gradient(circle at 12% 0%, rgba(52, 199, 89, 0.14), transparent 34%),
    linear-gradient(135deg, rgba(255,255,255,0.96), rgba(242,251,245,0.94) 46%, rgba(238,248,242,0.84));
  color: #248a3d;
  border: 1px solid rgba(52, 199, 89, 0.20);
  box-shadow:
    0 18px 44px rgba(36, 138, 61, 0.06),
    inset 0 1px 0 rgba(255,255,255,0.82);
}
.suburb-result.ok i {
  color: #34c759;
  filter: drop-shadow(0 6px 12px rgba(52,199,89,0.18));
}
.suburb-result.no { background: var(--c-cutoff-bg); color: #A02018; border: 1px solid rgba(239, 68, 68, 0.14); }

@keyframes deliveryResultIn {
  from {
    opacity: 0;
    transform: translateY(10px) scale(0.985);
    filter: blur(5px);
  }
  to {
    opacity: 1;
    transform: translateY(0) scale(1);
    filter: blur(0);
  }
}

.area-list-wrap {
  margin-top: 24px;
}
.area-list-label {
  font-size: 13px;
  color: var(--text-secondary);
  margin-bottom: 10px;
  font-weight: 620;
}
.suburbs-list {
  display: flex; flex-wrap: wrap; gap: 6px;
}
.suburb-pill {
  padding: 8px 14px;
  background: #fff;
  border: 1px solid var(--gray-200);
  border-radius: var(--r-full);
  font-size: 15px;
  font-weight: 640;
  color: var(--text-secondary);
  transition:
    transform 420ms cubic-bezier(.22,1,.36,1),
    border-color 420ms cubic-bezier(.22,1,.36,1),
    color 420ms cubic-bezier(.22,1,.36,1),
    background 420ms cubic-bezier(.22,1,.36,1),
    box-shadow 420ms cubic-bezier(.22,1,.36,1);
}
.suburb-pill:hover,
.suburb-pill.active {
  transform: translateY(-1px);
  color: #248a3d;
  background:
    radial-gradient(circle at 12% 0%, rgba(52,199,89,0.12), transparent 36%),
    linear-gradient(135deg, rgba(255,255,255,0.96), rgba(242,251,245,0.94));
  border-color: rgba(52, 199, 89, 0.24);
  box-shadow: 0 8px 18px rgba(52, 199, 89, 0.08);
}
.suburb-pill:active { transform: translateY(0) scale(0.96); }
.suburb-pill b {
  margin-left: 4px;
  color: currentColor;
}

.delivery-points {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 18px;
}
.delivery-points div {
  --point-accent: var(--brand);
  --point-tint: var(--brand-tint);
  background:
    linear-gradient(180deg, rgba(255,255,255,0.94), color-mix(in srgb, var(--point-tint) 52%, #fff));
  border: 1px solid color-mix(in srgb, var(--point-accent) 14%, var(--line));
  border-radius: 24px;
  padding: 34px 24px;
  text-align: center;
  box-shadow: var(--shadow-xs);
  transition: transform var(--motion-fast) var(--ease-out), box-shadow var(--motion-fast), border-color var(--motion-fast);
  will-change: transform;
}
.delivery-points div:hover {
  transform: translateY(-2px);
  border-color: color-mix(in srgb, var(--point-accent) 22%, var(--line));
  box-shadow: var(--shadow-sm);
}
.delivery-points div:active { transform: translateY(0) scale(0.99); }
.delivery-points i,
.point-symbol {
  width: 56px;
  height: 56px;
  display: inline-grid;
  place-items: center;
  border-radius: 18px;
  font-size: 25px;
  margin-bottom: 18px;
  background: var(--point-tint);
  color: var(--point-accent);
  box-shadow: inset 0 0 0 1px color-mix(in srgb, var(--point-accent) 10%, transparent);
}
.point-symbol {
  position: relative;
  overflow: hidden;
  vertical-align: top;
}
.point-symbol,
.point-symbol span {
  margin-top: 0;
  color: inherit;
  font-size: inherit;
  font-weight: inherit;
}
.map-symbol {
  background:
    linear-gradient(135deg, rgba(255,255,255,0.78), transparent 44%),
    linear-gradient(145deg, #eaf5ff 0%, #f6fbff 46%, #eafaf1 100%);
  color: #ff3b30;
}
.map-symbol::before,
.map-symbol::after {
  content: '';
  position: absolute;
  border-radius: 999px;
  opacity: 0.92;
}
.map-symbol::before {
  width: 58px;
  height: 16px;
  left: -12px;
  top: 31px;
  background: rgba(52, 199, 89, 0.14);
  transform: rotate(-24deg);
}
.map-symbol::after {
  width: 54px;
  height: 14px;
  right: -13px;
  top: 13px;
  background: rgba(10, 132, 255, 0.14);
  transform: rotate(-22deg);
}
.map-path {
  position: absolute;
  width: 42px;
  height: 2px;
  border-radius: 999px;
  background: rgba(10, 132, 255, 0.58);
}
.path-a {
  left: 7px;
  top: 35px;
  transform: rotate(-23deg);
}
.path-b {
  right: 6px;
  top: 20px;
  width: 30px;
  background: rgba(52, 199, 89, 0.34);
  transform: rotate(-23deg);
}
.map-pin {
  position: relative;
  z-index: 2;
  width: 22px;
  height: 22px;
  margin-top: -5px;
  border-radius: 50% 50% 50% 4px;
  background: linear-gradient(180deg, #ff6158, #ff3b30);
  transform: rotate(-45deg);
  box-shadow: 0 8px 18px rgba(255, 59, 48, 0.26);
}
.map-pin::after {
  content: '';
  position: absolute;
  width: 8px;
  height: 8px;
  left: 7px;
  top: 7px;
  border-radius: 50%;
  background: #fff;
}
.delivery-points .point-time { --point-accent: #0a84ff; --point-tint: #eef6ff; }
.delivery-points .point-free { --point-accent: #34c759; --point-tint: #f2fbf5; }
.delivery-points .point-area { --point-accent: #ff3b30; --point-tint: #fff1f0; }
.delivery-points .point-week { --point-accent: #5e5ce6; --point-tint: #f3f2ff; }
.delivery-points strong {
  display: block;
  font-size: 23px;
  font-weight: 680;
  color: var(--text);
}
.delivery-points > div > span:not(.point-symbol) {
  display: block;
  margin-top: 8px;
  font-size: 17px;
  font-weight: 620;
  color: var(--text-secondary);
}

@media (max-width: 760px) {
  .delivery-points { grid-template-columns: repeat(2, 1fr); }
}

@media (max-width: 520px) {
  #delivery.section {
    padding-top: 56px;
    padding-bottom: 56px;
  }
  .delivery-head { margin-bottom: 20px; }
  .delivery-head .section-sub {
    margin-bottom: 0;
  }
  .delivery-card {
    padding: 16px;
    border-radius: 20px;
    margin-bottom: 16px;
  }
  .suburb-check {
    display: grid;
    grid-template-columns: minmax(0, 1fr) 78px;
    gap: 8px;
    align-items: stretch;
  }
  .suburb-check input {
    min-width: 0;
    width: 100%;
    padding: 13px 14px;
    border-width: 1px;
    border-radius: 16px;
    font-size: 16px;
  }
  .suburb-check button {
    width: auto;
    padding: 0 14px;
    border-radius: 16px;
    font-size: 15px;
  }
  .suburb-result {
    margin-top: 10px;
    padding: 11px 12px;
    border-radius: 16px;
    font-size: 14px;
    line-height: 1.45;
    align-items: flex-start;
  }
  .area-list-wrap {
    margin-top: 14px;
  }
  .area-list-label {
    margin-bottom: 8px;
    font-size: 12px;
  }
  .suburbs-list {
    gap: 6px;
    max-height: none;
    overflow: visible;
    padding-right: 0;
  }
  .suburb-pill {
    padding: 6px 9px;
    font-size: 12px;
  }
  .delivery-points { grid-template-columns: repeat(2, 1fr); gap: 10px; }
  .delivery-points div {
    padding: 16px 10px;
    border-radius: 18px;
  }
  .delivery-points i,
  .point-symbol {
    width: 46px;
    height: 46px;
    border-radius: 15px;
    font-size: 22px;
    margin-bottom: 10px;
  }
  .delivery-points strong { font-size: 16px; }
  .delivery-points span {
    font-size: 12px;
    margin-top: 4px;
  }
}
</style>

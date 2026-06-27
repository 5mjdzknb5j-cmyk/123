<script setup lang="ts">
import { computed } from 'vue'
import { useContentStore } from '@/stores/content'

const contentStore = useContentStore()
const c = computed(() => contentStore.content)

const items = computed(() => [
  {
    cls: 'v-kitchen',
    icon: 'fas fa-store',
    title: '商业厨房',
    desc: c.value['why_us_kitchen'] || '持证经营的专业商业厨房，干净、规范，不是家庭厨房或共享厨房。',
    tag: 'PROFESSIONAL KITCHEN',
  },
  {
    cls: 'v-fss',
    icon: 'fas fa-shield-halved',
    title: 'FSS 食品安全证书',
    desc: c.value['why_us_fss'] || '厨房与负责人持有澳洲 FSS（Food Safety Supervisor）认证，符合 NSW 食品安全标准。',
    tag: 'NSW CERTIFIED',
  },
  {
    cls: 'v-health',
    icon: 'fas fa-leaf',
    title: '低油低盐',
    desc: c.value['why_us_healthy'] || '专为长期吃打造：少油少盐，注重食材本味，吃得舒服、不会腻。',
    tag: 'HEALTHY',
  },
  {
    cls: 'v-extra',
    icon: 'fas fa-mug-hot',
    title: '每天送汤或饮品',
    desc: '菜之外，每天额外送一份当天搭配的汤或饮品（如紫菜蛋花汤、酸梅汤等）。',
    tag: 'DAILY BONUS',
  },
  {
    cls: 'v-cutoff',
    icon: 'fas fa-clock',
    title: '每周日 22:00 截单',
    desc: '下周餐预约请在每周日晚上 10 点前完成下单，厨房提前采购，保证新鲜。',
    tag: 'SUN 10PM CUT-OFF',
  },
  {
    cls: 'v-delivery',
    icon: 'fas fa-truck-fast',
    title: '免费送上门',
    desc: '覆盖悉尼西区主要华人区域，周一到周五配送，每天 18:00 前送达，免运费。',
    tag: 'FREE DELIVERY',
  },
])
</script>

<template>
  <section class="section">
    <div class="container">
      <div class="section-center">
        <span class="section-eyebrow"><i class="fas fa-award"></i> 为什么选我们</span>
        <h2 class="section-title">每一餐，都<span>认真对待。</span></h2>
        <p class="section-sub">不是预制菜，不是外卖，不是凑合。是有人每天早上为你下厨。</p>
      </div>

      <div class="values-grid">
        <div v-for="item in items" :key="item.cls" class="value-card reveal" :class="item.cls">
          <div class="value-icon"><i :class="item.icon"></i></div>
          <h3>{{ item.title }}</h3>
          <p>{{ item.desc }}</p>
          <span class="value-tag">{{ item.tag }}</span>
        </div>
      </div>
    </div>
  </section>
</template>

<style scoped>
.values-grid {
  display: grid;
  grid-template-columns: 1fr;
  gap: 18px;
}
@media (min-width: 600px) { .values-grid { grid-template-columns: 1fr 1fr; } }
@media (min-width: 900px) { .values-grid { grid-template-columns: repeat(3, 1fr); } }

.section-center {
  text-align: center;
  max-width: 840px;
  margin: 0 auto 64px;
}
.section-center .section-eyebrow { justify-content: center; }
.section-center .section-title span { color: var(--brand); }
.section-center .section-sub { margin-left: auto; margin-right: auto; }

.value-card {
  position: relative;
  background: #fff;
  border-radius: 34px;
  padding: 44px 36px;
  box-shadow: var(--shadow-xs);
  border: 1px solid var(--line);
  overflow: hidden;
  transition: transform var(--motion) var(--ease-out), box-shadow var(--motion), border-color var(--motion);
}
.value-card:hover { transform: translateY(-4px); box-shadow: var(--shadow-md); border-color: rgba(0, 113, 227,0.18); }
.value-icon {
  width: 72px; height: 72px;
  border-radius: 22px;
  display: flex; align-items: center; justify-content: center;
  font-size: 30px;
  margin-bottom: 30px;
  box-shadow: 0 10px 24px rgba(11,15,25,0.06);
}
.value-card h3 {
  font-size: 30px;
  font-weight: 680;
  margin: 0 0 16px;
  letter-spacing: 0;
  line-height: 1.12;
}
.value-card p {
  font-size: 21px;
  line-height: 1.55;
  font-weight: 640;
  color: var(--text-secondary);
  margin: 0;
}
.value-tag {
  display: inline-block;
  font-size: 12px;
  font-weight: 680;
  padding: 6px 12px;
  border-radius: var(--r-full);
  margin-top: 22px;
}

.v-kitchen .value-icon { background: var(--c-kitchen-bg); color: var(--c-kitchen); }
.v-kitchen .value-tag { background: var(--c-kitchen-bg); color: #1E7A35; }

.v-fss .value-icon { background: var(--c-fss-bg); color: var(--c-fss); }
.v-fss .value-tag { background: var(--c-fss-bg); color: var(--c-fss); }

.v-health .value-icon { background: var(--c-health-bg); color: var(--c-health); }
.v-health .value-tag { background: var(--c-health-bg); color: #8A4800; }

.v-extra .value-icon { background: var(--c-warm-bg); color: var(--c-warm); }
.v-extra .value-tag { background: var(--c-warm-bg); color: var(--c-warm); }

.v-cutoff .value-icon { background: var(--c-cutoff-bg); color: var(--c-cutoff); }
.v-cutoff .value-tag { background: var(--c-cutoff-bg); color: #A02018; }

.v-delivery .value-icon { background: var(--c-delivery-bg); color: var(--c-delivery); }
.v-delivery .value-tag { background: var(--c-delivery-bg); color: #0a5fc2; }

@media (max-width: 520px) {
  .section-center { margin-bottom: 54px; }
  .value-card { padding: 36px 28px; border-radius: 26px; min-height: 260px; }
  .value-icon { width: 64px; height: 64px; font-size: 27px; }
  .value-card h3 { font-size: 28px; }
  .value-card p { font-size: 20px; }
}
</style>

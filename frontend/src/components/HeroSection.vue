<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref } from 'vue'
import { gsap } from 'gsap'
import { useContentStore } from '@/stores/content'
import { shouldReduceMotion, smoothScrollToTarget } from '@/composables/useGsapMotion'

const contentStore = useContentStore()
const c = computed(() => contentStore.content)
const heroRef = ref<HTMLElement | null>(null)
let heroCtx: gsap.Context | null = null

const heroTitleText = computed(() => c.value.hero_title || '好好吃饭，营养省心。')
const heroTitleParts = computed(() => splitHeroTitle(heroTitleText.value))
const heroSubtitleText = computed(() =>
  c.value.hero_subtitle || '家常口味，不踩雷。精选中式家常菜，菜单每周轮换，少油少盐，铝箔保温袋送到家。',
)
const subtitleParts = computed(() => highlightSubtitle(heroSubtitleText.value))

function scrollToPlans() {
  smoothScrollToTarget('plans')
}

function scrollToMenu() {
  smoothScrollToTarget('menu')
}

onMounted(() => {
  const root = heroRef.value
  if (!root || shouldReduceMotion()) return
  const items = root.querySelectorAll<HTMLElement>('.hero-eyebrow, .title-line, .hero-subtitle, .hero-cta-row > button')
  if (!items.length) return
  const compact = window.innerWidth <= 520 || window.matchMedia?.('(pointer: coarse)').matches
  heroCtx = gsap.context(() => {
    gsap.killTweensOf(items)
    gsap.fromTo(
      items,
      {
        autoAlpha: 0,
        y: compact ? 14 : 22,
        scale: compact ? 0.992 : 0.986,
        force3D: true,
        willChange: 'transform, opacity',
      },
      {
        autoAlpha: 1,
        y: 0,
        scale: 1,
        duration: compact ? 0.52 : 0.68,
        stagger: compact ? 0.052 : 0.064,
        ease: 'power3.out',
        clearProps: 'transform,opacity,visibility,willChange',
      },
    )
  }, root)
})

onUnmounted(() => {
  heroCtx?.revert()
  heroCtx = null
})

function splitHeroTitle(title: string) {
  const clean = String(title || '').trim()
  const commaIndex = clean.search(/[，,]/)
  if (commaIndex > 0 && commaIndex < clean.length - 1) {
    return [
      clean.slice(0, commaIndex + 1),
      clean.slice(commaIndex + 1),
    ]
  }
  const plain = clean.replace(/\s+/g, '')
  if (plain.length > 4 && plain.length <= 10) {
    return [plain.slice(0, 4), plain.slice(4)]
  }
  return [clean]
}

function highlightSubtitle(text: string) {
  const phrases = ['家常口味，不踩雷', '少油少盐', '铝箔保温袋送到家']
  const segments: { text: string; strong: boolean }[] = []
  let rest = text

  while (rest) {
    const found = phrases
      .map((phrase) => ({ phrase, index: rest.indexOf(phrase) }))
      .filter((item) => item.index >= 0)
      .sort((a, b) => a.index - b.index)[0]

    if (!found) {
      segments.push({ text: rest, strong: false })
      break
    }

    if (found.index > 0) {
      segments.push({ text: rest.slice(0, found.index), strong: false })
    }
    segments.push({ text: found.phrase, strong: true })
    rest = rest.slice(found.index + found.phrase.length)
  }

  return segments
}
</script>

<template>
  <section ref="heroRef" class="hero">
    <div class="hero-inner">
      <div class="hero-copy">
        <span class="hero-eyebrow">
          <span class="live-dot">
            <span class="live-dot-inner"></span>
          </span>
          <span>{{ c.hero_delivery_note || '悉尼西区 · 正在营业 · 每天 18:00 前送达' }}</span>
        </span>

        <h1 class="hero-title">
          <span
            v-for="(line, idx) in heroTitleParts"
            :key="idx"
            class="title-line"
            :class="{ 'title-accent': idx === heroTitleParts.length - 1 }"
          >{{ line }}</span>
        </h1>

        <p class="hero-subtitle">
          <template v-for="(part, idx) in subtitleParts" :key="idx">
            <strong v-if="part.strong">{{ part.text }}</strong>
            <span v-else>{{ part.text }}</span>
          </template>
        </p>

        <div class="hero-cta-row">
          <button class="btn-primary" @click="scrollToPlans">
            立即订阅 <i class="fas fa-arrow-right" style="font-size:16px;"></i>
          </button>
          <button class="btn-secondary" @click="scrollToMenu">
            查看下周菜单 <i class="far fa-calendar" style="font-size:16px;"></i>
          </button>
        </div>
      </div>
    </div>
  </section>
</template>

<style scoped>
.hero {
  position: relative;
  min-height: 100vh;
  min-height: 100svh;
  padding: var(--nav-h) 0 0;
  background:
    radial-gradient(120% 80% at 8% 0%, rgba(0, 113, 227, 0.10), transparent 46%),
    radial-gradient(90% 70% at 100% 6%, rgba(94, 92, 230, 0.06), transparent 50%),
    linear-gradient(180deg, #f6faff 0%, #ffffff 52%, #ffffff 100%);
  display: flex;
  align-items: center;
  border-bottom: 1px solid var(--line);
}
.hero-inner {
  max-width: 1120px;
  width: 100%;
  margin: 0 auto;
  padding: 88px 28px 72px;
  position: relative;
  z-index: 2;
}
.hero-copy {
  max-width: 760px;
}

.hero-eyebrow {
  display: inline-flex;
  align-items: center; gap: 8px;
  align-self: flex-start;
  padding: 9px 16px;
  background: rgba(255, 255, 255, 0.7);
  border: 1px solid rgba(0, 113, 227, 0.16);
  color: var(--brand);
  font-size: 14px;
  font-weight: 600;
  border-radius: var(--r-full);
  margin-bottom: 22px;
  letter-spacing: 0;
  backdrop-filter: saturate(180%) blur(12px);
  -webkit-backdrop-filter: saturate(180%) blur(12px);
  box-shadow: var(--shadow-xs);
}
.live-dot {
  display: inline-flex;
  position: relative;
  width: 8px; height: 8px;
  margin-left: 4px;
}
.live-dot::before {
  content: '';
  position: absolute; inset: 0;
  border-radius: 50%;
  background: var(--c-kitchen);
  animation: livePulse 2.4s var(--ease-out) infinite;
}
.live-dot-inner {
  position: relative;
  width: 8px; height: 8px;
  border-radius: 50%;
  background: var(--c-kitchen);
  box-shadow: 0 0 8px rgba(89,199,104,0.55);
}

.hero-title {
  font-size: 58px;
  line-height: 1.04;
  letter-spacing: -0.025em;
  font-weight: 680;
  margin: 0 0 24px;
  color: var(--text);
}
.title-line {
  display: block;
}
.title-accent {
  background: var(--grad-brand);
  -webkit-background-clip: text;
  background-clip: text;
  -webkit-text-fill-color: transparent;
  color: var(--brand);
}

.hero-subtitle {
  font-size: 22px;
  line-height: 1.62;
  color: var(--text-secondary);
  margin: 0 0 36px;
  font-weight: 420;
  max-width: 660px;
}
.hero-subtitle strong {
  color: var(--text);
  font-weight: 600;
  padding: 0 0.04em;
  background:
    linear-gradient(180deg, transparent 64%, rgba(0, 113, 227, 0.14) 0);
}

.hero-cta-row {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-bottom: 0;
  transform: translateZ(0);
}

@media (min-width: 820px) {
  .hero-title { font-size: 76px; }
}

@media (max-width: 520px) {
  .hero {
    min-height: 100svh;
    padding-top: var(--nav-h);
    align-items: stretch;
    overflow: hidden;
    background:
      radial-gradient(120% 60% at 4% 2%, rgba(0, 113, 227, 0.12), transparent 50%),
      radial-gradient(100% 50% at 100% 4%, rgba(94, 92, 230, 0.06), transparent 52%),
      linear-gradient(180deg, #f5faff 0%, #ffffff 56%, #ffffff 100%);
  }
  .hero-inner {
    min-height: calc(100svh - var(--nav-h));
    display: flex;
    align-items: flex-end;
    padding: clamp(22px, 8svh, 58px) 20px clamp(28px, 5.5svh, 46px);
  }
  .hero-copy {
    width: 100%;
    max-width: none;
  }
  .hero-title {
    font-size: clamp(42px, 11.4vw, 48px);
    line-height: 1.08;
    margin-bottom: 18px;
  }
  .hero-subtitle {
    font-size: 17px;
    line-height: 1.56;
    margin-bottom: 24px;
    font-weight: 420;
  }
  .hero-eyebrow {
    flex-wrap: wrap;
    font-size: 12.5px;
    line-height: 1.35;
    padding: 7px 13px;
    margin-bottom: 16px;
  }
  .hero-cta-row { gap: 9px; }
  .hero-cta-row .btn-primary,
  .hero-cta-row .btn-secondary {
    flex: 1 1 100%;
    min-width: 0;
    min-height: 54px;
  }
}

@media (max-width: 380px) {
  .hero-inner {
    padding-bottom: 24px;
  }
  .hero-title { font-size: 40px; }
  .hero-subtitle { font-size: 16px; }
}
</style>

import { nextTick, onMounted, onUnmounted, watch, type Ref } from 'vue'
import { gsap } from 'gsap'

gsap.config({ nullTargetWarn: false })
gsap.defaults({ ease: 'power3.out' })

let activeScrollTween: gsap.core.Tween | null = null
let activeScrollTarget: number | null = null

export function shouldReduceMotion() {
  return window.matchMedia?.('(prefers-reduced-motion: reduce)').matches
}

export function isLightMotionDevice() {
  return window.innerWidth <= 760 || window.matchMedia?.('(pointer: coarse)').matches
}

function motionPreset() {
  const compact = isLightMotionDevice()
  return {
    compact,
    y: compact ? 9 : 16,
    scale: compact ? 0.998 : 0.992,
    duration: compact ? 0.34 : 0.48,
    stagger: compact ? 0.018 : 0.032,
    limit: compact ? 12 : 40,
    ease: 'power3.out',
  }
}

export function smoothScrollToY(top: number, duration?: number) {
  const nextTop = Math.max(0, Math.round(Number(top) || 0))
  const current = window.scrollY || window.pageYOffset || 0
  const distance = Math.abs(nextTop - current)

  if (activeScrollTween && activeScrollTarget !== null && Math.abs(nextTop - activeScrollTarget) < 3) return

  activeScrollTween?.kill()
  activeScrollTween = null
  activeScrollTarget = null

  if (distance < 3) return
  if (shouldReduceMotion()) {
    window.scrollTo(0, nextTop)
    return
  }

  const compact = isLightMotionDevice()
  const proxy = { y: current }
  activeScrollTarget = nextTop
  activeScrollTween = gsap.to(proxy, {
    y: nextTop,
    duration: duration ?? Math.min(compact ? 0.48 : 0.64, Math.max(0.26, distance / (compact ? 2200 : 2500))),
    ease: 'power3.out',
    overwrite: true,
    onUpdate: () => window.scrollTo(0, proxy.y),
    onComplete: () => {
      activeScrollTween = null
      activeScrollTarget = null
    },
    onInterrupt: () => {
      activeScrollTween = null
      activeScrollTarget = null
    },
  })
}

export function resolveScrollTarget(idOrSelector: string) {
  const raw = String(idOrSelector || '').trim()
  const id = raw.replace(/^#/, '')
  if (!id) return null

  if (id === 'plans') {
    return (
      document.querySelector<HTMLElement>('[data-scroll-target="plans"]') ||
      document.querySelector<HTMLElement>('.plans-grid') ||
      document.getElementById('plans')
    )
  }

  return document.getElementById(id) || document.querySelector<HTMLElement>(raw.startsWith('#') ? raw : `#${id}`)
}

export function getScrollOffsetForTarget(idOrSelector = '') {
  const id = String(idOrSelector || '').replace(/^#/, '')
  const nav = document.querySelector<HTMLElement>('.nav')
  const navBottom = nav?.getBoundingClientRect().bottom
  const fallbackNav = document.querySelector<HTMLElement>('.nav-inner')
  const fallbackHeight = fallbackNav?.getBoundingClientRect().height || 58
  const base = navBottom && navBottom > 0 ? navBottom : fallbackHeight
  const gap = id === 'plans' ? (window.innerWidth < 820 ? 8 : 12) : (window.innerWidth < 820 ? 10 : 14)
  return Math.ceil(base + gap)
}

export function smoothScrollToTarget(idOrSelector: string, duration?: number) {
  requestAnimationFrame(() => {
    const target = resolveScrollTarget(idOrSelector)
    if (!target) return
    const offset = getScrollOffsetForTarget(idOrSelector)
    const top = Math.max(0, target.getBoundingClientRect().top + window.scrollY - offset)
    smoothScrollToY(top, duration)
  })
}

function visibleElements(root: HTMLElement, selector: string, limit = 28) {
  return Array.from(root.querySelectorAll<HTMLElement>(selector))
    .filter((el) => {
      const rect = el.getBoundingClientRect()
      return rect.width > 0 && rect.height > 0
    })
    .slice(0, limit)
}

function revealClass(elements: HTMLElement[]) {
  elements.forEach((el) => {
    if (el.classList.contains('reveal')) el.classList.add('visible')
  })
}

function clearMotion(elements: HTMLElement[]) {
  gsap.set(elements, { clearProps: 'transform,opacity,visibility,willChange' })
}

export function animateSoftList(root: HTMLElement | null, selector: string, limit = 40) {
  if (!root) return
  const preset = motionPreset()
  const items = visibleElements(root, selector, Math.min(limit, preset.limit))
  if (!items.length) return
  if (shouldReduceMotion()) {
    revealClass(items)
    clearMotion(items)
    return
  }
  gsap.killTweensOf(items)
  gsap.fromTo(
    items,
    { autoAlpha: 0, y: preset.y, scale: preset.scale, force3D: true, willChange: 'transform, opacity' },
    {
      autoAlpha: 1,
      y: 0,
      scale: 1,
      duration: preset.duration,
      stagger: preset.stagger,
      ease: preset.ease,
      overwrite: 'auto',
      onComplete: () => {
        revealClass(items)
        clearMotion(items)
      },
    },
  )
}

export function initGsapReveals(root: HTMLElement, selector = '.reveal') {
  const elements = visibleElements(root, selector, isLightMotionDevice() ? 60 : 160)
  if (!elements.length) return () => {}

  if (shouldReduceMotion()) {
    revealClass(elements)
    clearMotion(elements)
    return () => {}
  }

  const seen = new WeakSet<HTMLElement>()
  const observer = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => {
        const el = entry.target as HTMLElement
        if (!entry.isIntersecting || seen.has(el)) return
        seen.add(el)
        observer.unobserve(el)
        gsap.killTweensOf(el)
        gsap.fromTo(
          el,
          {
            autoAlpha: 0,
            y: isLightMotionDevice() ? 10 : 18,
            scale: isLightMotionDevice() ? 0.998 : 0.994,
            force3D: true,
            willChange: 'transform, opacity',
          },
          {
            autoAlpha: 1,
            y: 0,
            scale: 1,
            duration: isLightMotionDevice() ? 0.36 : 0.52,
            ease: 'power3.out',
            overwrite: 'auto',
            onStart: () => el.classList.add('visible'),
            onComplete: () => clearMotion([el]),
          },
        )
      })
    },
    { threshold: 0.08, rootMargin: '0px 0px -10% 0px' },
  )

  elements.forEach((el) => observer.observe(el))
  return () => observer.disconnect()
}

export function useAdminGsapMotion(rootRef: Ref<HTMLElement | null>) {
  let ctx: gsap.Context | null = null
  let observer: MutationObserver | null = null
  let observeTimer = 0
  const animated = new WeakSet<HTMLElement>()

  async function play() {
    await nextTick()
    const root = rootRef.value
    if (!root || shouldReduceMotion()) return

    ctx?.revert()
    ctx = null
    const compact = isLightMotionDevice()

    ctx = gsap.context(() => {
      const blocks = visibleElements(
        root,
        [
          '.page-head',
          '.ops-pill',
          '.stat-card',
          '.insight-card',
          '.kpi-card',
          '.week-scope-bar',
          '.filter-bar',
          '.batch-bar',
          '.toolbar-card',
          '.page-toolbar',
          '.el-card',
          '.el-table',
        ].join(','),
        compact ? 8 : 28,
      )
      const rows = compact ? [] : visibleElements(root, '.el-table__body-wrapper tbody tr', 16)

      gsap.killTweensOf([root, ...blocks, ...rows])
      gsap.set(root, { autoAlpha: 1, clearProps: 'transform,visibility' })
      gsap.set([...blocks, ...rows], { willChange: 'transform, opacity' })

      const tl = gsap.timeline({
        defaults: { ease: 'power3.out' },
        onComplete: () => {
          gsap.set([root, ...blocks, ...rows], { clearProps: 'willChange,transform,opacity,visibility' })
        },
      })

      if (blocks.length) {
        tl.fromTo(
          blocks,
          {
            autoAlpha: 0,
            y: compact ? 8 : 14,
            scale: compact ? 0.998 : 0.992,
          },
          {
            autoAlpha: 1,
            y: 0,
            scale: 1,
            duration: compact ? 0.3 : 0.42,
            stagger: compact ? 0.014 : 0.026,
          },
          0,
        )
      }

      if (rows.length) {
        tl.from(rows, {
          autoAlpha: 0,
          y: 8,
          duration: 0.26,
          stagger: 0.012,
        }, '-=0.28')
      }
    }, root)
  }

  function animateNewContent() {
    const root = rootRef.value
    if (!root || shouldReduceMotion() || isLightMotionDevice()) return
    const fresh = visibleElements(
      root,
      [
        '.stat-card',
        '.ops-pill',
        '.insight-card',
        '.kpi-card',
        '.el-card',
        '.el-table',
        '.toolbar-card',
        '.page-toolbar',
        '.el-table__body-wrapper tbody tr',
      ].join(','),
      36,
    ).filter((el) => !animated.has(el))

    if (!fresh.length) return
    fresh.forEach((el) => animated.add(el))
    gsap.fromTo(
      fresh,
      { autoAlpha: 0, y: 10, scale: 0.996 },
      {
        autoAlpha: 1,
        y: 0,
        scale: 1,
        duration: 0.34,
        stagger: 0.014,
        ease: 'power3.out',
        overwrite: 'auto',
        clearProps: 'transform,opacity,visibility',
      },
    )
  }

  onMounted(() => {
    if (shouldReduceMotion() || isLightMotionDevice()) return
    observer = new MutationObserver(() => {
      window.clearTimeout(observeTimer)
      observeTimer = window.setTimeout(animateNewContent, 70)
    })
    if (rootRef.value) {
      observer.observe(rootRef.value, { childList: true, subtree: true })
    }
  })

  onUnmounted(() => {
    observer?.disconnect()
    window.clearTimeout(observeTimer)
    ctx?.revert()
    observer = null
    ctx = null
  })

  return { play }
}

export function useAdminDialogMotion() {
  let observer: MutationObserver | null = null
  const animated = new WeakSet<HTMLElement>()

  function animatePanels(root: ParentNode = document.body) {
    if (shouldReduceMotion()) return
    const compact = isLightMotionDevice()
    const panels = Array.from(root.querySelectorAll<HTMLElement>('.el-dialog, .el-drawer'))
      .filter((el) => !animated.has(el))
    panels.forEach((panel) => {
      animated.add(panel)
      gsap.fromTo(
        panel,
        { autoAlpha: 0, y: compact ? 12 : 18, scale: compact ? 0.996 : 0.982 },
        {
          autoAlpha: 1,
          y: 0,
          scale: 1,
          duration: compact ? 0.3 : 0.38,
          ease: 'power3.out',
          overwrite: 'auto',
          clearProps: 'transform,opacity,visibility',
        },
      )
    })
  }

  onMounted(() => {
    if (shouldReduceMotion()) return
    animatePanels()
    observer = new MutationObserver((mutations) => {
      mutations.forEach((mutation) => {
        mutation.addedNodes.forEach((node) => {
          if (node instanceof HTMLElement) animatePanels(node)
        })
      })
    })
    observer.observe(document.body, { childList: true, subtree: true })
  })

  onUnmounted(() => {
    observer?.disconnect()
    observer = null
  })
}

export function usePublicModalMotion(
  overlayRef: Ref<HTMLElement | null>,
  panelRef: Ref<HTMLElement | null>,
  stepRef?: Ref<unknown>,
) {
  let observer: MutationObserver | null = null
  let observeTimer = 0

  function animateOpen() {
    const overlay = overlayRef.value
    const panel = panelRef.value
    if (!overlay || !panel || shouldReduceMotion()) return

    const compact = isLightMotionDevice()
    gsap.killTweensOf([overlay, panel])
    gsap.fromTo(
      overlay,
      { autoAlpha: 0 },
      { autoAlpha: 1, duration: compact ? 0.16 : 0.24, ease: 'power2.out', overwrite: 'auto' },
    )
    gsap.fromTo(
      panel,
      {
        autoAlpha: 0,
        y: compact ? 14 : 18,
        scale: compact ? 0.996 : 0.982,
        force3D: true,
        willChange: 'transform, opacity',
      },
      {
        autoAlpha: 1,
        y: 0,
        scale: 1,
        duration: compact ? 0.34 : 0.46,
        ease: 'power3.out',
        overwrite: 'auto',
        onComplete: () => clearMotion([panel]),
      },
    )
  }

  async function animateContent() {
    await nextTick()
    const panel = panelRef.value
    if (!panel || shouldReduceMotion()) return
    const preset = motionPreset()

    const scope = panel.querySelector<HTMLElement>('.step-content, .login-form, .login-methods, .login-loading') || panel
    const isLoginScope = scope.matches('.login-form, .login-methods, .login-loading')
    if (isLoginScope) {
      gsap.killTweensOf(scope)
      gsap.fromTo(
        scope,
        {
          autoAlpha: 0,
          y: preset.compact ? 6 : 10,
          scale: preset.compact ? 0.998 : 0.996,
          force3D: true,
          willChange: 'transform, opacity',
        },
        {
          autoAlpha: 1,
          y: 0,
          scale: 1,
          duration: preset.compact ? 0.26 : 0.32,
          ease: 'power3.out',
          overwrite: 'auto',
          onComplete: () => clearMotion([scope]),
        },
      )
      return
    }

    const items = visibleElements(
      scope,
      [
        ':scope > h3',
        ':scope > .step-desc',
        ':scope > .weeks-list > .week-option',
        ':scope > .form-grid-2',
        ':scope > .form-row',
        ':scope > .confirm-block',
        ':scope > .confirm-total',
        ':scope > .pay-title',
        ':scope > .pay-methods > .pay-method',
        ':scope > .payment-error',
        ':scope > .step-actions',
        ':scope > .success-icon',
        ':scope > p',
        ':scope > .success-extra',
        ':scope > .contact-hint',
        ':scope > .success-actions',
        '.method-btn',
        '.back-link',
        '.submit-btn',
      ].join(','),
      preset.compact ? 18 : 42,
    )

    const animated = items.length ? items : [scope]
    gsap.killTweensOf(animated)
    gsap.fromTo(
      animated,
      {
        autoAlpha: 0,
        y: preset.compact ? 7 : 12,
        scale: preset.compact ? 0.998 : 0.996,
        force3D: true,
        willChange: 'transform, opacity',
      },
      {
        autoAlpha: 1,
        y: 0,
        scale: 1,
        duration: preset.compact ? 0.3 : 0.38,
        stagger: preset.compact ? 0.012 : 0.026,
        ease: 'power3.out',
        overwrite: 'auto',
        onComplete: () => clearMotion(animated),
      },
    )
  }

  function animateFreshPanels() {
    const panel = panelRef.value
    if (!panel || shouldReduceMotion()) return
    const preset = motionPreset()
    const fresh = visibleElements(panel, '.plan-picker, .suburb-result, .redeem-ok, .redeem-error, .payment-error', preset.compact ? 6 : 10)
    if (!fresh.length) return
    gsap.fromTo(
      fresh,
      {
        autoAlpha: 0,
        y: preset.compact ? 6 : 8,
        scale: preset.compact ? 0.998 : 0.992,
        force3D: true,
        willChange: 'transform, opacity',
      },
      {
        autoAlpha: 1,
        y: 0,
        scale: 1,
        duration: preset.compact ? 0.28 : 0.32,
        stagger: preset.compact ? 0.01 : 0.018,
        ease: 'power3.out',
        overwrite: 'auto',
        onComplete: () => clearMotion(fresh),
      },
    )
  }

  onMounted(async () => {
    await nextTick()
    animateOpen()
    void animateContent()
    const panel = panelRef.value
    if (panel && !shouldReduceMotion()) {
      observer = new MutationObserver(() => {
        window.clearTimeout(observeTimer)
        observeTimer = window.setTimeout(animateFreshPanels, isLightMotionDevice() ? 75 : 45)
      })
      observer.observe(panel, { childList: true, subtree: true })
    }
  })

  if (stepRef) {
    watch(stepRef, () => {
      void animateContent()
    }, { flush: 'post' })
  }

  onUnmounted(() => {
    observer?.disconnect()
    window.clearTimeout(observeTimer)
    observer = null
  })
}

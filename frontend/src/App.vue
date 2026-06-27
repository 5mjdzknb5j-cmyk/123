<script setup lang="ts">
import type { RouteLocationNormalizedLoaded } from 'vue-router'
import { gsap } from 'gsap'
import { isLightMotionDevice, shouldReduceMotion } from '@/composables/useGsapMotion'

function shellKey(route: RouteLocationNormalizedLoaded) {
  if (route.path.startsWith('/admin')) return 'admin-shell'
  if (route.path.startsWith('/driver')) return 'driver-shell'
  return route.fullPath
}

function enterPage(el: Element, done: () => void) {
  if (shouldReduceMotion()) {
    done()
    return
  }
  const compact = isLightMotionDevice()
  gsap.fromTo(
    el,
    {
      autoAlpha: 0,
      y: compact ? 8 : 12,
      scale: compact ? 0.998 : 0.996,
      force3D: true,
      willChange: 'transform, opacity',
    },
    {
      autoAlpha: 1,
      y: 0,
      scale: 1,
      duration: compact ? 0.28 : 0.36,
      ease: 'power3.out',
      overwrite: 'auto',
      clearProps: 'transform,opacity,visibility,willChange',
      onComplete: done,
    },
  )
}

function leavePage(el: Element, done: () => void) {
  if (shouldReduceMotion()) {
    done()
    return
  }
  const compact = isLightMotionDevice()
  gsap.to(el, {
    autoAlpha: 0,
    y: compact ? -3 : -5,
    duration: compact ? 0.12 : 0.16,
    ease: 'power2.out',
    overwrite: 'auto',
    onComplete: done,
  })
}
</script>

<template>
  <router-view v-slot="{ Component, route }">
    <transition :css="false" @enter="enterPage" @leave="leavePage">
      <component :is="Component" :key="shellKey(route)" />
    </transition>
  </router-view>
</template>

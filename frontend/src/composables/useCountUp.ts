import { onUnmounted, ref } from 'vue'

export function useCountUp(target: number, duration = 2000) {
  const current = ref(0)
  let raf = 0

  function stop() {
    if (raf) {
      cancelAnimationFrame(raf)
      raf = 0
    }
  }

  function start() {
    stop()
    if (duration <= 0) {
      current.value = target
      return
    }

    const startTime = performance.now()
    const step = (now: number) => {
      const elapsed = now - startTime
      const progress = Math.min(elapsed / duration, 1)
      const eased = 1 - Math.pow(1 - progress, 3)
      current.value = Math.round(eased * target)
      if (progress < 1) {
        raf = requestAnimationFrame(step)
      } else {
        raf = 0
      }
    }
    raf = requestAnimationFrame(step)
  }

  onUnmounted(stop)

  return { current, start, stop }
}

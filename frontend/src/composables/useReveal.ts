import { onMounted, onUnmounted, type Ref } from 'vue'

export function useReveal(containerRef: Ref<HTMLElement | null>, selector = '.reveal') {
  let observer: IntersectionObserver | null = null
  let mutationObserver: MutationObserver | null = null

  function observeNewNodes() {
    const el = containerRef.value
    if (!el || !observer) return
    el.querySelectorAll(selector).forEach((node) => {
      if (!node.classList.contains('visible')) {
        observer!.observe(node)
      }
    })
  }

  onMounted(() => {
    observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add('visible')
            observer?.unobserve(entry.target)
          }
        })
      },
      { threshold: 0.15 },
    )

    observeNewNodes()

    const el = containerRef.value
    if (el) {
      mutationObserver = new MutationObserver(() => observeNewNodes())
      mutationObserver.observe(el, { childList: true, subtree: true })
    }
  })

  onUnmounted(() => {
    observer?.disconnect()
    mutationObserver?.disconnect()
  })
}

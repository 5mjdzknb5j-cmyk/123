import { computed } from 'vue'
import { useContentStore } from '@/stores/content'
import { gsap } from 'gsap'
import { shouldReduceMotion } from '@/composables/useGsapMotion'

function toWhatsAppUrl(phone: string): string {
  const digits = phone.replace(/\D/g, '')
  const intl = digits.startsWith('61') ? digits : digits.startsWith('0') ? `61${digits.slice(1)}` : digits
  return `https://wa.me/${intl}`
}

export function useContactActions() {
  const contentStore = useContentStore()

  const wechatId = computed(
    () => contentStore.content['contact_wechat'] || contentStore.content['social_wechat_id'] || 'fanshifu2026',
  )
  const whatsappPhone = computed(
    () => contentStore.content['contact_whatsapp'] || contentStore.content['social_whatsapp_phone'] || '0433512249',
  )
  const whatsappUrl = computed(() => toWhatsAppUrl(whatsappPhone.value))
  const email = computed(
    () => contentStore.content['social_email'] || contentStore.content['contact_email'] || '',
  )

  async function copyWechatId() {
    const ok = await copyText(wechatId.value)
    showAppToast(ok ? `已复制微信号：${wechatId.value}` : `微信号：${wechatId.value}`, ok ? 'success' : 'warning')
  }

  async function copyText(text: string): Promise<boolean> {
    const value = String(text || '').trim()
    if (!value) return false

    if (copyWithSelection(value)) return true

    try {
      if (navigator.clipboard?.writeText && window.isSecureContext) {
        await navigator.clipboard.writeText(value)
        return true
      }
    } catch {
      // Fall through to the selection-based copy for embedded browsers.
    }

    return copyWithSelection(value)
  }

  function copyWithSelection(value: string): boolean {
    const textarea = document.createElement('textarea')
    textarea.value = value
    textarea.setAttribute('readonly', '')
    textarea.style.position = 'fixed'
    textarea.style.left = '0'
    textarea.style.top = '0'
    textarea.style.opacity = '0'
    textarea.style.pointerEvents = 'none'
    textarea.style.fontSize = '16px'
    document.body.appendChild(textarea)

    try {
      textarea.focus()
      textarea.select()
      textarea.setSelectionRange(0, value.length)
      return document.execCommand('copy')
    } catch {
      return false
    } finally {
      document.body.removeChild(textarea)
    }
  }

  function showAppToast(message: string, type: 'success' | 'warning') {
    if (typeof document === 'undefined') return

    document.querySelectorAll('.app-toast').forEach((el) => el.remove())
    const toast = document.createElement('div')
    toast.className = `app-toast app-toast--${type}`
    toast.setAttribute('role', 'status')

    const icon = document.createElement('span')
    icon.className = 'app-toast__icon'
    icon.textContent = type === 'success' ? '✓' : '!'

    const textNode = document.createElement('span')
    textNode.className = 'app-toast__text'
    textNode.textContent = message

    toast.append(icon, textNode)
    document.body.appendChild(toast)

    const mobile = window.innerWidth <= 520
    if (shouldReduceMotion()) {
      toast.classList.add('is-visible')
    } else {
      gsap.fromTo(
        toast,
        {
          autoAlpha: 0,
          y: mobile ? 18 : -18,
          scale: 0.96,
          xPercent: -50,
          force3D: true,
        },
        {
          autoAlpha: 1,
          y: 0,
          scale: 1,
          xPercent: -50,
          duration: 0.34,
          ease: 'power3.out',
          overwrite: true,
        },
      )
    }
    window.setTimeout(() => {
      if (shouldReduceMotion()) {
        toast.remove()
        return
      }
      gsap.to(toast, {
        autoAlpha: 0,
        y: mobile ? 14 : -12,
        scale: 0.98,
        xPercent: -50,
        duration: 0.24,
        ease: 'power2.inOut',
        overwrite: true,
        onComplete: () => toast.remove(),
      })
    }, 2200)
  }

  return { wechatId, whatsappPhone, whatsappUrl, email, copyWechatId, copyText, showAppToast }
}

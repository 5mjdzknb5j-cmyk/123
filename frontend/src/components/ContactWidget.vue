<script setup lang="ts">
import { computed } from 'vue'
import { useContentStore } from '@/stores/content'
import { useContactActions } from '@/composables/useContactActions'

defineProps<{
  mode: 'hint' | 'card' | 'alert'
}>()

const contentStore = useContentStore()
const { wechatId, whatsappPhone, email } = useContactActions()

const wechatQr = computed(() => contentStore.content['social_wechat_qr'] || '')
const whatsappQr = computed(() => contentStore.content['social_whatsapp_qr'] || '')
const serviceHint = computed(() => contentStore.content['social_service_hint'] || '订单信息以页面显示为准')
</script>

<template>
  <!-- hint mode: single line -->
  <div v-if="mode === 'hint'" class="contact-hint">
    <i class="fas fa-comment-dots"></i>
    <span>{{ serviceHint }}</span>
  </div>

  <!-- card mode: full social media cards -->
  <div v-else-if="mode === 'card'" class="contact-cards">
    <div class="contact-card" v-if="wechatId">
      <div class="card-icon"><i class="fab fa-weixin"></i></div>
      <div class="card-info">
        <b>微信</b>
        <span>{{ wechatId }}</span>
        <p>用于订单确认与必要通知</p>
      </div>
      <img v-if="wechatQr" :src="wechatQr" class="qr-img" alt="微信二维码" />
    </div>
    <div class="contact-card" v-if="whatsappPhone">
      <div class="card-icon whatsapp"><i class="fab fa-whatsapp"></i></div>
      <div class="card-info">
        <b>WhatsApp</b>
        <span>{{ whatsappPhone }}</span>
        <p>备用联系方式</p>
      </div>
      <img v-if="whatsappQr" :src="whatsappQr" class="qr-img" alt="WhatsApp二维码" />
    </div>
    <div class="contact-card" v-if="email">
      <div class="card-icon email"><i class="fas fa-envelope"></i></div>
      <div class="card-info">
        <b>邮箱</b>
        <span>{{ email }}</span>
        <p>订单确认与重要通知</p>
      </div>
    </div>
  </div>

  <!-- alert mode: delivery area not covered -->
  <div v-else-if="mode === 'alert'" class="contact-alert">
    <i class="fas fa-info-circle"></i>
    <div>
      <b>该区域暂未开通配送</b>
      <p>该地址暂不支持配送，可选择已开通区域再预约。</p>
    </div>
  </div>
</template>

<style scoped>
.contact-hint {
  display: flex; align-items: center; gap: 8px;
  font-size: 13px; color: var(--gray-500); padding: 8px 0;
}
.contact-hint i { color: var(--gray-400); }

.contact-cards { display: flex; flex-direction: column; gap: 16px; }
.contact-card {
  display: flex; align-items: center; gap: 16px;
  padding: 16px 20px; background: #fff; border: 1px solid var(--gray-200);
  border-radius: var(--radius-md);
}
.card-icon {
  width: 44px; height: 44px; border-radius: 12px; flex-shrink: 0;
  display: flex; align-items: center; justify-content: center;
  background: rgba(0, 0, 0, 0.05); color: var(--primary); font-size: 20px;
}
.card-icon.whatsapp { background: rgba(37, 211, 102, 0.08); color: #25D366; }
.card-icon.email { background: rgba(59, 130, 246, 0.08); color: #3B82F6; }
.card-info { flex: 1; }
.card-info b { font-size: 14px; display: block; margin-bottom: 2px; }
.card-info span { font-size: 13px; color: var(--gray-500); }
.card-info p { font-size: 12px; color: var(--gray-400); margin-top: 4px; }
.qr-img { width: 64px; height: 64px; border-radius: 8px; object-fit: cover; flex-shrink: 0; }

.contact-alert {
  display: flex; align-items: flex-start; gap: 12px;
  padding: 14px 16px; background: var(--gray-50); border: 1px solid var(--gray-200);
  border-radius: var(--radius-sm); font-size: 13px;
}
.contact-alert i { color: var(--primary); margin-top: 2px; }
.contact-alert b { display: inline; }
.contact-alert p { color: var(--gray-500); margin: 4px 0 0; }
.alert-actions {
  display: flex; gap: 8px; margin-top: 10px; flex-wrap: wrap;
}
.alert-actions button,
.alert-actions a {
  padding: 6px 12px; border-radius: var(--radius-sm);
  font-size: 12px; font-weight: 600; cursor: pointer; text-decoration: none;
}
.alert-actions button {
  background: #fff; border: 1px solid var(--gray-200); color: var(--gray-700);
}
.alert-actions button:hover { background: var(--gray-50); }
.alert-actions a {
  background: #25D366; border: 1px solid #25D366; color: #fff;
  display: inline-flex; align-items: center;
}
.alert-actions a:hover { background: #1da851; }

@media (max-width: 768px) {
  .contact-card { flex-wrap: wrap; }
  .qr-img { width: 80px; height: 80px; margin: 0 auto; }
}
</style>

<script setup lang="ts">
import { useContactActions } from '@/composables/useContactActions'
import { smoothScrollToTarget } from '@/composables/useGsapMotion'
import { useRouter } from 'vue-router'

const { wechatId, copyWechatId } = useContactActions()
const router = useRouter()

function scrollTo(id: string) {
  if (router.currentRoute.value.path !== '/') {
    router.push({ path: '/', hash: `#${id}` })
    return
  }
  smoothScrollToTarget(id)
}
</script>

<template>
  <footer class="footer" id="footer">
    <div class="container">
      <div class="footer-grid">
        <div>
          <div class="footer-brand">
            <img src="/static/logo-chef.png" alt="饭师傅" width="40" height="40" />
            <span>饭师傅 · 小饭桌</span>
          </div>
          <p class="footer-desc">
            悉尼西区中式家常便当周订阅<br/>
            商业厨房 · 低油低盐 · 每天准时送达
          </p>
        </div>
        <div class="footer-col">
          <h5>套餐</h5>
          <ul>
            <li><a href="#plans" @click.prevent="scrollTo('plans')">基础周计划</a></li>
            <li><a href="#plans" @click.prevent="scrollTo('plans')">省心月卡</a></li>
            <li><a href="#menu" @click.prevent="scrollTo('menu')">每周菜单</a></li>
          </ul>
        </div>
        <div class="footer-col">
          <h5>服务</h5>
          <ul>
            <li><a href="#about" @click.prevent="scrollTo('about')">关于我们</a></li>
            <li><a href="#delivery" @click.prevent="scrollTo('delivery')">配送范围</a></li>
            <li><a href="#faq" @click.prevent="scrollTo('faq')">常见问题</a></li>
          </ul>
        </div>
        <div class="footer-col">
          <h5>联系</h5>
          <ul>
            <li>
              <i class="fab fa-weixin" style="color:#07C160;"></i>
              <button class="copy-wechat-btn" @click="copyWechatId">{{ wechatId }}</button>
            </li>
            <li><a href="mailto:fanshifu2026@gmail.com"><i class="fas fa-envelope"></i> fanshifu2026@gmail.com</a></li>
          </ul>
        </div>
      </div>
      <div class="footer-bottom">© 2026 饭师傅 · 小饭桌 · Sydney West · FSS Certified</div>
    </div>
  </footer>
</template>

<style scoped>
.footer {
  padding: 50px 0 30px;
  background:
    linear-gradient(180deg, #172033 0%, #111827 100%);
  color: rgba(255,255,255,0.68);
  font-size: 13.5px;
  border-top: 1px solid rgba(255,255,255,0.08);
}
.footer-grid {
  display: grid;
  grid-template-columns: 1fr;
  gap: 32px;
  margin-bottom: 36px;
}
@media (min-width: 700px) { .footer-grid { grid-template-columns: 1.5fr 1fr 1fr 1fr; } }

.footer-brand {
  display: flex; align-items: center; gap: 10px;
  color: #fff;
  font-weight: 700;
  font-size: 16px;
  margin-bottom: 12px;
}
.footer-brand img {
  width: 40px; height: 40px;
  border-radius: 10px;
  background: #fff;
  padding: 2px;
}
.footer-desc { line-height: 1.6; margin: 0; }
.footer-col h5 {
  color: #fff;
  font-size: 14px;
  margin: 0 0 12px;
  font-weight: 600;
}
.footer-col ul { list-style: none; padding: 0; margin: 0; }
.footer-col li { margin-bottom: 8px; display: flex; align-items: center; gap: 6px; }
.footer-col a { color: rgba(255,255,255,0.68); transition: color var(--motion-fast); text-decoration: none; }
.footer-col a:hover { color: #fff; }
.footer-bottom {
  padding-top: 24px;
  border-top: 1px solid rgba(255,255,255,0.10);
  text-align: center;
  font-size: 12px;
  color: rgba(255,255,255,0.46);
}
.copy-wechat-btn {
  font-family: inherit;
  font-size: 13px;
  color: rgba(255,255,255,0.68);
  display: inline-flex; align-items: center; gap: 6px;
  padding: 2px 6px;
  border-radius: 4px;
  transition: background 0.2s, color 0.2s;
  background: none; border: none; cursor: pointer;
}
.copy-wechat-btn:hover { background: rgba(255,255,255,0.08); color: #fff; }
</style>

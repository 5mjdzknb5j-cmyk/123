<script setup lang="ts">
import { ref } from 'vue'

const openIdx = ref(-1)

function toggle(i: number) {
  openIdx.value = openIdx.value === i ? -1 : i
}

const faqs = [
  { q: '什么时候截单？', a: '每周日晚上 22:00 截单。下周送的餐请在周日 22:00 前完成预约，厨房需要提前采购新鲜食材。' },
  { q: '每天都送什么？', a: '每天的餐包含 2 道菜（通常 1 荤 1 素，或 1 荤 1 半荤），外加 1 份当天搭配的汤或饮品。米饭分量充足。' },
  { q: '你们是什么样的厨房？', a: '我们是位于悉尼的 NSW 注册商业厨房（Commercial Kitchen），不是家庭厨房，也不是共享厨房。厨房负责人持有 FSS（Food Safety Supervisor）食品安全证书。' },
  { q: '怎么付款？', a: '支持 Stripe 在线支付（Apple Pay / Google Pay / 信用卡），也支持已领取兑换码抵扣。' },
  { q: '退款政策是什么？', a: '未开始配送的订单可按原支付方式处理退款；已经开始配送的订单，会按未配送天数人工核算。退款完成后，该订单会取消后续配送，不再计入收入、备餐和配送统计。' },
  { q: '配送时间？', a: '周一到周五配送，每天 18:00 前送到家门口。预约时可填写放置位置（如门口、信箱旁等），也可上传照片帮助配送员准确投递。' },
]
</script>

<template>
  <section class="section section-soft" id="faq">
    <div class="container">
      <span class="section-eyebrow"><i class="fas fa-circle-question"></i> 常见问题</span>
      <h2 class="section-title">还想问点什么？</h2>

      <div class="faq-list">
        <div
          v-for="(item, i) in faqs" :key="i"
          class="faq-item"
          :class="{ open: openIdx === i }"
        >
          <button class="faq-q" @click="toggle(i)">
            {{ item.q }}
            <i class="fas fa-chevron-down"></i>
          </button>
          <div class="faq-a">
            <p>{{ item.a }}</p>
          </div>
        </div>
      </div>
    </div>
  </section>
</template>

<style scoped>
.faq-list { max-width: 760px; margin: 0 auto; }
.faq-item {
  background: #fff;
  border: 1px solid var(--line);
  border-radius: var(--r-md);
  margin-bottom: 10px;
  overflow: hidden;
  transition: box-shadow var(--motion-fast), border-color var(--motion-fast);
}
.faq-item:hover { box-shadow: var(--shadow-xs); border-color: var(--gray-300); }
.faq-q {
  width: 100%;
  padding: 18px 20px;
  text-align: left;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  font-weight: 600;
  font-size: 15.5px;
  color: var(--text);
  background: none; border: none; cursor: pointer;
}
.faq-q i { color: var(--text-secondary); transition: transform var(--motion) var(--ease-out), color var(--motion); font-size: 14px; }
.faq-item.open .faq-q i { transform: rotate(180deg); color: var(--brand); }
.faq-a {
  max-height: 0;
  overflow: hidden;
  transition: max-height var(--motion-slow) var(--ease-out), padding var(--motion-slow) var(--ease-out);
  padding: 0 20px;
}
.faq-a p { font-size: 14.5px; line-height: 1.6; color: var(--text-secondary); margin: 0; padding-bottom: 18px; }
.faq-item.open .faq-a { max-height: 360px; }
</style>

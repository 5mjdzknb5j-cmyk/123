<template>
  <section class="section section-soft" id="about">
    <div class="container">
      <span class="section-eyebrow"><i class="fas fa-store"></i> 关于饭师傅</span>
      <h2 class="section-title about-title">回家就有饭吃。</h2>
      <p class="section-sub about-sub">每天 18:00 前送到家。晚餐和第二天午餐一次配送。给没时间做饭的人，留出更多时间生活。</p>

      <div class="fulfillment-flow reveal" aria-label="饭师傅当天制作与配送流程">
        <div class="flow-step flow-cook">
          <span>01</span>
          <strong>当天现做</strong>
          <small>按当天订单现炒现做</small>
        </div>
        <div class="flow-line" aria-hidden="true"></div>
        <div class="flow-step flow-rest">
          <span>02</span>
          <strong>适温处理</strong>
          <small>出餐后降到适合当天配送的温度</small>
        </div>
        <div class="flow-line" aria-hidden="true"></div>
        <div class="flow-step flow-pack">
          <span>03</span>
          <strong>铝箔保温袋 + 冰袋</strong>
          <small>不是冷链，不做预制；只为当天配送更稳定</small>
        </div>
        <div class="flow-line" aria-hidden="true"></div>
        <div class="flow-step flow-home">
          <span>04</span>
          <strong>送到家</strong>
          <small>晚餐和第二天午餐一次送达</small>
        </div>
      </div>

      <div class="about-grid">
        <div class="about-card large reveal">
          <div class="about-step step-stable"><span>01</span><div><h3>稳定供应，不打烊</h3><p>工作日每天准时配送，不会因为天气、节日或个人原因临时取消。</p></div></div>
          <div class="about-step step-taste"><span>02</span><div><h3>家常口味，不踩雷</h3><p>精选中式家常菜，菜单每周轮换，吃一个月也不会腻。</p></div></div>
          <div class="about-step step-service"><span>03</span><div><h3>固定周期，稳定履约</h3><p>按所选周期和工作日安排配送，流程清晰，减少临时变动。</p></div></div>
        </div>

        <div class="about-side">
          <div class="about-card reveal">
            <div class="about-card-icon fss" aria-hidden="true">
              <span class="fss-word">FSS</span>
            </div>
            <h3>FSS 食品安全</h3>
            <p>厨房负责人持有 NSW Food Safety Supervisor 认证，严格按照澳洲食品安全标准操作。</p>
          </div>
          <div class="about-card reveal">
            <div class="about-card-icon health"><i class="fas fa-leaf"></i></div>
            <h3>低油低盐</h3>
            <p>专为天天吃打造：少油、少盐、少调料，注重食材本味，吃得舒服不腻。</p>
          </div>
        </div>
      </div>
    </div>
  </section>
</template>

<style scoped>
.about-grid {
  display: grid;
  grid-template-columns: 1fr;
  gap: 16px;
}
@media (min-width: 820px) {
  .about-grid { grid-template-columns: 1.3fr 1fr; }
}
.about-side { display: grid; gap: 14px; }

.about-title span { color: var(--brand); }
.about-sub { font-weight: 640; }

.fulfillment-flow {
  display: grid;
  grid-template-columns: 1fr 34px 1fr 34px 1.15fr 34px 1fr;
  align-items: stretch;
  gap: 0;
  margin: 0 0 18px;
  padding: 14px;
  border: 1px solid rgba(228, 231, 238, 0.86);
  border-radius: 28px;
  background:
    radial-gradient(circle at 12% 0%, rgba(124, 58, 237, 0.08), transparent 28%),
    radial-gradient(circle at 86% 10%, rgba(14, 165, 233, 0.08), transparent 30%),
    rgba(255, 255, 255, 0.78);
  box-shadow:
    0 20px 58px rgba(15, 23, 42, 0.055),
    inset 0 1px 0 rgba(255, 255, 255, 0.9);
  backdrop-filter: blur(18px) saturate(150%);
}
.flow-step {
  min-width: 0;
  padding: 18px 16px;
  border-radius: 20px;
  background: rgba(255, 255, 255, 0.78);
  border: 1px solid rgba(255, 255, 255, 0.82);
  display: grid;
  gap: 6px;
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.8);
}
.flow-step span {
  width: max-content;
  padding: 4px 8px;
  border-radius: 999px;
  font-size: 11px;
  font-weight: 680;
  letter-spacing: 0.03em;
  color: #5b6472;
  background: rgba(247, 248, 251, 0.92);
}
.flow-step strong {
  color: var(--text);
  font-size: 17px;
  font-weight: 680;
  line-height: 1.18;
  letter-spacing: 0;
}
.flow-step small {
  color: var(--text-secondary);
  font-size: 12px;
  font-weight: 600;
  line-height: 1.45;
}
.flow-line {
  align-self: center;
  height: 1px;
  background:
    linear-gradient(90deg, rgba(148, 163, 184, 0.12), rgba(124, 58, 237, 0.32), rgba(14, 165, 233, 0.22));
  position: relative;
}
.flow-line::after {
  content: '';
  position: absolute;
  right: -2px;
  top: 50%;
  width: 5px;
  height: 5px;
  border-radius: 999px;
  transform: translateY(-50%);
  background: rgba(124, 58, 237, 0.45);
}
.flow-cook span { color: #8a4b16; background: rgba(255, 247, 237, 0.95); }
.flow-rest span { color: #20636f; background: rgba(236, 253, 245, 0.84); }
.flow-pack span { color: #6d28d9; background: rgba(245, 243, 255, 0.95); }
.flow-home span { color: #275d86; background: rgba(239, 246, 255, 0.95); }

.about-card {
  background: #fff;
  border-radius: 34px;
  padding: 38px 36px;
  border: 1px solid var(--line);
  box-shadow: var(--shadow-xs);
  position: relative;
  overflow: hidden;
}
.about-card.large {
  background: #fff;
  color: var(--text);
  padding: 42px 38px;
}
.about-card.large h3 { color: var(--text); font-size: 26px; }
.about-card.large p { color: var(--text-secondary); }
.about-card h3 {
  font-size: 28px;
  font-weight: 680;
  margin: 0 0 10px;
  letter-spacing: 0;
}
.about-card p {
  font-size: 21px;
  line-height: 1.62;
  font-weight: 640;
  color: var(--text-secondary);
  margin: 0;
}
.about-card-icon {
  width: 46px; height: 46px;
  border-radius: var(--r-md);
  display: flex; align-items: center; justify-content: center;
  font-size: 20px;
  margin-bottom: 18px;
  box-shadow: inset 0 0 0 1px rgba(15, 23, 42, 0.04);
}
.about-card-icon.kitchen { background: var(--c-kitchen-bg); color: var(--c-kitchen); }
.about-card-icon.fss {
  position: relative;
  overflow: hidden;
  background:
    radial-gradient(circle at 24% 12%, rgba(255,255,255,0.20), transparent 26%),
    linear-gradient(145deg, #10161f 0%, #05070a 100%);
  color: #9cff3a;
  border: 1px solid rgba(5, 7, 10, 0.16);
  box-shadow:
    inset 0 0 0 1px rgba(255,255,255,0.08),
    0 14px 28px rgba(5, 7, 10, 0.16);
}
.about-card-icon.fss::after {
  content: '';
  position: absolute;
  left: 9px;
  right: 9px;
  bottom: 9px;
  height: 2px;
  border-radius: 999px;
  background: #9cff3a;
  opacity: 0.9;
}
.fss-word {
  position: relative;
  z-index: 1;
  color: #f8fff0;
  font-size: 13px;
  font-weight: 680;
  line-height: 1;
  letter-spacing: 0.04em;
  transform: translateY(-2px);
}
.about-card-icon.health { background: var(--c-health-bg); color: var(--c-health); }

.about-step {
  display: grid;
  grid-template-columns: 76px 1fr;
  gap: 22px;
  padding: 22px 0;
}
.about-step + .about-step { border-top: 1px solid var(--line); }
.about-step > span {
  width: 58px;
  height: 58px;
  border-radius: 18px;
  display: grid;
  place-items: center;
  border: 1px solid rgba(228,231,238,0.96);
  background:
    linear-gradient(180deg, rgba(255,255,255,0.96), rgba(247,248,251,0.96));
  color: #2f3746;
  font-size: 21px;
  font-weight: 680;
  box-shadow:
    inset 0 1px 0 rgba(255,255,255,0.9),
    0 10px 24px rgba(15,23,42,0.05);
}
.step-stable > span,
.step-taste > span,
.step-service > span {
  color: #1f2937;
  background:
    linear-gradient(180deg, #ffffff, #f7f8fb);
  border-color: rgba(228,231,238,0.96);
}

@media (max-width: 520px) {
  .about-sub { font-size: 18px; }
  .fulfillment-flow {
    grid-template-columns: 1fr;
    gap: 8px;
    padding: 10px;
    border-radius: 24px;
    margin-bottom: 14px;
  }
  .flow-step {
    padding: 15px 15px;
    border-radius: 18px;
  }
  .flow-step strong {
    font-size: 16px;
  }
  .flow-line {
    width: 1px;
    height: 18px;
    justify-self: 22px;
    background:
      linear-gradient(180deg, rgba(148, 163, 184, 0.1), rgba(124, 58, 237, 0.28), rgba(14, 165, 233, 0.18));
  }
  .flow-line::after {
    right: auto;
    left: 50%;
    top: auto;
    bottom: -2px;
    transform: translateX(-50%);
  }
  .about-card {
    border-radius: 24px;
    padding: 24px 20px;
  }
  .about-card.large {
    padding: 26px 20px;
  }
  .about-card h3,
  .about-card.large h3 {
    font-size: 22px;
  }
  .about-card p {
    font-size: 17px;
    line-height: 1.55;
  }
  .about-step {
    grid-template-columns: 48px 1fr;
    gap: 14px;
    padding: 17px 0;
  }
  .about-step > span {
    width: 42px;
    height: 42px;
    font-size: 16px;
  }
  .about-card-icon {
    width: 42px;
    height: 42px;
    margin-bottom: 14px;
  }
}
</style>

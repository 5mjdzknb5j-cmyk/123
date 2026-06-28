/* ============================================================
   饭到 FANDAO — interactions
   ============================================================ */
(() => {
  'use strict';
  const $  = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));
  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---------- pricing model ---------- */
  const PRICING = {
    weekly:  { label: '周套餐', price: 138, per: '周', meals: 10, unit: 13.8 },
    monthly: { label: '月套餐', price: 498, per: '月', meals: 40, unit: 12.45 },
  };
  const money = (n) => 'A$' + (Number.isInteger(n) ? n : n.toFixed(2));

  /* ============================================================
     NAV: scroll state + burger + smooth anchor
     ============================================================ */
  const nav = $('#nav');
  const onScroll = () => nav.classList.toggle('is-scrolled', window.scrollY > 8);
  onScroll();
  window.addEventListener('scroll', onScroll, { passive: true });

  const burger = $('#burger');
  const navSheet = $('#navSheet');
  const setSheet = (open) => {
    navSheet.hidden = !open;
    burger.setAttribute('aria-expanded', String(open));
  };
  burger.addEventListener('click', () => setSheet(navSheet.hidden));
  $$('#navSheet a').forEach(a => a.addEventListener('click', () => setSheet(false)));

  // smooth-scroll for any in-page anchor / data-scroll
  const scrollTo = (sel) => {
    const el = $(sel);
    if (!el) return;
    const y = el.getBoundingClientRect().top + window.scrollY - 78;
    window.scrollTo({ top: y, behavior: reduceMotion ? 'auto' : 'smooth' });
  };
  $$('[data-scroll]').forEach(b => b.addEventListener('click', () => scrollTo(b.dataset.scroll)));
  $$('a[href^="#"]').forEach(a => {
    a.addEventListener('click', (e) => {
      const id = a.getAttribute('href');
      if (id.length > 1 && $(id)) { e.preventDefault(); scrollTo(id); setSheet(false); }
    });
  });

  /* ============================================================
     REVEAL ON SCROLL + STAGGER
     ============================================================ */
  const reveals = $$('.reveal, .reveal-mask');
  if (reduceMotion || !('IntersectionObserver' in window)) {
    reveals.forEach(r => r.classList.add('in'));
  } else {
    const io = new IntersectionObserver((entries) => {
      entries.forEach((en) => {
        if (!en.isIntersecting) return;
        const sibs = $$('.reveal', en.target.parentElement).filter(s => s === en.target || !s.classList.contains('in'));
        const idx = sibs.indexOf(en.target);
        en.target.style.transitionDelay = Math.min(idx, 6) * 65 + 'ms';
        en.target.classList.add('in');
        io.unobserve(en.target);
      });
    }, { threshold: 0.12, rootMargin: '0px 0px -8% 0px' });
    reveals.forEach(r => io.observe(r));
  }

  /* ============================================================
     COUNT-UP STATS
     ============================================================ */
  const counters = $$('.stat__num[data-count]');
  if (counters.length) {
    const cio = new IntersectionObserver((entries) => {
      entries.forEach((en) => {
        if (!en.isIntersecting) return;
        const el = en.target;
        const target = parseFloat(el.dataset.count);
        const dec = parseInt(el.dataset.decimals || '0', 10);
        const suffix = el.dataset.suffix || '';
        const dur = reduceMotion ? 0 : 1400;
        const t0 = performance.now();
        const fmt = (v) => {
          if (dec) return v.toFixed(dec);
          return Math.round(v).toLocaleString('en-US');
        };
        const tick = (now) => {
          const p = dur ? Math.min((now - t0) / dur, 1) : 1;
          const e = 1 - Math.pow(1 - p, 3);
          el.textContent = fmt(target * e) + suffix;
          if (p < 1) requestAnimationFrame(tick);
        };
        requestAnimationFrame(tick);
        cio.unobserve(el);
      });
    }, { threshold: 0.5 });
    counters.forEach(c => cio.observe(c));
  }

  /* ============================================================
     PLAN BILLING TOGGLE
     ============================================================ */
  const toggle = $('.plans__toggle');
  const planGrid = $('#plansGrid');
  $$('.ptoggle', toggle).forEach(btn => {
    btn.addEventListener('click', () => {
      $$('.ptoggle', toggle).forEach(b => b.classList.remove('is-active'));
      btn.classList.add('is-active');
      toggle.dataset.billing = btn.dataset.billing;
      const featured = btn.dataset.billing === 'monthly';
      // gently emphasize the matching card
      $$('.plan', planGrid).forEach(p => {
        const match = p.dataset.plan === btn.dataset.billing;
        p.style.order = match ? '0' : '1';
        p.style.opacity = match ? '1' : '.82';
      });
    });
  });

  /* ============================================================
     THIS WEEK'S MENU
     ============================================================ */
  const MENU = [
    { dinner: [['🍖','红烧排骨','招牌 · 微甜'],['🥦','蒜蓉西兰花','清爽时蔬']], lunch: [['🥩','黑椒牛柳','嫩滑下饭'],['🥬','清炒时蔬','低油少盐']] },
    { dinner: [['🍗','宫保鸡丁','经典川味'],['🍳','番茄炒蛋','酸甜开胃']], lunch: [['🍤','油焖大虾','鲜香入味'],['🥗','手撕包菜','爽口解腻']] },
    { dinner: [['🥩','土豆炖牛腩','慢炖软烂'],['🥬','上汤娃娃菜','清润']], lunch: [['🍖','京酱肉丝','卷饼也行'],['🍄','清炒口蘑','菌菇鲜']] },
    { dinner: [['🐷','梅菜扣肉','肥而不腻'],['🥦','白灼芥兰','翠绿爽脆']], lunch: [['🐔','三杯鸡','台式风味'],['🫛','清炒荷兰豆','脆甜']] },
    { dinner: [['🐟','豉汁蒸鱼','当日鲜鱼'],['🌶️','麻婆豆腐','麻辣鲜香']], lunch: [['🍗','可乐鸡翅','孩子最爱'],['🥒','凉拌黄瓜','开胃']] },
  ];
  const DAY_NAMES = ['周一','周二','周三','周四','周五'];
  const menuPanel = $('#menuPanel');
  function renderMenu(day) {
    const m = MENU[day];
    const rice = ['🍚', '丝苗白米饭', '当天现煮'];
    const fcard = (d, tag, tcls) => `
      <article class="fcard">
        <div class="fcard__thumb">${d[0]}<span class="fcard__tag ${tcls}">${tag}</span></div>
        <h4 class="fcard__name">${d[1]}</h4>
        <div class="fcard__meta">${d[2]}</div>
      </article>`;
    const group = (tag, cls, dishes, kcal) => `
      <div class="mgroup">
        <div class="mgroup__head"><span class="mtag mtag--${cls}">${tag}</span><span class="mgroup__kcal">${kcal}</span></div>
        <div class="fgrid fgrid--menu">
          ${fcard(dishes[0], '荤', 't-meat')}
          ${fcard(dishes[1], '素', 't-veg')}
          ${fcard(rice, '主食', 't-rice')}
        </div>
      </div>`;
    menuPanel.innerHTML = `<div class="menu__day">
      ${group('🌙 今晚 · 晚餐', 'dinner', m.dinner, '约 720 kcal')}
      ${group('☀️ 明天 · 午饭', 'lunch', m.lunch, '约 680 kcal')}
    </div>
    <div class="menu__foot"><button class="btn btn--primary" data-order="weekly">按这周菜单订一周</button></div>`;
    bindOrderTriggers(menuPanel);
  }
  $$('.mtab').forEach(tab => {
    tab.addEventListener('click', () => {
      $$('.mtab').forEach(t => t.classList.remove('is-active'));
      tab.classList.add('is-active');
      renderMenu(parseInt(tab.dataset.day, 10));
    });
  });
  renderMenu(0);

  /* ============================================================
     POSTCODE CHECKER
     ============================================================ */
  const ZONE = new Set(['2000','2007','2008','2009','2010','2015','2016','2017','2018','2020',
    '2037','2038','2039','2040','2041','2042','2043','2044','2045','2046','2048','2049',
    '2050','2131','2132','2133','2134','2135','2136','2137','2138','2140','2141','2142',
    '2066','2067','2122','2127','2128','2150','2151','2218','2219','2220','2221','2222']);
  const pcForm = $('#postcodeForm');
  const pcInput = $('#postcodeInput');
  const pcResult = $('#postcodeResult');
  pcForm.addEventListener('submit', (e) => {
    e.preventDefault();
    const v = pcInput.value.trim();
    pcResult.hidden = false;
    if (!/^\d{4}$/.test(v)) {
      pcResult.className = 'area__result no';
      pcResult.textContent = '请输入 4 位有效邮编 🙃';
      return;
    }
    if (ZONE.has(v)) {
      pcResult.className = 'area__result ok';
      pcResult.textContent = `✓ 太好了！邮编 ${v} 在配送范围内，工作日 18:00 前送达。`;
    } else {
      pcResult.className = 'area__result no';
      pcResult.textContent = `邮编 ${v} 暂未覆盖，但我们在快速扩区。加微信 fandao_syd 登记，开通先通知你。`;
    }
  });

  /* ============================================================
     FAQ ACCORDION
     ============================================================ */
  const FAQ = [
    ['配送时间是什么时候？', '我们在每个工作日（周一至周五）下午配送，傍晚 6 点前送到你填写的地址。由于是当天批量现做、统一派送，具体到家时间会在 16:00–18:00 之间浮动，出门前会有派送通知。'],
    ['一份套餐到底包含几顿饭？', '每个工作日送来「两菜两饭」：一份是当晚的晚餐，另一份装好放冰箱，就是第二天带去公司的午饭。早餐请自行解决——我们专注帮你搞定最难对付的晚餐和隔天午饭。'],
    ['可以忌口或者不吃某些菜吗？', '可以。下单时在备注里写明忌口（如不吃香菜、少辣、不吃牛肉等），我们会尽量调整。长期忌口也可以加微信客服设置到账户里，之后每餐自动避开。'],
    ['能暂停或取消吗？', '完全可以。月套餐每月可免费暂停一周；任意套餐只要在配送前一天 15:00 前操作，都能跳过某一天或暂停。不想续订随时停，不收违约金。'],
    ['配送范围是哪里？不在范围怎么办？', '目前覆盖悉尼 CBD、内西区及部分西区、北区城区。可以在上方输入邮编查询。如果暂时不在范围内，登记一下，开通新区时第一时间通知你。'],
    ['怎么付款？安全吗？', '支持银行卡、Apple Pay、Google Pay。支付通过加密通道处理，我们不存储你的卡号。订阅按周期自动续费，可随时在账户里关闭自动续费。'],
  ];
  const faqList = $('#faqList');
  faqList.innerHTML = FAQ.map(([q, a]) => `
    <div class="faq__item">
      <button class="faq__q">${q}<svg class="chev" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M12 5v14M5 12h14"/></svg></button>
      <div class="faq__a"><div class="faq__a-inner">${a}</div></div>
    </div>`).join('');
  $$('.faq__item').forEach(item => {
    const q = $('.faq__q', item);
    const a = $('.faq__a', item);
    q.addEventListener('click', () => {
      const open = item.classList.contains('open');
      $$('.faq__item').forEach(it => { it.classList.remove('open'); $('.faq__a', it).style.maxHeight = null; });
      if (!open) { item.classList.add('open'); a.style.maxHeight = a.scrollHeight + 'px'; }
    });
  });

  /* ============================================================
     TOAST
     ============================================================ */
  const toastEl = $('#toast');
  let toastT;
  function toast(msg) {
    clearTimeout(toastT);
    toastEl.textContent = msg;
    toastEl.hidden = false;
    requestAnimationFrame(() => toastEl.classList.add('show'));
    toastT = setTimeout(() => {
      toastEl.classList.remove('show');
      setTimeout(() => { toastEl.hidden = true; }, 340);
    }, 2600);
  }

  /* ============================================================
     AUTH STATE (demo / client-side only)
     ============================================================ */
  const auth = { user: null };
  try { const s = localStorage.getItem('fandao_user'); if (s) auth.user = JSON.parse(s); } catch (_) {}
  function renderAuth() {
    const guest = $$('[data-auth="guest"]');
    const member = $$('[data-auth="member"]');
    if (auth.user) {
      guest.forEach(e => e.hidden = true);
      member.forEach(e => e.hidden = false);
      $('#userName').textContent = auth.user.name || '我的';
      $('#userAvatar').textContent = (auth.user.name || '饭').slice(0, 1);
    } else {
      guest.forEach(e => e.hidden = false);
      member.forEach(e => e.hidden = true);
    }
  }
  function login(name) {
    auth.user = { name: name || '饭友', ts: Date.now() };
    try { localStorage.setItem('fandao_user', JSON.stringify(auth.user)); } catch (_) {}
    renderAuth();
  }
  renderAuth();

  /* ============================================================
     GENERIC SHEET OPEN/CLOSE
     ============================================================ */
  function openSheet(overlay) {
    overlay.hidden = false;
    document.body.style.overflow = 'hidden';
    requestAnimationFrame(() => overlay.classList.add('show'));
  }
  function closeSheet(overlay) {
    overlay.classList.remove('show');
    document.body.style.overflow = '';
    setTimeout(() => { overlay.hidden = true; }, 340);
  }
  // click on backdrop closes
  $$('.sheet-overlay').forEach(ov => {
    ov.addEventListener('click', (e) => { if (e.target === ov) closeSheet(ov); });
  });
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') $$('.sheet-overlay').forEach(ov => { if (!ov.hidden) closeSheet(ov); });
  });

  /* ============================================================
     LOGIN MODAL
     ============================================================ */
  const loginOverlay = $('#loginOverlay');
  let afterLogin = null;
  function openLogin(cb) {
    afterLogin = cb || null;
    showLoginStep('choose');
    openSheet(loginOverlay);
  }
  function showLoginStep(step) {
    $$('[data-login-step]').forEach(s => s.hidden = s.dataset.loginStep !== step);
  }
  $('#loginBtn').addEventListener('click', () => openLogin());
  $('[data-sheet-login]') && $$('[data-sheet-login]').forEach(b => b.addEventListener('click', () => { setSheet(false); openLogin(); }));
  $('#userBtn').addEventListener('click', () => toast('已登录：' + (auth.user?.name || '饭友') + ' · 演示账户'));
  $('[data-close-login]').addEventListener('click', () => closeSheet(loginOverlay));

  $$('[data-login-method]').forEach(btn => {
    btn.addEventListener('click', () => {
      const m = btn.dataset.loginMethod;
      if (m === 'google') {
        login('Google 用户');
        closeSheet(loginOverlay);
        toast('已通过 Google 登录 🎉');
        afterLogin && afterLogin();
        return;
      }
      // email / phone -> code step
      codeMode = m;
      const isEmail = m === 'email';
      $('#codeTitle').textContent = isEmail ? '邮箱登录' : '手机号登录';
      $('#codeSub').textContent = isEmail ? '输入邮箱，我们会发送一个验证码。' : '输入手机号，我们会发短信验证码。';
      $('#idLabel').textContent = isEmail ? '邮箱地址' : '手机号';
      $('#loginId').placeholder = isEmail ? 'you@example.com' : '04xx xxx xxx';
      $('#loginId').value = '';
      $('#loginId').type = isEmail ? 'email' : 'tel';
      $('#codeField').hidden = true;
      $('#loginContinue').textContent = '获取验证码';
      codeSent = false;
      showLoginStep('code');
    });
  });
  $('[data-login-back]').addEventListener('click', () => showLoginStep('choose'));

  let codeMode = 'email';
  let codeSent = false;
  const otp = $('#otp');
  $$('input', otp).forEach((inp, i, arr) => {
    inp.addEventListener('input', () => {
      inp.value = inp.value.replace(/\D/g, '').slice(0, 1);
      if (inp.value && arr[i + 1]) arr[i + 1].focus();
      if ($$('input', otp).every(x => x.value)) finishCodeLogin();
    });
    inp.addEventListener('keydown', (e) => { if (e.key === 'Backspace' && !inp.value && arr[i - 1]) arr[i - 1].focus(); });
  });
  function finishCodeLogin() {
    const name = codeMode === 'email'
      ? ($('#loginId').value.split('@')[0] || '饭友')
      : ('用户' + ($('#loginId').value.slice(-4) || ''));
    login(name);
    closeSheet(loginOverlay);
    toast('登录成功，欢迎回来 👋');
    afterLogin && afterLogin();
  }
  $('#loginContinue').addEventListener('click', () => {
    const val = $('#loginId').value.trim();
    if (!codeSent) {
      const ok = codeMode === 'email' ? /.+@.+\..+/.test(val) : /^[0-9 +]{6,}$/.test(val);
      if (!ok) { toast(codeMode === 'email' ? '请输入有效邮箱' : '请输入有效手机号'); return; }
      codeSent = true;
      $('#codeField').hidden = false;
      $('#loginContinue').textContent = '验证并登录';
      $('#codeHint').textContent = '演示：随便输 4 位数字即可登录';
      $$('input', otp)[0].focus();
      toast('验证码已发送（演示环境）');
    } else {
      if ($$('input', otp).every(x => x.value)) finishCodeLogin();
      else toast('请输入 4 位验证码');
    }
  });

  /* ============================================================
     ORDER / CHECKOUT
     ============================================================ */
  const orderOverlay = $('#orderOverlay');
  const order = { plan: 'weekly', start: 'this', serving: 1, pay: 'card', promo: 0 };

  function requireLoginThen(cb) {
    if (auth.user) cb();
    else openLogin(() => setTimeout(cb, 150));
  }
  function openOrder(plan) {
    requireLoginThen(() => {
      order.plan = plan || 'weekly';
      order.start = 'this'; order.serving = 1; order.pay = 'card'; order.promo = 0;
      // sync UI
      $$('input[name="plan"]').forEach(r => r.checked = r.value === order.plan);
      $$('#startChips .ochip').forEach(c => c.classList.toggle('is-active', c.dataset.start === 'this'));
      $$('#servingChips .ochip').forEach(c => c.classList.toggle('is-active', c.dataset.serving === '1'));
      $$('#pays .pay').forEach(p => p.classList.toggle('is-active', p.dataset.pay === 'card'));
      $('#promoInput').value = ''; $('#promoMsg').hidden = true; $('#step2Msg').hidden = true;
      gotoStep(1);
      updateTotals();
      openSheet(orderOverlay);
    });
  }
  function bindOrderTriggers(root = document) {
    $$('[data-order]', root).forEach(b => {
      if (b.__bound) return; b.__bound = true;
      b.addEventListener('click', () => openOrder(b.dataset.order));
    });
  }
  bindOrderTriggers();
  $('#subscribeBtn').addEventListener('click', () => openOrder('monthly'));
  $('#ctaSubscribe').addEventListener('click', () => openOrder('monthly'));
  $$('[data-sheet-subscribe]').forEach(b => b.addEventListener('click', () => { setSheet(false); openOrder('monthly'); }));
  $('[data-close-order]') && $$('[data-close-order]').forEach(b => b.addEventListener('click', () => closeSheet(orderOverlay)));

  // step nav
  function gotoStep(n) {
    $$('.ostep').forEach(s => s.hidden = s.dataset.ostep !== String(n));
    $$('.steps__item').forEach(item => {
      const si = parseInt(item.dataset.step, 10);
      item.classList.toggle('is-active', si === n);
      item.classList.toggle('is-done', si < n);
    });
    const sheet = $('#orderSheet');
    sheet && sheet.scrollTo({ top: 0, behavior: 'auto' });
  }
  $$('[data-order-next]').forEach(b => b.addEventListener('click', () => {
    const n = parseInt(b.dataset.orderNext, 10);
    if (n === 3 && !validateStep2()) return;
    if (n === 3) renderReview();
    gotoStep(n);
  }));
  $$('[data-order-back]').forEach(b => b.addEventListener('click', () => gotoStep(parseInt(b.dataset.orderBack, 10))));

  // step 1 controls
  $$('input[name="plan"]').forEach(r => r.addEventListener('change', () => { order.plan = r.value; updateTotals(); }));
  $$('#startChips .ochip').forEach(c => c.addEventListener('click', () => {
    $$('#startChips .ochip').forEach(x => x.classList.remove('is-active')); c.classList.add('is-active'); order.start = c.dataset.start;
  }));
  $$('#servingChips .ochip').forEach(c => c.addEventListener('click', () => {
    $$('#servingChips .ochip').forEach(x => x.classList.remove('is-active')); c.classList.add('is-active');
    order.serving = parseInt(c.dataset.serving, 10); updateTotals();
  }));
  $$('#pays .pay').forEach(p => p.addEventListener('click', () => {
    $$('#pays .pay').forEach(x => x.classList.remove('is-active')); p.classList.add('is-active'); order.pay = p.dataset.pay;
  }));

  function subtotal() { return PRICING[order.plan].price * order.serving; }
  function total() { return Math.max(0, subtotal() - order.promo); }
  function updateTotals() {
    $('#step1Total').textContent = money(subtotal());
    $('#finalTotal').textContent = money(total());
  }

  // promo
  const PROMOS = { 'FANDAO20': 20, 'WELCOME10': 10, '新人': 15 };
  $('#promoApply').addEventListener('click', () => {
    const code = $('#promoInput').value.trim().toUpperCase();
    const msg = $('#promoMsg');
    msg.hidden = false;
    if (PROMOS[code] || PROMOS[$('#promoInput').value.trim()]) {
      order.promo = PROMOS[code] || PROMOS[$('#promoInput').value.trim()];
      msg.className = 'promo-msg ok';
      msg.textContent = `✓ 兑换码已抵扣 ${money(order.promo)}`;
    } else {
      order.promo = 0;
      msg.className = 'promo-msg no';
      msg.textContent = '兑换码无效或已过期（试试 FANDAO20）';
    }
    renderReview();
  });

  function validateStep2() {
    const name = $('#fName').value.trim();
    const phone = $('#fPhone').value.trim();
    const addr = $('#fAddr').value.trim();
    const post = $('#fPost').value.trim();
    const msg = $('#step2Msg');
    if (!name || !phone || !addr || !post) {
      msg.hidden = false; msg.textContent = '请填写收货人、手机号、地址和邮编。';
      return false;
    }
    if (!/^\d{4}$/.test(post)) { msg.hidden = false; msg.textContent = '请输入有效的 4 位邮编。'; return false; }
    if (!ZONE.has(post)) { msg.hidden = false; msg.textContent = `邮编 ${post} 暂未覆盖配送，换个地址或加微信登记。`; return false; }
    msg.hidden = true;
    return true;
  }

  function renderReview() {
    const p = PRICING[order.plan];
    const startTxt = order.start === 'this' ? '本周一开始' : '下周一开始';
    const servTxt = order.serving === 2 ? '双人份 (×2)' : '单人份';
    const addr = `${$('#fAddr').value.trim()}, ${$('#fSuburb').value.trim()} ${$('#fPost').value.trim()}`;
    const rows = [
      ['套餐', `${p.label} · ${p.meals * order.serving} 餐`],
      ['份量', servTxt],
      ['起始', startTxt],
      ['配送', '工作日每天 · 18:00 前'],
      ['收货', `${$('#fName').value.trim()} · ${$('#fPhone').value.trim()}`],
      ['地址', addr],
    ];
    const note = $('#fNote').value.trim();
    if (note) rows.push(['备注', note]);
    $('#orderReview').innerHTML = rows.map(r => `<div class="orev__row"><span>${r[0]}</span><strong>${r[1]}</strong></div>`).join('');
    const totalEl = $('#finalTotal');
    if (order.promo > 0) {
      totalEl.innerHTML = `<span class="strike">${money(subtotal())}</span>${money(total())}`;
    } else {
      totalEl.textContent = money(total());
    }
  }

  // pay
  $('#payNow').addEventListener('click', () => {
    const btn = $('#payNow');
    btn.disabled = true; btn.textContent = '支付处理中…';
    setTimeout(() => {
      btn.disabled = false; btn.textContent = '确认支付';
      const p = PRICING[order.plan];
      const orderNo = 'FD' + Date.now().toString().slice(-8);
      const firstDay = order.start === 'this' ? '本周一' : '下周一';
      $('#doneSub').textContent = `订单号 ${orderNo}，我们会在${firstDay}送出第一餐。`;
      $('#doneCard').innerHTML = [
        ['套餐', `${p.label} · ${servingTxt()}`],
        ['共计', `${p.meals * order.serving} 餐`],
        ['首次配送', firstDay + ' · 18:00 前'],
        ['实付', money(total())],
      ].map(r => `<div class="orev__row"><span>${r[0]}</span><strong>${r[1]}</strong></div>`).join('');
      gotoStep('done');
      $$('.steps__item').forEach(i => i.classList.add('is-done'));
      toast('订阅成功 🎉');
    }, 1100);
  });
  function servingTxt() { return order.serving === 2 ? '双人份' : '单人份'; }

  // open order if URL has ?book=
  const params = new URLSearchParams(location.search);
  const book = params.get('book');
  if (book === 'weekly' || book === 'monthly') setTimeout(() => openOrder(book), 400);

  // deep-link: scroll to section if URL has a hash on load
  if (location.hash && location.hash.length > 1) {
    const target = location.hash;
    window.addEventListener('load', () => setTimeout(() => scrollTo(target), 120));
  }

})();

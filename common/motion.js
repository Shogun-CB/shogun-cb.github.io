/* ══ 사무라이 공통 움직임(2027-01-02, 어닝사무라이에서 고른 것을 쇼군 원칙으로) ══
   부르는 법: <script async src="https://shogun-cb.github.io/common/motion.js"></script>   이 저장소 안은 ../common/motion.js
     data-pop="#mdBack .mdbox"  hidden 으로 여닫는 팝업의 '바깥 안쪽'
     data-peek=".wr"            올리면 미리보기 카드가 뜰 칸. 칸에 data-k, 자료는 window.samuraiPeek(k) 가 준다
     data-find=".find"          검색칸과 결과 목록을 감싼 칸. 글을 치는 동안 뒤가 어두워진다(결과 목록이 아래로 뜨는 검색칸에만)
     data-glow=".wr,.fi"        마우스를 따라 밝은 칸이 미끄러질 줄들. 그 사이트의 :hover 배경은 html:not(.smo) 를 앞에 붙여 둔다
     data-view="#main"          누르면 내용이 통째로 바뀌는 칸. 안 적으면 아래 VIEW 에서 찾는다
     data-skip=".cell"          이 안의 차트는 움직이지 않는다
   원칙: 차트는 다 그려진 그대로 두고 나타나는 순간과 바뀌는 순간만 움직인다. 숫자와 눈금은 곧바로 보인다.
         이 파일을 못 받아도 사이트는 똑같이 돈다. 사이트 코드에서 이 파일을 부르거나 기다리지 않는다.
   꺼지는 때: 그림 찍는 프로그램(webdriver), '움직임 줄이기' 설정, 느린 기기(사양이 낮거나 재 보니 두 번 버벅임). 점검은 주소에 ?mo=1 */
(() => {
  if (window.samuraiMotion) return;
  const o = (document.currentScript || { dataset: {} }).dataset, N = navigator, weak = (N.hardwareConcurrency || 8) <= 2 || (N.deviceMemory || 8) <= 2;
  let ON = !N.webdriver && !weak && !matchMedia('(prefers-reduced-motion:reduce)').matches && !!Element.prototype.animate;
  const force = /[?&]mo=1/.test(location.search);
  if (force) ON = true;
  window.samuraiMotion = () => ({ on: ON, slow, played });
  let slow = 0, timing = 0;
  const played = { enter: 0, morph: 0, view: 0 };
  if (!ON) return;
  const E = 'cubic-bezier(.2,.8,.2,1)', R = document.documentElement;
  R.classList.add('smo');                                             // 움직임이 켜져 있다는 표시
  const safe = f => (...a) => { try { return f(...a); } catch (e) {} };      // 여기서 난 오류가 사이트로 번지지 않게

  /* 느린 기기 알아보기: 움직이는 0.35초 동안 장면 간격의 가운데 값이 40ms 를 넘는 일이 두 번이면 그 뒤로 끈다 */
  function watch() {
    if (timing) return;
    timing = 1;
    const d = [], t0 = performance.now();
    let p = t0;
    requestAnimationFrame(function f(n) {
      d.push(n - p); p = n;
      if (n - t0 < 350) return requestAnimationFrame(f);
      timing = 0;
      d.sort((a, b) => a - b);
      if (!document.hidden && d[d.length >> 1] > 40 && ++slow > 1 && !force) { ON = false; R.classList.remove('smo'); }
    });
  }

  /* ── 차트 ── */
  const big = r => r.width > 190 && r.height > 80, seen = r => r.bottom > 0 && r.top < innerHeight && r.right > 0 && r.left < innerWidth;
  const heavy = s => s.getElementsByTagName('*').length > 1400, skip = s => o.skip && s.closest(o.skip) || s.parentNode && s.parentNode.closest && s.parentNode.closest('svg');
  const parts = s => [...s.querySelectorAll('rect,path,polyline,circle,text')].filter(e => !e.closest('defs,clipPath,mask'));
  const line = e => { if (!/^(path|polyline)$/.test(e.tagName)) return false; const c = getComputedStyle(e); return c.fill === 'none' && c.stroke !== 'none' && +c.opacity > .05; };
  const tidy = e => { e.style.transformBox = e.style.transformOrigin = e.style.vectorEffect = ''; if (!e.getAttribute('style')) e.removeAttribute('style'); };
  const live = new WeakMap();
  const play = (e, k, t) => {                                          // 겹쳐 눌러도 마지막 것만 남는다
    const was = live.get(e), a = e.animate(k, t);
    live.set(e, a); if (was) was.cancel();
    a.onfinish = a.oncancel = () => { if (live.get(e) === a) { live.delete(e); tidy(e); } };
  };
  /* 막대 고르기: 투명한 누름칸과 배경은 빼고, 가장 많은 막대가 닿는 높이를 바닥으로 본다 */
  function bars(s, S) {
    const L = [], m = {};
    s.querySelectorAll('rect').forEach(e => {
      const r = e.getBoundingClientRect();
      if (r.width < 1.5 || r.width > S.width * .16 || r.height < .5 || e.closest('defs,clipPath,mask')) return;
      const c = getComputedStyle(e);
      if (c.fill === 'none' || /, 0\)$/.test(c.fill) || +c.opacity < .05 || +c.fillOpacity < .05 || c.visibility === 'hidden') return;
      L.push({ e, f: c.fill, x: r.left - S.left, y: r.top - S.top, w: r.width, h: r.height });
    });
    L.forEach(b => { for (const v of new Set([Math.round(b.y), Math.round(b.y + b.h)])) m[v] = (m[v] || 0) + 1; });
    let B = 0, n = 0;
    for (const v in m) if (m[v] > n) { n = m[v]; B = +v; }
    return { L, B, ok: L.length > 3 && n >= L.length * .3 };
  }
  function draw(e) {
    if (getComputedStyle(e).strokeDasharray !== 'none') return;         // 점선(예상치)은 그대로 둔다
    let n = 0;
    try { n = e.getTotalLength(); } catch (x) {}
    if (n > 20) play(e, [{ strokeDasharray: n + ' ' + n, strokeDashoffset: n }, { strokeDasharray: n + ' ' + n, strokeDashoffset: 0 }], { duration: 350, fill: 'backwards', easing: 'cubic-bezier(.3,.1,.3,1)' });
  }
  const enter = safe(s => {
    const S = s.getBoundingClientRect();
    if (!ON || !big(S) || heavy(s)) return true;
    const b = bars(s, S), wide = parts(s).filter(e => line(e) && e.getBoundingClientRect().width > S.width * .1);   // 재는 일을 먼저, 고치는 일은 나중에
    if (b.ok) b.L.forEach(r => {
      if (r.e.hasAttribute('transform')) return;
      r.e.style.transformBox = 'fill-box'; r.e.style.transformOrigin = '50% ' + (b.B - r.y) / r.h * 100 + '%';
      play(r.e, [{ transform: 'scaleY(0)' }, { transform: 'none' }], { duration: 240, delay: r.x / S.width * 110, fill: 'backwards', easing: E });
    });
    wide.forEach(draw);
    if (b.ok || wide.length) { played.enter++; watch(); return true; }
  });
  /* 같은 화면의 같은 자리에서는 한 번만. 마우스를 올려 다시 그리거나 새 숫자가 와서 갈아 끼운 차트는 움직이지 않는다 */
  let page = 0, press = -1, held0 = new Set();                            // press 마지막으로 누른 때, held0 그때 보이던 차트
  const done = new Map(), known = new WeakSet();
  const at = s => { let k = page + ''; for (let e = s; e && e !== document.body; e = e.parentElement) { let n = 0, p = e; while ((p = p.previousElementSibling)) n++; k += '.' + n; } return k; };
  /* 틀만 먼저 그려 두고 내용을 나중에 채우는 차트는, 채워질 때 다시 본다 */
  const first = (s, k) => { if (!big(s.getBoundingClientRect())) return; done.set(k, performance.now()); if (enter(s) !== true && s.getElementsByTagName('*').length < 12) { done.delete(k); known.delete(s); } };
  const io = new IntersectionObserver(L => L.forEach(x => {
    if (!x.isIntersecting) return;
    io.unobserve(x.target);
    const k = at(x.target);
    if (ON && !done.has(k)) first(x.target, k);
  }), { threshold: .01 });
  const meet = (s, old) => {
    if (known.has(s)) return;
    known.add(s);
    if (skip(s)) return;
    const r = s.getBoundingClientRect(), k = at(s), now = performance.now();
    /* 눌러서 새로 그린 차트는 같은 자리라도 새것이다. 누를 때 보이던 것은 아래 morph 가 잇는다 */
    if (!old && now - press < 3000 && done.get(k) < press && !held0.has(k)) done.delete(k);
    if (big(r) && seen(r)) { if (!done.has(k)) { if (old) done.set(k, now); else first(s, k); } }      // 보이는 자리는 그리기 전에 바로, 이미 떠 있던 것은 그대로
    else io.observe(s);
  };
  const all = old => document.querySelectorAll('svg').forEach(s => meet(s, old));
  new MutationObserver(safe(M => {
    if (!ON) return;
    for (const m of M) for (const n of m.addedNodes) {
      if (n.nodeType !== 1) continue;
      if (n.ownerSVGElement) { const s = n.ownerSVGElement; if (!known.has(s)) { known.add(s); queueMicrotask(() => { known.delete(s); meet(s); }); } } else if (n.localName === 'svg') meet(n); else if (n.firstElementChild) for (const s of n.getElementsByTagName('svg')) meet(s);
    }
  })).observe(R, { childList: true, subtree: true });
  all(1);
  addEventListener('hashchange', () => page++, true);

  /* ── 기간을 끌거나 단추를 누르면: 같은 날짜끼리 짝을 지어 옛 자리에서 새 자리로 이어진다(0.38초) ── */
  /* 날짜 글자를 한 꼴로 읽는다. 기간을 바꾸면 '26년' '4월' 이 '26.04' 로 바뀌어 적히는 차트도 짝이 맞게. Y 는 앞에 나온 해 */
  const ym = (y, m) => String(y).slice(-2) + '-' + (m || '1').padStart(2, '0');
  function day(x, Y) {
    let m;
    if (/^(?:[1-4]Q|[12]H)\d{2}E?$|^\d{1,2}\/\d{1,2}$/.test(x)) return x;
    if ((m = x.match(/^(\d{2}|\d{4})년(?: ?(\d{1,2})월)?$/) || x.match(/^'?(\d{2}|\d{4})[.\/-](\d{1,2})$/) || x.match(/^((?:19|20)\d{2})$/))) { Y.y = m[1]; return ym(m[1], m[2]); }
    return Y.y && (m = x.match(/^(\d{1,2})월$/)) ? ym(Y.y, m[1]) : null;
  }
  /* 범례를 끄고 켜면 남은 선이 새 눈금 자리로 옮겨 간다. 선은 색으로, 점과 숫자는 색과 가로 자리(숫자는 글자까지)로 짝을 짓는다 */
  const PATH = window.CSS && CSS.supports && CSS.supports('d', 'path("M0 0")'), shape = d => d.replace(/[-\d.,\s]+/g, ''), nums = d => (d.match(/-?[\d.]+/g) || []).length;
  function lines(s) {
    const m = new Map(), n = {};
    s.querySelectorAll('path').forEach(e => {
      if (e.closest('defs,clipPath,mask')) return;
      const c = getComputedStyle(e);
      if (c.fill !== 'none' || c.stroke === 'none' || c.strokeDasharray !== 'none') return;
      const i = n[c.stroke] = (n[c.stroke] || 0) + 1;
      m.set(c.stroke + i, { e, d: e.getAttribute('d') || '' });
    });
    return m;
  }
  /* 점과 숫자: 첫 날짜와 끝 날짜 사이 어디쯤인지로 자리를 읽는다. 범례를 끄면 오른쪽 여백이 달라져 그림 폭이 바뀌는 차트도 짝이 맞게 */
  function dots(s, S, l) {
    const m = s.getScreenCTM(), X = [...l.values()], lo = Math.min(...X), w = Math.max(...X) - lo;
    if (!m || !(w > 0)) return [];
    return [...s.querySelectorAll('circle,text')].filter(e => !e.hasAttribute('transform') && !e.closest('[transform]')).map(e => {
      const x = m.a * (e.getAttribute('cx') || e.getAttribute('x')) + m.e - S.left, y = m.d * (e.getAttribute('cy') || e.getAttribute('y'));
      return { e, x, y, z: m.a || 1, k: e.tagName + getComputedStyle(e).fill + Math.round((x - lo) / w * 300) + (e.tagName === 'text' ? e.textContent : '') };
    });
  }
  function shot(s) {
    const S = s.getBoundingClientRect(), l = new Map();
    const Y = {};
    s.querySelectorAll('text').forEach(t => { const x = day(t.textContent.trim(), Y); if (x && !l.has(x)) { const r = t.getBoundingClientRect(); l.set(x, r.left + r.width / 2 - S.left); } });
    return { s, b: bars(s, S), l, L: lines(s), T: new Map(dots(s, S, l).map(o => [o.k, o])), d: [...s.querySelectorAll('path,polyline')].slice(0, 60).map(e => e.getAttribute('d') || e.getAttribute('points')).join('|') };
  }
  const same = (a, b) => a.d === b.d && a.b.L.length === b.b.L.length && a.b.L.every((r, i) => { const q = b.b.L[i]; return Math.abs(r.x - q.x) + Math.abs(r.h - q.h) + Math.abs(r.w - q.w) < 1.5; });
  function morph(s, p, n) {
    const S = s.getBoundingClientRect(), c = [...n.l.keys()].filter(k => p.l.has(k)), T = { duration: 380, easing: E };
    let M = null;
    if (c.length > 1) {
      const u = c[0], v = c[c.length - 1], a = (p.l.get(v) - p.l.get(u)) / (n.l.get(v) - n.l.get(u));
      if (a > 0 && isFinite(a)) M = x => p.l.get(u) + (x - n.l.get(u)) * a;
    }
    if (!M) return enter(s);
    const moved = Math.abs(M(0)) > 2 || Math.abs(M(S.width) - S.width) > 2, mine = new Set(), nth = {}, todo = [];
    if (n.b.ok) n.b.L.forEach(r => {
      mine.add(r.e);
      if (r.e.hasAttribute('transform')) return;
      const cx = r.x + r.w / 2, g = Math.round(cx), z = nth[g] = (nth[g] ?? -1) + 1;
      const near = p.b.L.filter(v => Math.abs(v.x + v.w / 2 - M(cx)) < Math.max(3, v.w * .45)), like = near.filter(v => v.f === r.f);
      const q = (like[z] ? like : near.filter(v => Math.min(Math.abs(v.y - p.b.B), Math.abs(v.y + v.h - p.b.B)) < 2).sort((a, b) => a.h - b.h))[z];
      const x = M(r.x), w = M(r.x + r.w) - x, y = q ? q.y : r.y, h = q ? q.h : r.h;
      if (Math.abs(x - r.x) + Math.abs(y - r.y) + Math.abs(w - r.w) + Math.abs(h - r.h) < 1) return;
      let k = 1;
      try { k = r.w / r.e.getBBox().width || 1; } catch (e) {}
      todo.push(() => {
        r.e.style.transformBox = 'fill-box'; r.e.style.transformOrigin = '0 0';
        play(r.e, [{ transform: `translate(${(x - r.x) / k}px,${(y - r.y) / k}px) scale(${w / r.w},${h / r.h})` }, { transform: 'none' }], T);
      });
    });
    const P = parts(s);
    if (!moved || c.length === n.l.size && c.length === p.l.size) {          // 기간은 그대로고 선만 바뀐 것
      if (p.d !== n.d) {
        n.L.forEach(({ e, d }, k) => {
          const q = p.L.get(k);
          if (q && q.d === d || e.getBoundingClientRect().width < S.width * .1) return;
          if (q && PATH && shape(q.d) === shape(d) && nums(q.d) === nums(d)) todo.push(() => e.animate([{ d: `path("${q.d}")` }, { d: `path("${d}")` }], T));
          else todo.push(() => draw(e));
        });
        n.T.forEach((a, k) => { const q = p.T.get(k); if (q && Math.abs(q.x - a.x) + Math.abs(q.y - a.y) > .7) todo.push(() => a.e.animate([{ translate: `${(q.x - a.x) / a.z}px ${(q.y - a.y) / a.z}px` }, { translate: '0px 0px' }], T)); });
      }
    }
    else {
      const X = [...n.l.values()], lo = Math.min(...X) - 12, hi = Math.max(...X) + 12, m = s.getScreenCTM(), z = m ? m.a : 1;
      P.forEach(e => {
        if (mine.has(e) || e.tagName === 'rect') return;
        const r = e.getBoundingClientRect(), x = r.left - S.left, cx = x + r.width / 2;
        if (cx < lo || cx > hi || !r.width && !r.height) return;
        if (e.tagName === 'text' || e.tagName === 'circle' || r.width < S.width * .04) return todo.push(() => play(e, [{ translate: (M(cx) - cx) / z + 'px 0px' }, { translate: '0px 0px' }], T));
        let B; try { B = e.getBBox(); } catch (_) { return; }
        if (e.hasAttribute('transform') || !B.width) return;
        const k = r.width / B.width, a = M(x), w = (M(x + r.width) - a) / r.width;
        todo.push(() => {
          e.style.transformBox = 'fill-box'; e.style.transformOrigin = '0 0'; e.style.vectorEffect = 'non-scaling-stroke';
          play(e, [{ transform: `translate(${(a - x) / k}px,0) scaleX(${w})` }, { transform: 'none' }], T);
        });
      });
    }
    todo.forEach(f => f());
    if (todo.length) { played.morph++; watch(); }
  }
  let shots = new Map(), later = 0;
  const GO = 'a[href],nav button,[role=tab]';                          // 화면을 통째로 바꾸는 것. 새 화면의 차트는 처음 나타나는 것으로 본다
  addEventListener('pointerdown', safe(e => {
    shots = new Map(); clearTimeout(later);
    const t = e.target;
    press = performance.now(); held0 = new Set();
    if (!ON || !t.closest || t.closest(GO) || !t.closest('svg,button,label,select,input,[role],[data-i],[data-k]')) return;
    const max = e.pointerType === 'mouse' ? 6 : 3;                      // 손가락은 화면을 내리려는 것일 때가 많아 덜 잰다
    for (const s of document.querySelectorAll('svg')) {
      if (shots.size >= max) break;
      const r = s.getBoundingClientRect();
      if (big(r) && seen(r) && !heavy(s) && !skip(s)) { const k = at(s); held0.add(k); shots.set(k, shot(s)); }
    }
  }), true);
  addEventListener('pointercancel', () => { shots = new Map(); }, true);
  function chase() {
    clearTimeout(later);
    const H = shots;
    let t = 0;
    (function go() {
      if (!ON || H !== shots || !H.size) return;
      const P = new Map();
      for (const s of document.querySelectorAll('svg')) if (!skip(s)) { const r = s.getBoundingClientRect(); if (big(r) && seen(r)) P.set(at(s), s); }
      for (const [k, p] of H) {
        const s = P.get(k);
        if (!s) continue;
        try { const n = shot(s); if (!same(p, n)) { H.delete(k); morph(s, p, n); } } catch (_) { H.delete(k); }
      }
      if (H.size && t++ < 6) later = setTimeout(go, t < 3 ? 16 : 90);
    })();
  }
  for (const n of ['pointerup', 'click', 'dblclick']) addEventListener(n, e => {
    if (n === 'click' && e.target.closest && e.target.closest(GO)) page++;
    if (ON && shots.size) setTimeout(chase, 0);
  }, true);

  /* ── 화면 넘김: 탭이나 회사를 누르면 새 화면이 가운데서 살짝 커지며 뜬다. 뒤로 갈 때는 밝아지기만 한다 ──
     옛 화면을 남겨 겹치거나 날아가게 하지 않는다. 칸이 정말 바뀐 것을 보고 나서, 화면에 그려지기 전에 시작한다 */
  const VIEW = (o.view || '#pop.on .wrap,[role=tabpanel][data-state=active],#main').split(',');
  const view = () => { for (const q of VIEW) for (const e of document.querySelectorAll(q)) if (e.firstElementChild && e.getClientRects().length) return e; };
  let sign = null, turn = 0, rising = null;
  const look = safe((back, tab) => {
    if (!ON) return;
    const v0 = sign || [view(), 0];
    if (!sign) { v0[1] = v0[0] && v0[0].firstElementChild; sign = v0; }
    const me = ++turn;
    let n = 0;
    requestAnimationFrame(function f() {
      if (me !== turn) return;
      const v = view();
      if (v && (v !== v0[0] || tab && v.firstElementChild !== v0[1])) {
        sign = null; turn++;
        if (v0[0] && v0[0].closest('#pop') && !v.closest('#pop')) back = true;                     // 회사 창을 닫고 돌아오는 것
        if (rising) rising.cancel();
        v.style.transformOrigin = '50% ' + (innerHeight * .4 - v.getBoundingClientRect().top) + 'px';
        const a = rising = v.animate(back ? [{ opacity: 0 }, { opacity: 1 }] : [{ opacity: 0, transform: 'scale(.98)' }, { opacity: 1, transform: 'none' }], { duration: back ? 180 : 240, easing: E });
        a.onfinish = a.oncancel = () => { if (rising === a) { rising = null; v.style.transformOrigin = ''; } };
        played.view++;
        return watch();
      }
      if (n++ < 30) requestAnimationFrame(f); else sign = null;
    });
  });
  addEventListener('click', e => { const t = e.target; if (e.isTrusted || force) look(0, !!(t.closest && t.closest(GO))); }, true);
  addEventListener('mousedown', e => { if (e.target.closest && e.target.closest('[role=tab]')) look(0, 1); }, true);      // 누르는 순간 바뀌는 탭
  let popped = 0;
  addEventListener('popstate', () => { if (performance.now() - press > 400) popped = performance.now(); look(performance.now() - popped < 60, 1); }, true);
  addEventListener('hashchange', () => look(performance.now() - popped < 120, 1), true);

  const ready = f => document.readyState === 'loading' ? addEventListener('DOMContentLoaded', f) : f();
  /* ── 팝업: 가운데에서 살짝 떠오르며 열리고, 가라앉으며 닫힌다 ── */
  if (o.pop) ready(safe(() => {
    const md = document.querySelector(o.pop), back = md && md.closest('[hidden]') || md && md.parentElement;
    if (!md) return;
    let was = back.hidden, out = null, show = 'flex';
    const end = () => { if (!out) return; const a = out; out = null; back.style.removeProperty('display'); back.style.removeProperty('pointer-events'); a.forEach(x => x.cancel()); };
    new MutationObserver(() => {
      if (back.hidden === was) return;
      was = back.hidden;
      end();
      if (!ON) return;
      if (!was) {
        show = getComputedStyle(back).display;
        md.animate([{ transform: 'translateY(26px) scale(.955)', opacity: 0 }, { opacity: 1, offset: .6 }, { transform: 'none', opacity: 1 }], { duration: 340, easing: E });
        back.animate([{ backgroundColor: 'rgba(6,10,14,0)' }, {}], { duration: 240 });
        watch();
      } else {
        const t = { duration: 170, easing: 'ease-in', fill: 'forwards' };
        back.style.setProperty('display', show, 'important'); back.style.setProperty('pointer-events', 'none');
        out = [md.animate([{}, { transform: 'translateY(20px) scale(.965)', opacity: 0 }], t), back.animate([{}, { backgroundColor: 'rgba(6,10,14,0)' }], t)];
        const a = out;
        a[0].onfinish = () => { if (out === a) end(); };
      }
    }).observe(back, { attributes: true, attributeFilter: ['hidden'] });
  }));

  /* ── 검색 집중: 글을 치는 동안 검색칸만 밝고 뒤는 어둡다. 폰은 결과가 화면을 거의 채워 쓰지 않는다 ── */
  const css = t => document.head.append(Object.assign(document.createElement('style'), { textContent: t }));
  if (o.find) ready(() => {
    css(`.smDim { position:fixed; inset:0; z-index:58; background:#05080bb0; opacity:0; pointer-events:none; transition:opacity .2s; } .smDim.on { opacity:1; } .smTop { position:relative; z-index:59 !important; }`);
    const dim = document.createElement('div');
    let box = null, t = 0;
    dim.className = 'smDim';
    const off = () => { dim.classList.remove('on'); const b = box; box = null; clearTimeout(t); t = setTimeout(() => { if (b && b !== box) b.classList.remove('smTop'); }, 220); };
    const on = safe(e => {
      const b = e.target.closest && e.target.closest(o.find);
      if (!b || !ON || innerWidth < 700 || !e.target.matches('input')) return;
      if (!e.target.value.trim()) return box && off();
      if (b === box && dim.isConnected) return;
      box = b; b.classList.add('smTop'); b.parentNode.append(dim); dim.offsetWidth; dim.classList.add('on');
    });
    addEventListener('input', on, true); addEventListener('focusin', on);
    addEventListener('focusout', e => { if (box && box.contains(e.target)) off(); });
    addEventListener('hashchange', () => box && off());
    addEventListener('keydown', e => { if (box && (e.key === 'Enter' || e.key === 'Escape')) off(); }, true);
  });

  /* ── 따라오는 불빛: 밝은 칸이 마우스를 따라 미끄러진다 ── */
  if (o.glow) ready(() => {
    css(`.smGlow { position:fixed; z-index:60; left:0; top:0; pointer-events:none; background:#ffffff12; box-shadow:inset 3px 0 #FFCB05; opacity:0; transition:transform .2s ${E}, width .2s ${E}, height .2s ${E}, opacity .15s; } .smGlow.on { opacity:1; } .smGlow.jump { transition:opacity .15s; }`);
    const g = document.createElement('div');
    let cur = null;
    g.className = 'smGlow'; document.body.append(g);
    const put = jump => {
      if (!cur || !cur.isConnected || !ON) { cur = null; return g.classList.remove('on'); }
      const r = cur.getBoundingClientRect();
      g.classList.toggle('jump', jump);
      g.style.width = r.width + 'px'; g.style.height = r.height + 'px'; g.style.transform = `translate(${r.left}px,${r.top}px)`;
      if (jump) g.offsetWidth;
      g.classList.add('on');
    };
    document.addEventListener('pointerover', e => { if (e.pointerType !== 'mouse') return; const c = e.target.closest(o.glow), was = cur; if (c === cur && c) return; cur = c; put(!was); });
    R.addEventListener('pointerleave', () => { cur = null; put(); });
    addEventListener('scroll', () => cur && put(true), { passive: true, capture: true });
    addEventListener('click', () => setTimeout(() => { cur = null; put(); }, 0), true);
    addEventListener('input', () => { cur = null; put(); }, true);
  });

  /* ── 미리보기 카드: 마우스는 올리고 0.3초, 폰은 꾹 누르기 ── */
  if (o.peek) ready(safe(() => {
    const card = document.createElement('div'), st = document.createElement('style');
    card.id = 'pkCard';
    st.textContent = `#pkCard { position:fixed; z-index:70; font-family:'42dot Sans',sans-serif; left:0; top:0; width:344px; box-sizing:border-box; padding:14px 18px 12px; background:#1b232c; border:1px solid #43525f; box-shadow:0 18px 50px #000b; color:#fff;
  letter-spacing:-.02em; opacity:0; visibility:hidden; transform:translateY(8px); pointer-events:none; transition:opacity .14s, transform .24s ${E}, visibility 0s .14s; }
#pkCard.on { opacity:1; visibility:visible; transform:none; transition:opacity .14s, transform .24s ${E}; }
#pkCard h4 { margin:0 0 8px; font-size:21px; font-weight:800; line-height:1.3; }
#pkCard dl { display:flex; gap:20px; margin:0 0 10px; } #pkCard dt { font-size:15px; font-weight:600; color:#c3ced7; } #pkCard dd { margin:0; font-size:23px; font-weight:800; white-space:nowrap; } #pkCard dd small { margin-left:4px; font-size:14px; font-weight:600; }
#pkCard ul { display:flex; gap:5px; margin:0; padding:0; list-style:none; } #pkCard li { flex:1; display:flex; flex-direction:column; justify-content:flex-end; height:98px; text-align:center; }
#pkCard li i { display:block; background:#5B9BD5; transform-origin:50% 100%; animation:pkUp .3s ${E} backwards; } #pkCard li i.l { background:#FFCB05; } #pkCard li span { margin-top:4px; font-size:13px; font-weight:700; }
@keyframes pkUp { from { transform:scaleY(0); } }`;
    document.head.append(st); document.body.append(card);
    let tm = 0, cur = null, held = 0;
    const hide = () => { clearTimeout(tm); cur = null; card.classList.remove('on'); }, esc = s => String(s).replace(/[&<>"]/g, c => '&#' + c.charCodeAt(0) + ';');
    const num = x => Math.abs(x) >= 10 ? Math.round(x).toLocaleString() : (Math.round(x * 10) / 10).toString(), pct = x => x == null || !isFinite(x) ? '–' : Math.round(x * 100) + '%';
    const show = a => Promise.resolve(window.samuraiPeek && window.samuraiPeek(a.dataset.k)).then(f => {       // {name, cur, points:[[분기, 매출, 영업이익]…]}
      if (cur !== a || !f || !f.points) return;
      const A = f.points.filter(p => p[1] != null), P = A.slice(-8);
      if (P.length < 2) return;
      const p = P[P.length - 1], lab = String(p[0]), ago = lab.replace(/\d\d(?=E?$)/, y => String(+y - 1).padStart(2, '0')), q = ago !== lab && A.find(x => x[0] === ago);
      const U = f.cur === 'JPY' ? [1e9, 'bil JPY'] : [1e6, 'mil ' + (f.cur || 'USD')], top = Math.max(...P.map(x => x[1]));
      card.innerHTML = '<h4>' + esc(f.name) + '</h4><dl><div><dt>' + esc(lab) + ' 매출</dt><dd>' + num(p[1] / U[0]) + '<small>' + esc(U[1]) + '</small></dd></div><div><dt>YoY</dt><dd>' + pct(q && q[1] > 0 ? p[1] / q[1] - 1 : null) +
        '</dd></div><div><dt>OPM</dt><dd>' + pct(p[2] != null && p[1] ? p[2] / p[1] : null) + '</dd></div></dl><ul>' +
        P.map((x, i) => '<li><i style="height:' + Math.max(2, x[1] / top * 76) + 'px;animation-delay:' + i * 18 + 'ms"' + (i === P.length - 1 ? ' class="l"' : '') + '></i><span>' + esc(x[0]) + '</span></li>').join('') + '</ul>';
      const r = a.getBoundingClientRect(), h = card.offsetHeight, w = card.offsetWidth;
      let x = r.right + 10;
      if (x + w > innerWidth - 8) x = r.left - w - 10;
      if (x < 8) x = Math.max(8, (innerWidth - w) / 2);
      card.style.left = x + 'px'; card.style.top = Math.max(8, Math.min(r.top - 20, innerHeight - h - 8)) + 'px';
      card.classList.add('on'); if (held) held = 2;
    }).catch(() => {});
    document.addEventListener('pointerover', e => {
      if (e.pointerType !== 'mouse') return;
      const a = e.target.closest(o.peek);
      if (a === cur) return;
      hide();
      if (a && ON) { cur = a; tm = setTimeout(show, 300, a); }
    });
    document.addEventListener('pointerdown', e => {
      held = 0; hide();
      const a = ON && e.pointerType !== 'mouse' && e.target.closest(o.peek);
      if (a) { cur = a; tm = setTimeout(() => { held = 1; show(a); }, 420); }
    });
    for (const n of ['pointerup', 'pointercancel']) document.addEventListener(n, e => { if (e.pointerType !== 'mouse') hide(); });
    document.addEventListener('contextmenu', e => { if (held && card.classList.contains('on')) e.preventDefault(); });
    addEventListener('click', e => { if (held === 2) { e.preventDefault(); e.stopImmediatePropagation(); } held = 0; hide(); }, true);
    addEventListener('scroll', hide, { passive: true, capture: true });
  }));
})();

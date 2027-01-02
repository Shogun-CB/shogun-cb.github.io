// 첫 화면 카드에 넣을 그림: 각 사무라이의 실제 화면을 찍는다.  node tools/shots.mjs <저장할 폴더> [이름...]
// 이름.jpg 는 PC 카드, 이름-m.jpg 는 폰 카드. 못 찍은 것은 저장하지 않아 예전 그림이 남고, 작업은 실패로 끝난다(메일이 온다).
import {createRequire} from 'module';
import fs from 'fs';
const {chromium} = createRequire(import.meta.url)('playwright');
const [dir = 'shots', ...only] = process.argv.slice(2);
const E = 'https://cbturbomax.github.io/', H = process.env.HUB || 'https://shogun-cb.github.io/';   // 올리기 전 화면은 HUB 에 그 주소를 넣어 찍는다
const BIG = 2.5, SMALL = 2.2, PHONE = 1.28;       // 그림의 가로:세로. index.html 의 aspect-ratio 와 같게 둔다

/* w 화면 너비(phone 이면 폰 화면)  k 배율  r 가로:세로  at 왼쪽 위로 삼을 곳  to 오른쪽 끝으로 삼을 곳(없으면 at)
   pad [위, 옆] 여백  prep 찍기 전에 화면에서 할 일  cut 아래 끝에 걸리면 숨길 것(글자가 반만 보이지 않게) */
const quarter = () => [...document.querySelectorAll('button')].find(b => b.textContent.trim() === '분기별').click();
const S = {
  earn: {url: E + 'Earning-Samurai-Calendar/', ready: '#cal .chip', cut: '.chip,.dsec,.more',
    pc: {w: 1420, k: 1.2, r: BIG, at: '#feed', pad: [14, 14]},
    // 폰은 오늘과 그다음 날 두 칸만. 오늘이 없으면(주말) 월·화
    m: {w: 1420, k: 1.9, r: 2, at: '#shot0', to: '#shot1', pad: [0, 0], prep: () => {
      const d = [...document.querySelectorAll('#cal .day')], i = Math.max(0, Math.min(d.length - 2, d.findIndex(e => e.classList.contains('today'))));
      d[i].id = 'shot0'; d[i + 1].id = 'shot1';
    }}},
  screen: {url: E + 'Screening-Samurai/', ready: '#watch .wr', cut: '.wr',
    pc: {w: 1130, k: 1.6, r: BIG, at: '#watch', pad: [6, 12]},             // 카드 두 줄이 되는 너비
    m: {w: 390, phone: 1, k: 1.85, r: PHONE, at: '#watch', pad: [2, 4]}},
  // '분기 실적' 칸. 위의 칸은 접고, 이익률 선을 건너뛰어 제목 바로 아래에 매출 막대와 YoY 가 오게 한다
  key: {url: H + 'keychart-samurai/#jp-7806', ready: 'section:has(h2:text-is("분기 실적")) svg rect', cut: '#shot0 svg text', prep: () => {
      const s = [...document.querySelectorAll('section')].find(e => e.querySelector('h2')?.textContent.trim() === '분기 실적');
      s.id = 'shot0'; for (let e = s; (e = e.previousElementSibling);) e.style.display = 'none';
      const v = s.querySelector('svg'), b = v.getBoundingClientRect(), r = [...v.querySelectorAll('rect')].map(e => e.getBoundingClientRect()).filter(q => q.width > 4 && q.height > 20 && q.height < b.height * .6);
      const y = Math.min(...r.map(q => q.top)) - 24;
      v.querySelectorAll('text').forEach(e => { if (e.getBoundingClientRect().top < y) e.style.visibility = 'hidden'; });
      v.style.marginTop = b.top - y + 'px'; v.parentNode.style.overflow = 'hidden';
    },
    pc: {w: 900, k: 1.5, r: SMALL, at: '#shot0', pad: [0, 0]},
    m: {w: 400, phone: 1, k: 1.8, r: PHONE, at: '#shot0', pad: [0, 0]}},
  tech: {url: 'https://shogun-cb.github.io/tech-samurai/#lead', ready: 'table td', cut: 'tr',
    // 가장 최근 주가 맨 아래라, 오래된 주를 접어 최근 n주만 남긴다
    prep: n => {
      const t = [...document.querySelectorAll('table')].find(e => e.offsetWidth), r = [...t.tBodies[0].rows];
      const week = r.filter(e => /^\d+\/\d+$/.test(e.cells[0].textContent.trim())).slice(-n);
      r.forEach(e => { if (!week.includes(e)) e.style.display = 'none'; });
    },
    pc: {w: 780, n: 8, k: 1.55, r: SMALL, at: 'table', pad: [6, 16]},
    m: {w: 400, phone: 1, n: 7, k: 1.8, r: PHONE, at: 'table', pad: [6, 6]}},
  exp: {url: E + 'Export-Samurai/samyang/', ready: '.panel svg rect', cut: '.subt,.rpc+.subt~*', prep: quarter,
    // 차트가 납작해서, 왼쪽 옛날 해를 잘라 내고 카드 높이만큼 키운다
    pc: {w: 1100, k: 1.1, r: SMALL, at: '.vq .ctitle', pad: [8, 18], after: () => {
      const box = document.querySelector('.vq .rpc'), v = box.querySelector('svg'), b = v.getBoundingClientRect(), want = b.width / 2.42;
      const q = [...v.querySelectorAll('text')].filter(t => /^\dQ\d\d/.test(t.textContent)).map(t => { const r = t.getBoundingClientRect(); return [t.textContent, r.left - b.left, r.right - b.left]; });
      const cut = q.flatMap(([n, l], i) => i && n[0] === '1' ? [(q[i - 1][2] + l) / 2] : []);
      const z = c => b.width / (b.width - c), c = cut.sort((x, y) => Math.abs(b.height * z(x) - want) - Math.abs(b.height * z(y) - want))[0];
      if (c) { box.style.overflow = 'hidden'; v.style.cssText = `width:${b.width * z(c)}px;height:${b.height * z(c)}px;max-width:none;margin-left:${-c * z(c)}px`; }
    }},
    // 폰 화면은 세 해씩 나눠 그리므로 제목과 가장 최근 줄만 남긴다
    m: {w: 400, phone: 1, k: 1.8, r: PHONE, at: '.vq .ctitle', pad: [10, 8], after: () => {
      const r = []; for (let e = document.querySelector('.vq .ctitle').nextElementSibling; e && !e.matches('.subt'); e = e.nextElementSibling) if (e.matches('.row')) r.push(e);
      r.slice(0, -1).forEach(e => e.style.display = 'none');
      for (let e = document.querySelector('.vq .subt'); e; e = e.nextElementSibling) e.style.visibility = 'hidden';
    }}},
  beauty: {url: E + 'Beauty-Samurai/', ready: '.card svg path', cut: '.card svg text',
    pc: {w: 820, k: 1.5, r: SMALL, at: '.card h2', pad: [10, 18], prep: () => [...document.querySelectorAll('label,button')].find(e => e.textContent.trim() === '1년')?.click()},
    m: {w: 400, phone: 1, k: 1.8, r: PHONE, at: '.card h2', pad: [8, 8]}},
  guru: {url: H + 'guru-samurai/', ready: '.bv i', cut: '.bv,.bf h4',         // 이번 분기에 여럿이 사고판 종목
    pc: {w: 900, k: 1.6, r: SMALL, at: '.bf', pad: [6, 14]},
    m: {w: 400, phone: 1, k: 1.8, r: PHONE, at: '.bf', pad: [6, 4]}},
  bio: {url: H + 'bio-samurai/#aipipe', ready: '.pt .tk i', cut: 'tr',        // AI 신약 임상 일정. 위의 차트는 접는다
    prep: () => { for (let e = document.querySelector('.pl'); (e = e.previousElementSibling);) e.style.display = 'none'; },
    pc: {w: 900, k: 1.6, r: SMALL, at: '.pt', pad: [6, 14]},
    m: {w: 400, phone: 1, k: 1.8, r: PHONE, at: '.pt', pad: [4, 4]}},
  consumer: {url: H + 'consumer-samurai/', ready: '.card svg path', cut: '.card svg text',
    pc: {w: 900, k: 1.5, r: SMALL, at: '.card h2', pad: [10, 18]},
    m: {w: 400, phone: 1, k: 1.8, r: PHONE, at: '.card h2', pad: [8, 8]}},
  hire: {url: H + 'hiring-samurai/#l', ready: '.c svg', cut: '.c', // 첫 탭이 업종별이라 상장 탭(#l)을 바로 연다
    pc: {w: 450, phone: 1, k: 1.9, r: BIG, at: '.co', pad: [4, 8]},         // 맨 위 회사 둘을 크게
    m: {w: 440, phone: 1, k: 1.7, r: PHONE, at: '.co', pad: [4, 8]}},
  // 가장 최근 분기 1~10위만 남긴다
  misc: {url: H + 'misc-samurai/japan-trend/', ready: '.top li', cut: '.top li', prep: () => {
      document.querySelectorAll('main > section').forEach(s => { if (!s.querySelector('.top')) s.style.display = 'none'; });
      document.querySelector('.qp').style.display = 'none';
    },
    pc: {w: 900, k: 1.6, r: BIG, at: '.top', pad: [0, 8]},
    m: {w: 400, phone: 1, k: 1.8, r: PHONE, at: '.top', pad: [0, 4]}},
  tw: {url: E + 'Taiwan-Samurai/', ready: '.cbox svg',
    pc: {w: 1380, k: 2.2, r: SMALL, at: '.cbox', to: '#shot1', pad: [6, 8], prep: () => {
      const c = document.querySelectorAll('.cbox'); c[1].id = 'shot1'; c[2].style.visibility = 'hidden';   // 앞의 두 장만
      document.querySelectorAll('.cbiz').forEach(e => e.style.visibility = 'hidden');
    }},
    m: {w: 340, phone: 1, cut: '.cbiz', k: 2.1, r: PHONE, at: '.cbox', pad: [0, 0]}},
  trend: {url: 'https://trend-samurai-production.up.railway.app/', ready: 'table.mx .mxrow', cut: 'tr',
    pc: {w: 1260, k: 2.1, r: SMALL, at: 'table.mx', to: 'table.mx th:nth-child(6)', pad: [2, 8]},
    m: {w: 400, phone: 1, k: 2.3, r: PHONE, at: 'table.mx', to: 'table.mx th:nth-child(6)', pad: [3, 0]}},
};

async function shot(b, name, kind) {
  const s = S[name], c = {...s, ...s[kind]}, file = `${dir}/${name}${kind === 'm' ? '-m' : ''}.jpg`, tmp = file + '.tmp';
  const ctx = await b.newContext({viewport: {width: c.w, height: 1400}, isMobile: !!c.phone, hasTouch: !!c.phone,
    deviceScaleFactor: c.k, locale: 'ko-KR', timezoneId: 'Asia/Seoul', colorScheme: 'dark', reducedMotion: 'reduce'});
  try {
    const p = await ctx.newPage();
    await p.goto(c.url, {waitUntil: 'domcontentloaded', timeout: 60000});
    await p.locator(c.ready).filter({visible: true}).first().waitFor({timeout: 60000});
    await p.waitForTimeout(3000);
    for (const f of [c.prep, c.after]) if (f) { await p.evaluate(f, c.n); await p.waitForTimeout(1200); }
    await p.evaluate(() => document.fonts.ready);
    const box = await p.evaluate(({at, to, r, cut, pad}) => {
      const see = q => [...document.querySelectorAll(q)].map(e => [e, e.getBoundingClientRect()]).filter(([, b]) => b.width > 20 && b.height > 6);
      const a = see(at)[0]?.[1], z = to ? see(to)[0]?.[1] : a;
      if (!a || !z) return null;
      const x = a.left + scrollX - pad[1], y = a.top + scrollY - pad[0], w = z.right + scrollX + pad[1] - x, end = y + w / r;
      for (const [e, b] of see(cut)) if (b.top + scrollY < end && b.bottom + scrollY > end + 1) e.style.visibility = 'hidden';
      let n = 0;                                    // 찍을 자리에 보이는 글자 수. 빈 화면이나 오류 화면을 올리지 않으려고 센다
      for (const tw = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); tw.nextNode();) {
        const t = tw.currentNode.nodeValue.trim(), e = tw.currentNode.parentElement, g = t && e.getBoundingClientRect();
        if (g && g.width && g.top + scrollY >= y && g.top + scrollY < end && getComputedStyle(e).visibility === 'visible') n += t.length;
      }
      return {n, clip: {x, y, width: w, height: w / r}};
    }, {at: c.at, to: c.to, r: c.r, cut: c.cut, pad: c.pad});
    if (!box) throw Error('찍을 자리를 못 찾음 ' + c.at);
    if (box.n < 40) throw Error(`글자가 ${box.n}자뿐`);
    if (box.clip.y + box.clip.height > 1400) throw Error('찍을 자리가 너무 아래: ' + Math.round(box.clip.y));   // fullPage 로 찍으면 화면 크기가 바뀌며 페이지가 다시 그려져, 앞에서 접어 둔 것이 풀린다
    await p.screenshot({path: tmp, type: 'jpeg', quality: 82, clip: box.clip});
    const kb = Math.round(fs.statSync(tmp).size / 1024);
    if (kb < 12) throw Error(`그림이 ${kb}KB뿐`);
    fs.renameSync(tmp, file);
    console.log(`${name} ${kind}: ${Math.round(box.clip.width * c.k)}x${Math.round(box.clip.height * c.k)} ${kb}KB 글자 ${box.n}`);
  } finally { await ctx.close(); }
}

fs.mkdirSync(dir, {recursive: true});
const b = await chromium.launch(process.env.CI ? {channel: 'chrome'} : {}), bad = [];
await Promise.all(Object.keys(S).filter(n => !only.length || only.includes(n)).map(async n => {
  for (const kind of ['pc', 'm']) for (let i = 1; i <= 3; i++) {
    try { await shot(b, n, kind); break; } catch (e) {
      console.log(`${n} ${kind} ${i}번째 실패: ${String(e.message).split('\n')[0]}`);
      if (i === 3) bad.push(`${n} ${kind}`);
    }
  }
}));
await b.close();
if (bad.length) { console.log('::error::못 찍어서 예전 그림을 그대로 둠: ' + bad.join(', ')); process.exitCode = 1; }

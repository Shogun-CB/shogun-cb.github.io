// 전자공시(OpenDART) '재무정보 일괄다운로드' 화면에서 상장사 전부의 손익계산서 파일을 받는다. 브라우저로 열어야 받아지는 화면이라 러너에 있는 크롬을 쓴다
//   node bio-samurai/dart.mjs <저장할 폴더> [3Q26 2Q26 ...]
// 분기를 안 적으면 raw/korea.json 을 보고 새로 올라온 분기와 최근 1년에서 빠진 분기만 받는다. 가장 최근 분기는 늦게 내거나 고쳐 낸 회사가 있어 파일이 바뀌면 일주일에 한 번 다시 받는다
import {createRequire} from 'module';
import fs from 'fs';
const {chromium} = createRequire(import.meta.url)('playwright');
const [dir, ...only] = process.argv.slice(2), PAGE = 'https://opendart.fss.or.kr/disclosureinfo/fnltt/dwld/main.do';
const num = q => +q.slice(2) * 4 + +q[0], read = f => fs.existsSync(f) ? JSON.parse(fs.readFileSync(f, 'utf8')) : {};
const had = read(new URL('raw/korea.json', import.meta.url).pathname).krx?.file || {};
fs.mkdirSync(dir, {recursive: true});

const b = await chromium.launch({channel: process.env.CHROME_CHANNEL || 'chrome'}), c = await b.newContext({acceptDownloads: true, locale: 'ko-KR'});
const open = async () => {
  const p = await c.newPage(); let err;
  for (let i = 0; i < 3; i++) {
    try { await p.goto(PAGE, {timeout: 60000}); await p.waitForSelector('[onclick*="_PL_"]', {state: 'attached', timeout: 60000}); return p; } catch (e) { err = e; await p.waitForTimeout(5000); }
  }
  throw err;
};
const p0 = await open(), list = {};
for (const n of await p0.$$eval('[onclick*="_PL_"]', L => L.map(e => (e.getAttribute('onclick').match(/20\d\d_\dQ_PL_\d+\.zip/) || [])[0]).filter(Boolean))) list[n[5] + 'Q' + n.slice(2, 4)] ??= n;
await p0.close();
const all = Object.keys(list).sort((x, y) => num(x) - num(y)), last = all.at(-1), newest = Object.keys(had).sort((x, y) => num(x) - num(y)).at(-1);
const old = q => (Date.now() - Date.parse(had[q][1])) / 864e5 >= 7;
const want = only.length ? only.filter(q => list[q]) : all.filter(q => newest && !had[q] && num(q) > num(newest) - 4 || q == last && had[q] && had[q][0] != list[q] && old(q));
console.log('올라온 분기', all[0], '~', last, '받을 분기', want.join(' ') || '없음');

const bad = [], rest = ms => new Promise(f => setTimeout(f, ms));
for (const q of want.sort((x, y) => num(y) - num(x))) {                               // 최근 분기부터 하나씩. 받을 때마다 쉰다
  const t = Date.now(); let p;
  try {
    p = await open(); const w = p.waitForEvent('download', {timeout: 120000}); w.catch(() => {});
    await p.evaluate(n => download_ext002('', '', '', n), list[q]);                   // 화면의 내려받기 단추가 부르는 함수
    await (await w).saveAs(`${dir}/${q}.zip`);
    fs.writeFileSync(`${dir}/${q}.txt`, list[q]); console.log(q, fs.statSync(`${dir}/${q}.zip`).size, Math.round((Date.now() - t) / 1000) + '초');
  } catch (e) { bad.push(q); console.log(q, '실패', Math.round((Date.now() - t) / 1000) + '초', e.message.split('\n')[0]); if (bad.length > 2) { console.log('세 번 실패해 멈춤'); break; } }
  await p?.close().catch(() => {}); await rest(4000);
}
await b.close();
if (bad.length) { console.log('::warning title=전자공시 파일을 못 받음::' + bad.join(' ')); process.exit(1); }

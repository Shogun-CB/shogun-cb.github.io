// 공개할 수 없는 탭(CreatorIQ, Lyst, 파이퍼 샌들러)을 잠가 이 폴더에 넣는다.  node misc-samurai/lock.mjs <비공개 페이지 파일을 받은 폴더>
// 그 폴더에는 creatoriq.html lyst.html piper.html kit.css kit.js 와 열쇠 open.js 가 있어야 한다. 열쇠와 잠그기 전 파일은 이 저장소에 넣지 않고 화면에도 찍지 않는다.
// site.js, site.css, lock.js 만 고쳤을 때는  node misc-samurai/lock.mjs stamp  (부르는 주소의 ?v= 번호를 내용에 맞춰 바꾼다)
import fs from 'node:fs';
import path from 'node:path';
import zlib from 'node:zlib';
import {createHash, createCipheriv, createDecipheriv, randomBytes} from 'node:crypto';
const HERE = import.meta.dirname, TABS = {creatoriq: 'CreatorIQ', lyst: 'Lyst', piper: '파이퍼 샌들러'}, from = process.argv[2];
if (!from) { console.error('받은 폴더나 stamp 를 적을 것'); process.exit(1); }

// 머리글이 이미 위에 있으니 그 페이지의 바깥 여백만 줄인다
const FIT = {creatoriq: '<style>body{padding:0!important}body>.wrap{padding:22px 16px 60px}@media(max-width:600px){body>.wrap{padding:14px 8px 40px}}</style>'};
const page = t => `<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><title>${TABS[t]}</title><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">
<link href="https://fonts.googleapis.com/css2?family=42dot+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<style>:root{color-scheme:dark}body{margin:0;background:#0f1419;color:#fff;font-family:'42dot Sans',sans-serif}</style><script async src="../../common/motion.js"></script></head><body><div id="top"></div><script src="../site.js?v=0"></script><script src="../lock.js?v=0"></script></body></html>
`;
const unlock = (b, key, t) => { const d = createDecipheriv('aes-256-gcm', key, b.subarray(0, 12)); d.setAAD(Buffer.from(t)); d.setAuthTag(b.subarray(-16)); return zlib.gunzipSync(Buffer.concat([d.update(b.subarray(12, -16)), d.final()])).toString(); };

if (from !== 'stamp') {
  const read = f => fs.readFileSync(path.join(from, f), 'utf8'), key = Buffer.from(/OPEN='([\w-]{43})'/.exec(read('open.js'))[1], 'base64url');
  if (key.length !== 32) throw Error('열쇠 길이가 다름');
  for (const t in TABS) {
    const put = (s, a, b) => { if (s.split(a).length > 2) throw Error(t + ': 두 번 나옴 ' + a); return s.replace(a, () => b); };
    let h = put(put(read(t + '.html'), '<link rel="stylesheet" href="kit.css">', `<style>${read('kit.css')}</style>`), '<script src="kit.js"></script>', `<script>${read('kit.js')}</script>`);
    h = put(h, '</head>', (FIT[t] || '') + '</head>');
    if (/(src|href)="(?!https:|#|\$\{|data:)/.test(h.replace(/href="\$\{[^"]*"/g, ''))) throw Error(t + ': 아직 밖의 파일을 부름');
    const dir = path.join(HERE, t), bin = path.join(dir, 'lock.bin'); fs.mkdirSync(dir, {recursive: true});
    let old = null; try { old = unlock(fs.readFileSync(bin), key, t); } catch {}
    if (old !== h) { const iv = randomBytes(12), c = createCipheriv('aes-256-gcm', key, iv); c.setAAD(Buffer.from(t)); fs.writeFileSync(bin, Buffer.concat([iv, c.update(zlib.gzipSync(h, {level: 9})), c.final(), c.getAuthTag()])); }
    if (unlock(fs.readFileSync(bin), key, t) !== h) throw Error(t + ': 다시 열어 보니 다름');
    fs.writeFileSync(path.join(dir, 'index.html'), page(t));
    console.log(t, old === h ? '그대로' : '새로 잠금', fs.statSync(bin).size);
  }
}
const v = createHash('sha256').update(['site.js', 'site.css', 'lock.js'].map(f => fs.readFileSync(path.join(HERE, f))).join('\n')).digest('hex').slice(0, 8);
for (const f of ['../index.html', 'index.html', ...fs.readdirSync(HERE, {withFileTypes: true}).filter(d => d.isDirectory()).map(d => d.name + '/index.html')]) {
  const p = path.join(HERE, f), s = fs.readFileSync(p, 'utf8'), n = s.replace(/(src="[^"]*(?:misc-samurai\/|\.\.\/|")?(?:site|lock)\.js)(\?v=\w+)?"/g, `$1?v=${v}"`);
  if (!n.includes('site.js?v=' + v)) throw Error(f + ': site.js 를 부르는 곳이 없음');
  if (n !== s) fs.writeFileSync(p, n);
}
console.log('번호', v);

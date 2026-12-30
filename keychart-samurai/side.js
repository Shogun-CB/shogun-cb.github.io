/* 읽는 자리 표시와 건너뛰기: 시안 5개 */
(()=>{const GN=['한눈에','어떤 회사','핵심 숫자','시장의 시선','깊이 보기','능선'],GC=['#FFCB05','#5FB3FF','#6FB59A','#ED7D31','#B58BD9','#FFCB05'];
const css=document.createElement('style');css.textContent=`
#sd{position:fixed;z-index:8;top:50%;transform:translateY(-50%);font-weight:700;user-select:none;--h:min(25px,calc((100vh - 150px)/var(--n)))}
#sd a{color:#8A97A3;text-decoration:none;cursor:pointer;display:flex;align-items:center;white-space:nowrap;height:var(--h);font-size:14px;letter-spacing:-.02em;transition:color .15s}
#sd a:hover{color:#fff}#sd a.on{color:#FFCB05}#sd a span{overflow:hidden;text-overflow:ellipsis}
#sd.L{right:calc(50vw + 524px)}#sd.R{left:calc(50vw + 524px)}
/* 1 눈금 */
#sd.v1 a{justify-content:flex-end;gap:9px;height:min(17px,var(--h))}#sd.v1 a i{width:14px;height:2px;background:#4a5866;transition:.2s}#sd.v1 a.g{margin-top:9px}
#sd.v1 a span{opacity:0;max-width:150px;transition:opacity .2s}#sd.v1 a.on span{opacity:1}#sd.v1 a.on i{width:30px;height:3px;background:#FFCB05}#sd.v1:hover span{opacity:1}#sd.v1:hover a{height:var(--h)}#sd.v1:hover a:not(.on) i{background:#8A97A3}
/* 2 전체 목차 */
#sd.v2 a{border-left:2px solid #2a3540;padding-left:12px;width:min(178px,calc(50vw - 540px))}#sd.v2 a.on{border-color:#FFCB05;color:#FFCB05;font-size:15px;font-weight:800}#sd.v2 a.g{margin-top:10px}
/* 3 묶음 목차 */
#sd.v3{width:min(178px,calc(50vw - 540px))}#sd.v3 h6{margin:0;font-size:15px;line-height:32px;color:#8A97A3;font-weight:800;cursor:pointer;transition:.15s}#sd.v3 h6:hover{color:#fff}#sd.v3 h6.on{color:#fff}#sd.v3 div{max-height:0;overflow:hidden;transition:max-height .3s}#sd.v3 div.on{max-height:460px;margin-bottom:6px}#sd.v3 a{height:26px;border-left:2px solid #2a3540;padding-left:12px}#sd.v3 a.on{border-color:#FFCB05}
/* 4 등반 */
#sd.v4{width:min(178px,calc(50vw - 532px))}#sd.v4 .tr{position:absolute;left:15px;top:0;bottom:0;width:3px;background:#2a3540}#sd.v4 .fl{position:absolute;left:15px;bottom:0;width:3px;background:#FFCB05}#sd.v4 img{position:absolute;left:0;width:33px;height:33px;margin-bottom:-16px;pointer-events:none;z-index:1}
#sd.v4 a{position:relative;padding-left:44px;height:min(21px,var(--h))}#sd.v4 a:before{content:"";position:absolute;left:12px;width:9px;height:9px;border-radius:9px;background:#0f1419;border:2px solid #4a5866;box-sizing:border-box}#sd.v4 a.dn:before{background:#FFCB05;border-color:#FFCB05}#sd.v4 a span{opacity:0;transition:opacity .2s}#sd.v4 a.on span,#sd.v4:hover span{opacity:1}
/* 5 축소판 */
#sd.v5{display:flex;gap:10px;height:min(560px,70vh);margin-left:6px}#sd.v5 .mm{position:relative;width:16px;cursor:pointer;touch-action:none}#sd.v5 .mm i{position:absolute;left:0;width:16px;border-radius:2px;background:var(--c);opacity:.32;transition:opacity .15s}#sd.v5 .mm i.on{opacity:1}#sd.v5 .mm b{position:absolute;left:-4px;width:20px;border:2px solid #fff;border-radius:4px;pointer-events:none}#sd.v5 em{position:absolute;left:32px;font-style:normal;font-size:14px;color:#FFCB05;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;box-sizing:border-box;max-width:calc(50vw - 572px);transform:translateY(-50%);transition:top .12s}#sd.v5 em.hv{color:#fff;background:#0f1419;border:1px solid #4a5866;padding:3px 9px;z-index:1}
@media(max-width:1420px){#sd a,#sd.v2 a.on,#sd.v5 em{font-size:12px}#sd h6{font-size:13px!important}#sd.v1 a{gap:5px}#sd.v1 a span{max-width:calc(50vw - 550px)}#sd.v1 a.on i{width:20px}#sd.v4 a{padding-left:35px}#sd.v4 a:before{left:9px}#sd.v4 .tr,#sd.v4 .fl{left:12px}#sd.v4 img{width:27px;height:27px;margin-bottom:-13px}#sd.v5 em{left:24px;max-width:calc(50vw - 558px)}#sd.v5 em.hv{left:auto;right:24px;max-width:none}#sd.v2 a,#sd.v3 a{padding-left:8px}}
/* 되돌아가기, 좁은 화면 알약 */
#bk{position:fixed;z-index:9;left:50%;bottom:24px;transform:translateX(-50%);background:#FFCB05;color:#0f1419;font-weight:800;font-size:16px;border:0;padding:10px 18px;cursor:pointer;display:none;font-family:inherit;box-shadow:0 4px 18px #000a}#bk.on{display:block}
#pl{position:fixed;z-index:9;right:14px;bottom:18px;background:#1f2a34f2;color:#fff;border:1px solid #4a5866;font:800 14px inherit;font-family:inherit;padding:9px 14px;display:none;cursor:pointer}#pl b{color:#FFCB05;margin-right:7px}
#sh{position:fixed;z-index:9;right:14px;bottom:64px;background:#161d25;border:1px solid #4a5866;max-height:66vh;overflow:auto;padding:8px 0;display:none;min-width:200px}#sh a{display:block;padding:8px 18px;color:#fff;font-weight:700;font-size:15px;text-decoration:none;cursor:pointer}#sh a.on{color:#FFCB05}#sh a.g{border-top:1px solid #2a3540}#sh.on{display:block}
body.nar #pl.ok{display:block}body.nar #sd{display:none}body.nar #bk{left:14px;transform:none;bottom:18px;font-size:14px;padding:10px 13px}
#sw{position:fixed;z-index:10;right:16px;bottom:16px;display:flex;gap:6px;background:#0f1419;padding:5px}#sw button{font:800 14px inherit;font-family:inherit;background:#1f2a34;color:#fff;border:1px solid #4a5866;padding:7px 11px;cursor:pointer}#sw button.on{background:#FFCB05;color:#0f1419}
@media(max-width:1239px){#sw{top:auto;bottom:0;left:0;right:0;display:none}}`;document.head.append(css);
const el=(t,i)=>{const e=document.createElement(t);e.id=i;document.body.append(e);return e},sd=el('div','sd'),bk=el('button','bk'),pl=el('button','pl'),sh=el('div','sh'),sw=el('div','sw');
let V=+(new URLSearchParams(location.search).get('v')||1),I=[],cur=-1,back=null,lock=0;
const cut=s=>s.replace(/\(.*?\)/g,'').split(/[,，]/)[0].replace(/\s+/g,' ').trim();
function items(){const R=[],m=document.getElementById('m'),pg=m.querySelector('.pg');if(!pg)return R;const add=(e,n,g)=>e&&R.push({e,n,g});
 add(pg.firstElementChild,'기본정보',0);add(document.getElementById('ipw'),'주가와 사건',0);
 const B=[];let q=null;for(const e of m.querySelectorAll('.sec,section')){if(e.className=='sec'){q={h:e,s:[]};B.push(q)}else if(q)q.s.push(e);else if(/^분기 실적/.test(e.innerText.trim()))add(e,'분기 실적',0)}
 let g=1;B.forEach((b,j)=>{const S=b.s,has=c=>S.find(s=>s.matches(c)),h2=s=>(s?.querySelector('h2')?.firstChild?.textContent||s?.querySelector('h2')?.innerText||'').trim(),t0=h2(S[0]);
  if(has('.nw')&&g>=4&&j<B.length-1)return add(b.h,'다음 분기 전망',4);if(has('.wy'))return add(b.h,b.h.innerText.replace('인가',''),5);
  if(!j)add(b.h,'하는 일',1);else if(has('.pth,.fo'))add(b.h,'걸어온 길',1);else if(has('.wlx'))add(b.h,'진입장벽',1);else if(has('.mo'))add(b.h,'핵심 경쟁력',1);
  else if(has('.xt'))add(b.h,'먼저 보이는 숫자',2);else if(has('.cc')){S.filter(s=>s.matches('.cc')).forEach((s,i)=>add(i?s:b.h,i?'기대와 걱정':'컨콜 핵심 발언',3))}
  else if(has('.tnn'))add(b.h,/^AI 기대/.test(t0)?'AI 기대·걱정':/^소식별/.test(t0)?'주가 반영 정도':/^경영진/.test(t0)?'경영진 매매':'회사 전망 변화',3);
  else if(/^매출 YoY를 만든 것과 시기별/.test(t0)){add(b.h,'성장 이유',4);g=4}
  else if(g<4)add(b.h,'매출 구성',2);
  else{const p=S.find(s=>/^주가·/.test(h2(s)));p&&p==S[0]?add(b.h,'주가와 PER',5):add(b.h,cut(t0)||cut(b.h.innerText),4)}
  S.forEach(s=>{if(s.matches('.capc'))add(s,'피어 비교',1);if(s.matches('.kc'))add(s,'시장이 보는 지표',2)})});
 return R}
const Y=e=>e.getBoundingClientRect().top+scrollY;
function go(i,keep){const t=I[i];if(!t)return;if(!keep&&Math.abs(Y(t.e)-scrollY-70)>300){back={e:I[cur]?.e,d:I[cur]?scrollY-Y(I[cur].e):0,n:I[cur]?.n};bk.textContent='↩ 보던 곳으로 · '+(back.n||'맨 위');bk.classList.add('on');lock=Date.now()+1500}
 const f=b=>scrollTo({top:i?Y(t.e)-64:0,behavior:b});f(matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth');setTimeout(()=>{if(Math.abs(Y(t.e)-scrollY-64)>8&&cur==i)f('auto')},900);sh.classList.remove('on')}
bk.onclick=()=>{if(back){const b=back;scrollTo({top:b.e?Y(b.e)+b.d:0,behavior:'smooth'});back=null;bk.classList.remove('on')}};
pl.onclick=()=>{sh.classList.toggle('on');sh.querySelector('.on')?.scrollIntoView({block:'center'})};
addEventListener('click',e=>{if(!e.target.closest('#sh,#pl'))sh.classList.remove('on')});
const LK=(c='')=>I.map((x,i)=>`<a data-i="${i}" class="${i&&x.g!=I[i-1].g?'g':''}">${c}<span>${x.n}</span></a>`).join('');
function draw(){cur=-1;sd.className=(V<4?'L':'R')+' v'+V;sd.style.setProperty('--n',I.length);sd.style.display=I.length?'':'none';pl.classList.toggle('ok',!!I.length);sh.innerHTML=LK();
 if(V==1)sd.innerHTML=I.map((x,i)=>`<a data-i="${i}" class="${i&&x.g!=I[i-1].g?'g':''}"><span>${x.n}</span><i></i></a>`).join('');
 if(V==2)sd.innerHTML=LK();
 if(V==3)sd.innerHTML=GN.map((n,g)=>I.some(x=>x.g==g)?`<h6 data-g="${g}">${n}</h6><div data-g="${g}">${I.map((x,i)=>x.g==g?`<a data-i="${i}"><span>${x.n}</span></a>`:'').join('')}</div>`:'').join('');
 if(V==4)sd.innerHTML='<div class="tr"></div><div class="fl"></div><img src="samurai-icon.png" alt="">'+I.map((x,i)=>`<a data-i="${i}"><span>${x.n}</span></a>`).reverse().join('');
 if(V==5)sd.innerHTML='<div class="mm"></div><em></em>';
 sw.innerHTML=I.length?[1,2,3,4,5].map(v=>`<button class="${v==V?'on':''}">시안 ${v}</button>`).join(''):'';upd(1)}
sw.onclick=e=>{const b=e.target.closest('button');if(b){V=+b.textContent.slice(-1);draw()}};
[sd,sh].forEach(p=>p.addEventListener('click',e=>{const a=e.target.closest('a'),h=e.target.closest('h6');if(a)go(+a.dataset.i);else if(h)go(I.findIndex(x=>x.g==h.dataset.g))}));
let hv=-1;const mmY=e=>{const m=sd.querySelector('.mm');if(!m)return;const r=m.getBoundingClientRect();return(e.clientY-r.top)/r.height};
const at=f=>{const y=f*document.documentElement.scrollHeight;let k=0;I.forEach((x,i)=>{if(Y(x.e)<=y)k=i});return k};
sd.addEventListener('pointermove',e=>{if(V==5&&e.target.closest('.mm')){const f=mmY(e);if(e.buttons)scrollTo(0,f*document.documentElement.scrollHeight-innerHeight/2);hv=at(f);upd(1)}});
sd.addEventListener('pointerleave',()=>{if(V==5){hv=-1;upd(1)}});
sd.addEventListener('pointerdown',e=>{if(V==5&&e.target.closest('.mm'))go(at(mmY(e)))});
function upd(f){if(!I.length)return;const L=I.map(x=>x.e.getBoundingClientRect().top),H=document.documentElement.scrollHeight;let k=0;L.forEach((t,i)=>{if(t<innerHeight*.33)k=i});if(scrollY+innerHeight>H-4)k=I.length-1;
 if(V==5){const m=sd.querySelector('.mm'),h=m.clientHeight;if(f||k!=cur||m.dataset.h!=H){m.dataset.h=H;m.innerHTML=I.map((x,i)=>{const a=(i?L[i]+scrollY:0)/H*h,b=(i+1<I.length?L[i+1]+scrollY:H)/H*h;return`<i class="${i==k||i==hv?'on':''}" style="--c:${GC[x.g]};top:${a}px;height:${Math.max(2,b-a-2)}px"></i>`}).join('')+'<b></b>'}const b=m.querySelector('b');b.style.top=scrollY/H*h-2+'px';b.style.height=Math.max(8,innerHeight/H*h)+'px';const s=hv>=0?hv:k,em=sd.querySelector('em');em.className=hv>=0?'hv':'';em.textContent=I[s].n;em.style.top=((s?L[s]+scrollY:0)+(s+1<I.length?L[s+1]+scrollY:H))/2/H*h+'px'}
 if(V==4){const A=sd.querySelectorAll('a'),n=I.length,a=L[k],b=k+1<n?L[k+1]:H-scrollY,p=Math.max(0,Math.min(1,(innerHeight*.33-a)/((b-a)||1))),h=sd.clientHeight/n,y=Math.min(n-.5,k+.5+(k+1<n?p:0))*h;sd.querySelector('.fl').style.height=y+'px';sd.querySelector('img').style.bottom=y+'px';A.forEach(x=>x.classList.toggle('dn',+x.dataset.i<=k))}
 if(k==cur&&!f)return;cur=k;document.querySelectorAll('#sd a,#sh a').forEach(a=>a.classList.toggle('on',a.dataset.i==k));sd.querySelectorAll('h6,div[data-g]').forEach(h=>h.classList.toggle('on',h.dataset.g==I[k].g));pl.innerHTML=`<b>${k+1}/${I.length}</b>${I[k].n}`}
let rq=0;const tick=()=>{if(!rq)rq=requestAnimationFrame(()=>{rq=0;upd();if(back&&Date.now()>lock){const y=back.e?Y(back.e)+back.d:0;if(Math.abs(scrollY-y)<200){back=null;bk.classList.remove('on')}}})};
addEventListener('scroll',tick,{passive:true});const nar=()=>document.body.classList.toggle('nar',innerWidth<1240);addEventListener('resize',()=>{nar();upd(1)});nar();
let T0=0;const re=()=>{clearTimeout(T0);T0=setTimeout(()=>{const N=items();if(N.length!=I.length||N.some((x,i)=>x.e!=I[i].e)){I=N;back=null;bk.classList.remove('on');draw()}},120)};new MutationObserver(re).observe(document.getElementById('m'),{childList:true,subtree:true});re()})();

/* 사무라이 페이지 공용 차트. 테크사무라이 index.html 의 차트 부분을 그대로 옮긴 것(2026-12-24).
   바이오사무라이·구루사무라이가 같이 쓴다. 테크사무라이 쪽 차트를 고치면 여기도 같이 고친다. */
const $=(h)=>{const t=document.createElement('template');t.innerHTML=h;return t.content.firstElementChild};
const Y='#FFCB05',B='#74B0E4',O='#ED7D31',G='#7FC97F',V='#B58BE0',P='#E8799A',T='#4FC1C9',K='#D3AC55';
const one=v=>v&&Math.abs(v)<.05&&Math.abs(v)>=.005?v.toFixed(2):Math.abs(v)>=9.95?String(Math.round(v)):(v+(v<0?-1e-9:1e-9)).toFixed(1).replace(/\.0$/,''),pct=v=>Math.round(v)+'%',int=v=>String(Math.round(v)),
 /* 만 단위로 쓰는 차트는 1만이 안 돼도 끝까지 만 단위다(0.6). 마우스를 올리면 0.62처럼 한 자리 더 보인다. 한 차트에 '9,546건'을 섞지 않는다 */
 sm=Object.assign(v=>one(v),{tip:v=>v&&Math.abs(v)<1?v.toFixed(2):one(v)});
const phone=()=>innerWidth<=600;
const mctx=document.createElement('canvas').getContext('2d');
/* 한글 글꼴은 글자 묶음마다 따로 와서, 아직 안 온 글자를 재면 폭이 틀리고 이름이 괜히 작아진다. 42dot Sans 는 한글 한 자 폭이 모두 같으니(글씨 크기의 0.856배), 화면에서 HW=.856 으로 켜면 한글은 곱해서 센다 */
let HW=0;
/* NEAR 를 켜면 선 숫자를 제 점보다 옆 점에 가까운 자리에 두지 않는다. 자리가 모자라면 차트가 조금 높아진다 */
let NEAR=0;
const tw=(t,z)=>{t=String(t);const r=HW?t.replace(/[가-힣]/g,''):t;mctx.font=`800 ${z}px '42dot Sans',sans-serif`;return(t.length-r.length)*HW*z+mctx.measureText(r).width};
/* 어닝사무라이 방식: 날짜 줄을 왼→오로 끌면 확대, 오→왼은 바로 전 기간, 두 번 누르면 전체. 같은 grp 끼리는 기간과 마우스 위치를 같이 쓴다 */
const groups={};
/* 차트 높이 한도. PC 는 제목부터 날짜까지 600px 안팎이라 노트북 한 화면에 들어온다. 숫자가 몰려도 이보다 길게 늘리지 않는다. 길어지면 오히려 읽기 어렵다(회원님 12/24) */
const TALL=440;
/* 점이 많아지면 숫자가 선에서 떨어져 쌓인다. 보이는 점이 cap 을 넘으면 주 → 달 → 분기까지만 묶어 평균을 찍고, 좁히면 원래 점으로 돌아온다. 분기 자료는 묶지 않는다. 반기·연 평균은 의미가 없다(회원님 12/24).
   YoY 는 묶은 달끼리 다시 나눈다(yoy 가 남긴 raw). 진행 중인 달(part)은 다른 달과 섞지 않는다. lastq: 달을 분기로 묶었을 때 석 달이 다 안 나온 마지막 분기를 집계 중으로 흐리게 그린다 */
const BIN=[['월',s=>/^\d\d\.\d\d\.\d\d$/.test(s)&&`${s.slice(0,2)}년 ${+s.slice(3,5)}월`],['분기',s=>{const m=s.match(/^(\d\d)년 (\d+)월$/);return m&&Math.ceil(m[2]/3)+'Q'+m[1]}]];
/* half: 폰에서 자릿수가 많은 차트만 반기까지 묶는다. 기간의 마지막 값(end)을 찍을 때만 쓴다 */
const HALF=['반기',s=>{const m=s.match(/^(\d)Q(\d\d)$/);return m&&(m[1]<3?1:2)+'H'+m[2]}];
function pack(o,a,b,cap,ex=0){
 /* 달을 분기로 묶을 때 양 끝 분기도 석 달을 다 채운다. 한두 달 평균이 그 분기 값처럼 보이지 않게 */
 if((b-a+1>cap||ex)&&!o.join&&/월$/.test(o.x[a])){while(a&&!/ (1|4|7|10)월$/.test(o.x[a]))a--;while(b<o.x.length-1&&!/ (3|6|9|12)월$/.test(o.x[b]))b++}
 let x=o.x.slice(a,b+1),at=x.map((_,i)=>i),nm='';
 while((x.length>cap||ex-->0)&&!o.join){const k=BIN.find(([,g])=>g(x[0]))||(o.half&&HALF[1](x[0])&&HALF);if(!k)break;const nx=[],to=x.map(q=>{const t=k[1](q);if(nx.at(-1)!=t)nx.push(t);return nx.length-1});at=at.map(i=>to[i]);x=nx;nm=k[0]+'별'}
 if(!nm)return null;
 const of=x.map(()=>[]);at.forEach((k,i)=>of[k].push(a+i));const bin=i=>i==null||i<0?i:i<a?-1:i>b?x.length:at[i-a],lone=k=>of[k].length==1;
 const use=of.map(l=>l.length>1?l.filter(i=>i!==o.part&&!(o.cut>l[0]&&o.cut<=l.at(-1)&&i<o.cut)):l); /* 기준이 바뀐 달 앞뒤도 섞지 않는다 */
 const val=(v,l)=>{const r=v.raw,ok=l.filter(i=>v[i]!=null);if(!ok.length)return null;if(o.end)return v[ok.at(-1)]; /* end: 평균 대신 묶은 기간의 마지막 값(사람 수처럼 시점의 값) */
  if(r){const q=ok.filter(i=>r[i+v.d]!=null&&r[i+v.d-v.k]>0),t=d=>q.reduce((c,i)=>c+r[i+v.d-d],0);if(q.length)return (t(0)/t(v.k)-1)*100}return ok.reduce((c,i)=>c+v[i],0)/ok.length};
 const pb=bin(o.part);
 return{...o,nm,of,bin,x,s:o.s.map(s=>({...s,v:use.map(l=>val(s.v,l)),fc:s.fc==null?s.fc:bin(s.fc)})),fc:o.fc==null?o.fc:bin(o.fc),cut:o.cut==null?o.cut:bin(o.cut),part:pb>=0&&pb<x.length&&lone(pb)?pb:o.lastq&&nm=='분기별'&&b==o.x.length-1&&of.at(-1).length<3?x.length-1:-1,ev:(o.ev||[]).map(([i,n])=>[bin(i),n])}}
/* solo: 마우스를 올린 선(또는 위쪽 이름)만 남기고 나머지는 흐리게. 남은 선은 모든 숫자를 단다 */
/* yr: 켜진 선이 넷 이상이면 숫자를 해마다 같은 분기에만 단다 */
/* hue: 막대 숫자를 막대 색으로 단다. 0보다 작은 막대는 s.neg 색. 폰에서 막대가 많으면 숫자를 해마다 같은 분기에만 */
/* slim: 두 줄로 나란히 놓는 작은 차트. 글자와 숫자를 폰 크기로 그리고, 높이는 그 값에 묶어 옆 차트와 맞춘다 */
function chart(card,O){const tiny=()=>O.slim||phone(),TOP=()=>O.top?O.top:O.slim&&!phone()?O.slim:TALL; /* top: 높이 한도를 직접 정한다 */if(O.bar)O.all??=1;O.s.forEach(s=>{if(s.v.fc!=null){s.fc??=s.v.fc;s.gd=1}}); /* gd: 회사 가이던스(guide.js) */let o=O;
 const n=o.x.length,grp=groups[o.grp||Symbol()]??={a:0,b:0,init:0,list:[]};if(o.grp)groups[o.grp]=grp;
 const cap=()=>grp.cap??=o0.cap&&!tiny()?o0.cap:tiny()?o0.cap?22:Math.max(o0.defm||Math.round((o0.def||0)*.55),22):Math.max(o0.def||0,40),sr=card.querySelector('.src'),s0=sr.textContent,o0=O;
 if(!grp.init){grp.init=1;grp.b=n-1;grp.a=o.def?Math.max(0,n-(tiny()?(o.defm||Math.round(o.def*.55)):o.def)):0}
 const lg=card.lg,el=card.querySelector('.chart'),off=new Set(o.off||[]),f=o.f||one;
 const key=[];if(lg)o.s.forEach(s=>{const k=$(`<button><i style="background:${s.c}"></i>${s.n}</button>`);const set=()=>{k.className=off.has(s.n)?'off':'';k.setAttribute('aria-pressed',String(!off.has(s.n)))};set();key.push([s.n,k]);
  k.onclick=()=>{off.has(s.n)?off.delete(s.n):off.size<o.s.length-1&&off.add(s.n);set();draw()};lg.append(k)});
 el.innerHTML='<svg></svg><div class="tip"></div>';const svg=el.firstChild,tip=el.lastChild;let X,M;
 const on=()=>o.s.filter(s=>!off.has(s.n)||s.n==me.solo),dim=s=>me.solo&&s.n!=me.solo;
 /* 점을 묶어 평균을 그린 동안에만 출처 줄에 '월평균'이라고 덧붙인다. 괄호에는 단위만 둔다. 비율과 이미 평균인 자료는 그대로 */
 const srcOf=o=>{const p=/^\d\d\.\d\d\.\d\d$/.test(O.x[0])?'주':/월$/.test(O.x[0])?'월':'분기';return !o.nm||O.end||/%|평균/.test(card.querySelector('h2').textContent)?s0:`${s0}, ${p}평균`};
 /* 아래쪽에 선이 몰린 차트는 바닥에 숫자 놓을 자리를 조금 더 둬 보고, 더 잘 읽히는 쪽을 쓴다 */
 function draw(){me.pb=0;paint();if(O.bar||O.floor!=null||on().length<2||me.crowd<.06)return;let b=[me.cost,0];for(const k of me.pts>24?[.2]:[.09,.18,.25]){me.pb=k;paint();if(me.cost<b[0]*.93)b=[me.cost,k]}if(me.pb!=b[1]){me.pb=b[1];paint()}}
 function paint(){
  o=pack(O,grp.a,grp.b,cap(),grp.ex)||O;sr.textContent=srcOf(o);
  const a=o.nm?0:grp.a,b=o.nm?o.x.length-1:grp.b,m=tiny(),w=m?420:o.w||880,H=Math.round(Math.min(TOP(),(m?o.hm:o.h)*me.tall)),N=b-a+1,bar=o.bar,big=Math.max(...on().flatMap(q=>q.v.slice(a,b+1)).map(v=>Math.abs(v||0))),t=m?22:28;
  const z=m?(N>26?10.5:12):N>30?14:N>16?15.5:18,names=!bar&&o.names!==false,r=names?Math.max(...on().map(s=>tw(s.n,m?13:19)))+(m?16:26):m?6:12;
  const gf=Math.min(...on().filter(s=>s.gd&&s.v.slice(s.fc,b+1).some(v=>v!=null)).map(s=>s.fc)),fs=o.fc!=null?o.fc:gf,fn=o.fc!=null?'전망':'가이던스';
  let vals=on().flatMap(s=>s.v.slice(a,b+1)).filter(v=>v!=null);if(o.bg)vals.push(...o.bg.flatMap(q=>q.slice(a,b+1)).filter(v=>v!=null));if(o.base)vals.push(o.base[0]);if(!vals.length)vals=[0,1];
  /* floor: 이 값 아래는 맨 밑 얇은 띠에 눌러 흐리게 두고, 숫자는 실제 값을 단다. ceil: 이 값 위는 맨 위 띠에 */
  const vm=Math.min(...vals),fl=o.floor!=null&&vm<o.floor?o.floor:null,bd=fl==null?0:m?16:24;if(fl!=null)vals=vals.map(v=>Math.max(v,fl));
  const vx=Math.max(...vals),ce=o.ceil!=null&&vx>o.ceil?o.ceil:null,bu=ce==null?0:m?20:30;if(ce!=null)vals=vals.map(v=>Math.min(v,ce));
  let lo=Math.min(...vals),hi=Math.max(...vals);if(lo===hi){lo=Math.min(0,lo);hi=Math.max(0,hi)}if(bar||o.zero)lo=Math.min(0,lo);const pad=(hi-lo||1)*(bar?(o.all?(o.wide>1?.24:.1):.02):.09);hi+=ce!=null?0:pad+(o.fc==null&&gf<=b?(hi-lo)*.09:0);if(fl==null&&(lo!==0||!(bar||o.zero)))lo-=pad;if(o.pb)lo-=(hi-lo)*o.pb;if(me.pb)lo-=(hi-lo)*me.pb;
  const raw=(hi-lo)/4,p10=10**Math.floor(Math.log10(raw)),tk=[1,2,2.5,5,10].map(k=>k*p10).find(k=>k>=raw);
  /* 왼쪽 여백: 기본값보다 눈금 숫자가 넓으면 그만큼 */
  const ticks=[],tl=v=>''+(o.tick?o.tick(v):+v.toFixed(2)),ts=m?12:16;for(let v=Math.ceil(lo/tk)*tk;v<=hi;v+=tk){v=+v.toFixed(6);ticks.push(v)}
  const l=Math.max(m?(o.wide>1?45:o.wide?37:30):o.wide>1?54:44,big>=1e3?tw('0'.repeat(String(Math.round(big*1.25)).length),ts)+10:0,...ticks.map(v=>tw(tl(v),ts)+9));
  const step=(w-l-r)/N,xw=Math.max(...o.x.slice(a,b+1).map(s=>tw(s,m?12:15))),flat=xw<step-3,bt=flat?(m?26:32):xw+16,pw=H-t-bt;
  const y=v=>fl!=null&&v<fl?t+pw-bd+bd*(.28+.5*(fl-v)/(fl-vm)):ce!=null&&v>ce?t+bu-bu*(.3+.7*(v-ce)/(vx-ce)):t+bu+(pw-bd-bu)*(1-(v-lo)/(hi-lo));X=i=>l+step*(i-a+.5);M={w,l,step,a,b};let h='',top='';const box=[];
  for(const v of ticks){h+=`<line x1="${l}" x2="${w-r}" y1="${y(v)}" y2="${y(v)}" stroke="${v===0?'#53616e':'#2a3540'}"/><text x="${l-7}" y="${y(v)+5}" text-anchor="end" font-size="${ts}" font-weight="700">${tl(v)}</text>`;const W=tw(tl(v),ts);box.push([l-7-W,y(v)-(m?5:7),l-7,y(v)+(m?5:6)])}
  /* bg: 견주어 볼 나머지 선. 숫자와 이름 없이 뒤에 흐리게 깐다(묶지 않는 자료에만) */
  if(o.bg&&!o.nm)o.bg.forEach(q=>{const p=q.slice(a,b+1).map((v,i)=>v==null?null:X(i+a).toFixed(1)+','+y(v).toFixed(1)).filter(Boolean);h+=`<polyline points="${p.join(' ')}" fill="none" stroke="#6b7a88" stroke-width="${m?1:1.4}" opacity=".5"/>`});
  if(o.base)h+=`<line x1="${l}" x2="${w-r}" y1="${y(o.base[0])}" y2="${y(o.base[0])}" stroke="#fff" stroke-width="1.5" stroke-dasharray="6 5"/><text x="${l+6}" y="${y(o.base[0])-7}" font-size="${m?13:18}" font-weight="800">${o.base[1]}</text>`,box.push([l+6,y(o.base[0])-(m?17:22),l+6+tw(o.base[1],m?13:18),y(o.base[0])-4]);
  if(fs<=b){const fx=l+step*(Math.max(fs,a)-a);h+=`<rect x="${fx}" y="${t-10}" width="${w-r-fx}" height="${H-bt-t+10}" fill="#fff" opacity=".06"/><text x="${w-r-6}" y="${t+(m?4:6)}" text-anchor="end" font-size="${m?13:18}" font-weight="800">${fn}</text>`;const W=tw(fn,m?13:18);box.push([w-r-6-W,t-(m?8:11),w-r-6,t+(m?6:9)])}
  (o.ev||[]).forEach(([i,n])=>{if(i<a||i>b)return;const W=tw(n,m?13:18),ex=Math.max(l+2,Math.min(X(i)-W/2,w-r-W));h+=`<text x="${ex}" y="${t+(m?4:6)}" font-size="${m?13:18}" font-weight="800">${n}</text><line x1="${X(i)}" x2="${X(i)}" y1="${t+(m?9:13)}" y2="${H-bt}" stroke="#fff" stroke-width="1.3" stroke-dasharray="3 5" opacity=".55"/>`;box.push([ex,t-(m?8:11),ex+W,t+(m?6:9)])});
  const every=Math.ceil((m?12:16)/step);
  for(let i=a;i<=b;i++){if((b-i)%every)continue;h+=flat?`<text x="${X(i)}" y="${H-bt+(m?18:24)}" text-anchor="middle" font-size="${m?12:15}" font-weight="700">${o.x[i]}</text>`:`<text transform="translate(${X(i)+(m?4:5)},${H-bt+8}) rotate(-90)" text-anchor="end" font-size="${m?11:15}" font-weight="700">${o.x[i]}</text>`}
  const hit=q=>box.some(k=>q[0]<k[2]&&q[2]>k[0]&&q[1]<k[3]&&q[3]>k[1]);
  const S=on().sort((p,q)=>!dim(p)-!dim(q)),ends=[],todo=[];let far=0;
  const segs=[];
  S.forEach(s=>{let d='',d2='',d3='',pen='M',last;if(dim(s)){for(let i=a;i<=b;i++){if(s.v[i]==null){pen='M';continue}d+=pen+X(i).toFixed(1)+','+y(s.v[i]).toFixed(1);pen='L';last=i}if(last!=null)ends.push([y(s.v[last]),s,last]);h+=`<path d="${d}" fill="none" stroke="${s.c}" stroke-width="${m?1.4:2}" opacity=".16"/>`;return}for(let i=a;i<=b;i++){const v=s.v[i];if(v==null){if(!o.join)pen='M';continue}if(i===o.cut)pen='M';
    if(bar){const bw=step*.74;h+=`<rect class="p" data-i="${i}" x="${X(i)-bw/2}" width="${bw}" y="${Math.min(y(v),y(0))}" height="${Math.max(1,Math.abs(y(0)-y(v)))}" fill="${v<0&&s.neg||s.c}"${i===o.part?' opacity=".5"':s.gd&&i>=s.fc?` fill-opacity=".3" stroke="${s.c}" stroke-width="${m?1.2:1.8}" stroke-dasharray="${m?'3 2':'5 3'}"`:''}/>`}
    else{const F=o.fc!=null&&i>=o.fc||s.fc!=null&&i>=s.fc,pt=X(i).toFixed(1)+','+y(v).toFixed(1);if(F)d2+=pen=='L'?`M${X(last).toFixed(1)},${y(s.v[last]).toFixed(1)}L${pt}`:'M'+pt;else if(i===o.part)d3=(pen=='L'?`M${X(last).toFixed(1)},${y(s.v[last]).toFixed(1)}L`:'M')+pt;else d+=pen+pt;if(pen=='L')segs.push([X(last),y(s.v[last]),X(i),y(v),s]);pen='L';top+=`<circle class="p" data-i="${i}" cx="${X(i)}" cy="${y(v)}" r="${m?(N>26?2.2:3):N>40?3:4.3}" ${F?`fill="#161d25" stroke="${s.c}" stroke-width="${m?1.4:2}"`:`fill="${s.c}" stroke="#161d25" stroke-width="1.3"`}${i===o.part?' opacity=".5"':''}/>`}
    last=i;if(!((o.yr&&!me.solo&&S.length>3||o.hue&&m&&N>26)&&(b-i)%4))todo.push([i,v,s])}
   if(d)h+=`<path d="${d}" fill="none" stroke="${s.c}" stroke-width="${m?2.3:3.2}" stroke-linejoin="round"/>`;
   if(d3)h+=`<path d="${d3}" fill="none" stroke="${s.c}" stroke-width="${m?2.3:3.2}" opacity=".5"/>`;
   if(d2)h+=`<path d="${d2}" fill="none" stroke="${s.c}" stroke-width="${m?2.3:3.2}" stroke-dasharray="${m?'4 3':'7 5'}"/>`;
   if(last!=null)ends.push([y(s.v[last]),s,last])});
  if(fl!=null)top+=`<rect x="${l}" y="${y(fl)+1}" width="${w-r-l+4}" height="${bd+4}" fill="#161d25" opacity=".72"/>`;
  if(ce!=null)top+=`<rect x="${l}" y="${t-6}" width="${w-r-l+4}" height="${y(ce)-t+5}" fill="#161d25" opacity=".72"/>`;
  /* 선이 중간에 끊긴 것은 오른쪽 끝이 아니라 끊긴 자리 옆에 이름을 단다 */
  const cutName=names?ends.filter(e=>e[2]<b-1):[];
  /* 숫자: 최신부터, 다른 숫자·선과 안 겹치는 자리를 찾는다. 자리가 없으면 그 점만 비운다 */
  const cross=q=>segs.reduce((c,[x1,y1,x2,y2])=>{if(x2<q[0]||x1>q[2])return c;const at=x=>y1+(y2-y1)*(x-x1)/(x2-x1),u=at(Math.max(q[0],x1)),v=at(Math.min(q[2],x2));return c+(Math.max(u,v)>q[1]+2&&Math.min(u,v)<q[3]-2?1:0)},0);
  cutName.forEach(([yy,s,i])=>{const z=m?13:19,W=tw(s.n,z),g=m?6:9,Q=[[g,m?4:6],[g,-g],[g,z+g/2],[-W/2,-z-g],[-W/2,z*2+g]].map(([dx,dy],k)=>{const x=Math.max(l+2,Math.min(X(i)+dx,w-r-W)),q=[x-1,yy+dy-z*.78,x+W+1,yy+dy+3];return{x,y:yy+dy,q,c:k*.3+cross(q)*2+(hit(q)?5:0)+(q[1]<0||q[3]>H-bt?20:0)}}).sort((p,q)=>p.c-q.c)[0];
   box.push(Q.q);top+=`<text x="${Q.x}" y="${Q.y}" font-size="${z}" font-weight="800" fill="${s.c}" stroke="#161d25" stroke-width="3.5" paint-order="stroke">${s.n}</text>`});
  /* 선이 여럿이고 칸이 좁으면 숫자 뒤 %는 뺀다(단위는 제목에 있다) */
  const slim=!bar&&S.length>1&&step<tw('-10%',z)*1.1;
  const sz=([i,v,s])=>{const big=s.gd?i<s.fc&&!s.v.slice(i+1,s.fc).some(q=>q!=null):bar?i>o.x.length-3&&ends.some(e=>e[1]==s&&e[2]==i):i==o.x.length-1||ends.some(e=>e[1]==s&&e[2]==i),z0=big?z*1.18:z,tx=(!s.gd&&s.fc!=null&&i>=s.fc&&ends.some(e=>e[1]==s&&e[2]==i)?'추정 ':'')+(slim?f(v).replace('%',''):f(v)),w0=tw(tx,z0),zz=bar&&w0>step*1.9?Math.max(z0*.8,z0*step*1.9/w0):z0;return{big,tx,zz,W:tw(tx,zz),hh:zz*.76}};
  /* 막대 숫자: 겹치면 겹친 숫자 바로 위까지만 올린다. 놓는 순서를 몇 가지 해 보고 가장 덜 뜨는 순서를 쓴다 */
  const lift=(i,v,W,hh,bx)=>{let by=y(v)-5;for(let k=0;k<30;k++){const c=bx.filter(e=>X(i)-W/2-.5<e[2]&&X(i)+W/2+.5>e[0]&&by-hh-1<e[3]&&by+1>e[1]);if(!c.length)break;by=Math.min(...c.map(e=>e[1]))-1.5}return by-y(v)};
  /* 0보다 작은 막대의 숫자는 겹치면 아래로 내린다 */
  const sink=(i,v,W,hh,bx)=>{let by=y(v)+hh+4;for(let k=0;k<30;k++){const c=bx.filter(e=>X(i)-W/2-.5<e[2]&&X(i)+W/2+.5>e[0]&&by-hh-1<e[3]&&by+1>e[1]);if(!c.length)break;by=Math.max(...c.map(e=>e[3]))+hh+1.5}return by-y(v)};
  let list=[...todo].sort((p,q)=>q[0]-p[0]||q[1]-p[1]);
  if(bar&&o.all){const par=k=>[...list].sort((p,q)=>(p[0]+k)%2-(q[0]+k)%2),cost=l=>{const bx=[...box];return l.reduce((c,q)=>{const{W,hh}=sz(q),d=lift(q[0],q[1],W,hh,bx),by=y(q[1])+d;bx.push([X(q[0])-W/2-.5,by-hh-1,X(q[0])+W/2+.5,by+1]);return c+(d+5)**2+(by-hh<0?1e4:0)},0)};
   list=[list,par(0),par(1),[...list].sort((p,q)=>p[1]-q[1]),[...list].reverse()].map(l=>[cost(l),l]).sort((p,q)=>p[0]-q[0])[0][1]}
  /* 선 숫자: 같은 달에서 맨 위 선은 위쪽, 맨 아래 선은 아래쪽을 먼저 본다. 놓는 순서를 몇 가지 해 보고 가장 덜 흩어지는 것을 쓴다 */
  const rk={};if(!bar)todo.forEach(([i,v])=>(rk[i]??=[]).push(v));
  const side=(i,v)=>{const r=rk[i];return r.length<2?0:v>=Math.max(...r)?1:v<=Math.min(...r)?-1:0};
  const place=list=>{const n0=box.length;let out='',cost=0,far=0;list.forEach(([i,v,s])=>{const{big,tx,zz,W,hh}=sz([i,v,s]),g=m?5:8,sd=bar?0:side(i,v);let best,bs=99;
    const cand=bar?[[0,v<0?hh+4:-5],...(o.all?[[0,(v<0?sink:lift)(i,v,W,hh,box)]]:[])]:[[0,-g],[0,g+hh],[W*.45,-g],[-W*.45,-g],[W*.45,g+hh],[-W*.45,g+hh],[0,-g-hh*1.1],[0,g+hh*2.1],...(o.all?[[W*.5,-g-hh*1.1],[-W*.5,-g-hh*1.1],[W*.5,g+hh*2.1],[-W*.5,g+hh*2.1],[0,-g-hh*2.3],[0,g+hh*3.3],[0,-g-hh*3.5],[0,g+hh*4.5]]:[])];
    cand.forEach(([dx,dy],k)=>{const cx=Math.min(X(i)+dx,w-r+W/2,w-W/2-1),by=y(v)+dy,q=[cx-W/2-(bar?.5:1.5),by-hh-1,cx+W/2+(bar?.5:1.5),by+1];if(q[1]<0||q[3]>H-bt+3||hit(q)||(o.all&&names&&q[2]>w-r+(m?11:17)))return;const sc=k*.35+(bar?0:cross(q)*1.5+(k>5?2:0)+(k>9?9:0)+(sd&&(sd>0)!=(dy<0)?.8:0));if(sc<bs){bs=sc;best=[cx,by,q,k]}});if(!bar&&(!best||best[3]>5))far++;cost+=best?bs:12;
    if(!best)return;box.push(best[2]);out+=`<text x="${best[0]}" y="${best[1]}" text-anchor="middle" font-size="${zz}" font-weight="800" fill="${bar&&!o.hue?(big?Y:'#fff'):v<0&&s.neg||s.c}" stroke="#161d25" stroke-width="3.5" paint-order="stroke">${tx}</text>`});box.length=n0;return{out,cost,far}};
  /* 선 숫자 자리: 점마다 위·아래·옆 후보를 두고, 선이나 남의 점을 덮는 만큼 벌점을 준다. 모든 숫자를 놓고 겹치는 것부터 옮겨 가며 벌점 합이 가장 작은 배치를 고른다 */
  const solve=()=>{const wd=N>24&&S.length>1,g=m?4:7,lim=names?w-r+(m?11:17):w-1,dots=todo.map(([i,v,s])=>[X(i),y(v),s]);
   const L=list.map(([i,v,s])=>{const k=sz([i,v,s]),{W,hh}=k,px=X(i),py=y(v),sd=side(i,v),C=[],sg=segs.filter(e=>e[2]>px-W*1.15-3&&e[0]<px+W*1.15+3),dt=dots.filter(e=>Math.abs(e[0]-px)<W*1.15+5);
    const add=(cx,by,c,gap)=>{cx=Math.max(W/2+1,Math.min(cx,lim-W/2));const q=[cx-W/2-1,by-hh-1,cx+W/2+1,by+1];if(q[1]<0||q[3]>H-bt+3)return;
     if(hit(q))c+=5;let own=0;
     sg.forEach(([x1,y1,x2,y2,o])=>{if(x2<=q[0]||x1>=q[2])return;const at=x=>y1+(y2-y1)*(x-x1)/(x2-x1),A=at(Math.max(q[0],x1)),B=at(Math.min(q[2],x2)),n=Math.min(q[3]-2,Math.max(A,B))-Math.max(q[1]+2,Math.min(A,B));if(Math.max(A,B)>q[1]+2&&Math.min(A,B)<q[3]-2)o==s?own=Math.max(own,Math.abs(A-(q[1]+q[3])/2)<hh*.35&&Math.abs(B-(q[1]+q[3])/2)<hh*.35?1.6:1):c+=1+Math.max(0,n)/hh*.8});c+=own*3.6;
     dt.forEach(([x,Y,o])=>{if(o==s){if(x!=px){if(x>q[0]-3&&x<q[2]+3&&Y>q[1]-3&&Y<q[3]+3)c+=2;if(NEAR&&Math.hypot(cx-x,by-hh/2-Y)<Math.hypot(cx-px,by-hh/2-py))c+=3}return}if(x>q[0]-2&&x<q[2]+2&&Y>q[1]-2&&Y<q[3]+2)c+=2.6;else if(x==px&&gap>1&&(Y-py)*(by-hh/2-Y)>0)c+=.7;if(k.big&&x==px&&Math.abs(by-hh/2-Y)<Math.abs(by-hh/2-py)-2)c+=1.6});
     C.push({cx,by,q,c,gap})};
    for(let n=0;n<(wd?18:13);n++){const e=n*hh*.5,c=n*.62+(n>2?(n-2)*(wd?.2:.5):0);(wd&&n>4?[[0,0],[-.4,.3],[.4,.3]]:[[0,0],[-.32,.25],[.32,.25],[-.58,.5],[.58,.5]]).forEach(([d,h])=>{add(px+d*W,py-g-e,c+h+(sd<0?.8:0),e);add(px+d*W,py+g+hh+e,c+h+(sd>0?.8:.12),e)})}
    [-1,1].forEach(d=>add(px+d*(W/2+g+1),py+hh/2,.7,0));
    if(!C.length)add(px,Math.max(hh+2,Math.min(py-g,H-bt)),9,0);C.sort((p,q)=>p.c-q.c);return{i,v,s,k,C,at:C[0]}});
   const near=L.map((p,a)=>L.filter((q,b)=>a!=b&&Math.abs(X(p.i)-X(q.i))<(p.k.W+q.k.W)*.5+(p.k.W+q.k.W)*.58+4)),lap=(p,q)=>p&&q&&p.q[0]<q.q[2]&&p.q[2]>q.q[0]&&p.q[1]<q.q[3]&&p.q[3]>q.q[1];
   const L2=L.map((p,a)=>[p,near[a]]).filter(e=>e[0].C.length);let best;
   (wd?[[...L2].sort((p,q)=>p[0].i-q[0].i||q[0].v-p[0].v),[...L2].sort((p,q)=>q[0].i-p[0].i||p[0].v-q[0].v)]:[L2,[...L2].reverse(),[...L2].sort((p,q)=>p[0].v-q[0].v),[...L2].sort((p,q)=>q[0].v-p[0].v),[...L2].sort((p,q)=>(p[0].i%2)-(q[0].i%2))]).forEach((od,t)=>{L2.forEach(([p])=>p.at=t%2?null:p.C[0]);
    for(let n=0;n<(wd?9:14);n++){let mv=0;od.forEach(([p,N])=>{let bc=1e9,bq;for(const q of p.C){if(q.c>=bc)break;let c=q.c;for(const k of N){if(!k.at)continue;if(lap(q,k.at))c+=26;else if(k.i==p.i&&(q.by-k.at.by)*(p.v-k.v)>0)c+=1.3;if(c>=bc)break}if(c<bc){bc=c;bq=q}}if(bq!=p.at){p.at=bq;mv++}});if(!mv)break}
    let c=0,ov=0,far=0;L2.forEach(([p,N])=>{const o=N.filter(k=>lap(p.at,k.at)).length;c+=p.at.c+o*6+N.filter(k=>k.i==p.i&&(p.at.by-k.at.by)*(p.v-k.v)>0).length*.65;ov+=o/2;if(p.at.gap>p.k.hh*1.2||p.at.c>3.4)far++});if(!best||c<best.c)best={c,far:Math.min(L2.length,far+ov*2),at:L2.map(([p])=>p.at)}});
   return{far:best?best.far:0,cost:best?best.c:0,out:L2.map(([p],n)=>{const q=best.at[n];return`<text x="${q.cx}" y="${q.by}" text-anchor="middle" font-size="${p.k.zz}" font-weight="800" fill="${p.s.c}"${p.i===o.part?' opacity=".5"':''} stroke="#161d25" stroke-width="3.5" paint-order="stroke">${p.k.tx}</text>`}).join('')}};
  const pick=bar?place(list):solve();top+=pick.out;far=pick.far;me.cost=pick.cost/(list.length||1);
  me.crowd=far/(list.length||1);me.pts=N;
  /* 보이는 기간에 값이 없는 것은 아래 이름에서도 뺀다 */
  me.key.forEach(([n,k])=>{const q=o.s.find(q=>q.n==n);k.style.display=q.v.slice(a,b+1).some(v=>v!=null)?'':'none'});
  if(names){const g=m?14.5:21;cutName.forEach(e=>ends.splice(ends.indexOf(e),1));ends.sort((p,q)=>p[0]-q[0]);let min=t;ends.forEach(e=>{e[0]=Math.max(e[0],min);min=e[0]+g});let max=H-bt;[...ends].reverse().forEach(e=>{e[0]=Math.min(e[0],max);max=e[0]-g});
   ends.forEach(([yy,s])=>top+=`<text x="${w-r+(m?13:20)}" y="${yy+(m?4:6)}" font-size="${m?13:19}" font-weight="800" fill="${s.c}"${dim(s)?' opacity=".22"':''}>${s.n}</text>`)}
  me.at=(px,py)=>{if(py>H-bt)return;if(px>w-r)return names?ends.map(e=>[Math.abs(e[0]-py),e[1].n]).sort((p,q)=>p[0]-q[0]).filter(e=>e[0]<12).map(e=>e[1])[0]||null:null;
   const k=Math.max(a,Math.min(b,(px-l)/step+a-.5)),i=Math.min(b-1,Math.floor(k)),L=S.filter(s=>s.v[i]!=null&&s.v[i+1]!=null).map(s=>{const p=y(s.v[i]),q=y(s.v[i+1]);return[Math.abs(p+(q-p)*(k-i)-py)/Math.hypot(1,(q-p)/step),s.n]}).sort((p,q)=>p[0]-q[0])[0];return L&&L[0]<(m?16:22)?L[1]:null};
  svg.setAttribute('viewBox',`0 0 ${w} ${H}`);
  svg.innerHTML=`<rect class="cur" y="${t-10}" width="${step}" height="${H-t+10}" fill="#FFCB05" opacity="0"/><g fill="#fff">${h}${top}</g><rect class="sel" y="${t}" height="${H-t}" fill="#FFCB05" opacity=".16" width="0"/><rect class="ax" x="0" y="${H-bt}" width="${w}" height="${bt}" fill="transparent" style="cursor:ew-resize;touch-action:none"/>`;
  const ax=svg.querySelector('.ax'),sel=svg.querySelector('.sel');let s0=null,s1;
  ax.onpointerdown=e=>{s0=s1=idx(e);ax.setPointerCapture(e.pointerId)};
  ax.onpointermove=e=>{if(s0==null)return;s1=idx(e);const p=Math.min(s0,s1),q=Math.max(s0,s1);sel.setAttribute('x',X(p)-step/2);sel.setAttribute('width',p==q?0:step*(q-p+1))};
  ax.onpointerup=()=>{if(s0==null)return;const p=o.nm?o.of[Math.min(s0,s1)][0]:s0,q=o.nm?o.of[Math.max(s0,s1)].at(-1):s1,fw=s1>s0,bk=s1<s0;s0=null;if(fw){grp.a=p;grp.b=q}else if(bk){const k=grp.b-grp.a+1;grp.a=Math.max(0,grp.a-k);grp.b=grp.a+k-1}else return;fit()};
  ax.onpointercancel=()=>{s0=null;sel.setAttribute('width',0)}}
 const idx=e=>{const R=svg.getBoundingClientRect();return Math.max(M.a,Math.min(M.b,M.a+Math.floor(((e.clientX-R.left)/R.width*M.w-M.l)/M.step)))};
 svg.ondblclick=()=>{grp.a=0;grp.b=n-1;fit()};
 const clr=()=>{tip.style.display='none';svg.querySelector('.cur')?.setAttribute('opacity',0);svg.querySelectorAll('.p[data-f]').forEach(c=>{c.setAttribute('fill',c.dataset.f);delete c.dataset.f})};
 const show=i0=>{clr();const i=o.nm?o.bin(i0):i0;if(i<0||i>=o.x.length)return;const hv=on().filter(s=>s.v[i]!=null&&!dim(s));if(!hv.length)return;const c=svg.querySelector('.cur');c.setAttribute('x',X(i)-M.step/2);c.setAttribute('opacity',.1);
  svg.querySelectorAll(`.p[data-i="${i}"]`).forEach(c=>{c.dataset.f=c.getAttribute('fill');c.setAttribute('fill',o.hue?'#fff':Y)});
  tip.innerHTML=o.x[i]+(o.fc!=null&&i>=o.fc?' 전망':i===o.part?' 집계 중':'')+hv.sort((p,q)=>q.v[i]-p.v[i]).map(s=>`<br><span style="color:${s.v[i]<0&&s.neg||s.c}">${s.n} ${s.fc!=null&&i>=s.fc?s.gd?'가이던스 ':'추정 ':''}${(f.tip||f)(s.v[i])}${/\d$/.test(f(s.v[i]))?o.u||'':''}</span>`).join('');tip.style.display='block';
  const R=svg.getBoundingClientRect(),px=X(i)/M.w*R.width,W=tip.offsetWidth;tip.style.top='6px';tip.style.left=Math.max(0,Math.min(R.width-W,px>R.width/2?px-W-14:px+14))+'px'};
 if(O.solo){const set=n=>{if(n===undefined||n==me.solo||on().length<2&&!n)return;me.solo=n;paint()},mv=e=>{const R=svg.getBoundingClientRect(),k=M.w/R.width;set(me.at((e.clientX-R.left)*k,(e.clientY-R.top)*k))};
  svg.addEventListener('pointermove',mv);svg.addEventListener('pointerdown',mv);svg.addEventListener('pointerleave',e=>e.pointerType=='mouse'&&set(null));
  key.forEach(([n,k])=>{k.onpointerenter=e=>e.pointerType=='mouse'&&set(n);k.onpointerleave=()=>set(null);k.addEventListener('click',()=>{me.solo=null},true)})}
 svg.addEventListener('pointermove',e=>{const i=idx(e),k=o.nm?o.of[i][0]:i;grp.list.forEach(c=>c.show(k))});svg.addEventListener('pointerleave',()=>grp.list.forEach(c=>c.clr()));
 /* 숫자가 선에서 멀어지는 비율(crowd)이 크면: 처음 화면은 기간을 줄이고, 넓게 볼 때는 한 단계 더 크게 묶는다(분기까지만) */
 const bad=(k=.12)=>grp.list.some(c=>c.crowd>k),all=()=>grp.list.forEach(c=>c.draw());
 const fit=()=>{grp.list.forEach(c=>c.clr());for(grp.ex=0;;grp.ex++){all();if(grp.ex>1||!BIN.some(([,g])=>g(o.x[0]))||(o.nm?o.x.length:grp.b-grp.a+1)<20||!bad(.3))break}};
 const me={draw,show,clr,key,crowd:0,cost:0,pb:0,tall:1,solo:null};grp.list.push(me);draw();
 /* 숫자가 몰리면 한도(TALL)까지만 키우고, 그래도 몰리면 처음 보이는 기간을 줄인다 */
 if(!O.bar)while(me.crowd>.06&&(tiny()?O.hm:O.h)*me.tall<TOP()){me.tall+=.1;draw()}
 if(!o.nm&&!O.join&&!O.whole){const lo=tiny()?10:O.fc!=null?16:13;while(bad()&&grp.b-grp.a+1>lo){grp.a++;all()}}else if(o.nm&&bad(.3))fit()}

/* ---- 여기부터는 두 페이지가 같이 쓰는 작은 도구 ---- */
const nav=document.getElementById('nav'),main=document.getElementById('main');
const card=(p,t,u,src,o)=>{const c=$(`<div class="card"><h2>${t} <span>(${u})</span></h2><div class="chart"></div><div class="src">자료: ${src}</div></div>`);p.append(c);if(o.s.length>1){c.lg=$('<div class="lg"></div>');p.append(c.lg);c.classList.add('hl')}chart(c,o)};
/* 주제 묶음: 굵은 선과 큰 제목. 둘 이상이면 위에 바로 가는 줄을 붙인다 */
const sec=(p,t,sub)=>{const e=$(`<section class="grp"><h3>${t}${sub?` <small>${sub}</small>`:''}</h3></section>`);p.append(e);return e};
const jump=p=>{const gs=[...p.querySelectorAll(':scope>.grp')];if(gs.length<2)return;const j=$('<div class="jump"></div>');gs.forEach(g=>{const b=$(`<button>${g.querySelector('h3').firstChild.textContent.trim()}</button>`);b.onclick=()=>g.scrollIntoView({behavior:'smooth'});j.append(b)});gs[0].before(j)};
/* 차트 아래 설명 세 줄: 무슨 숫자인지, 어디서 왔는지, 왜 보는지 */
const note=(p,a,b,c)=>p.append($(`<div class="note"><div><b>숫자</b>${a}</div><div><b>출처</b>${b}</div><div><b>의미</b>${c}</div></div>`));
const foot=(p,a)=>p.append($(`<div class="card foot">${a.map(([b,t])=>`<p><b>${b}</b> ${t}</p>`).join('')}</div>`));
const mon=m=>m.slice(2,4)+'년 '+ +m.slice(5)+'월',num=v=>Math.round(v).toLocaleString('en-US');
/* YoY. raw 를 남겨 두면 차트가 달을 묶을 때 합계끼리 다시 나눈다 */
const yoy=(v,k)=>Object.assign(v.map((x,i)=>x!=null&&v[i-k]>0?(x/v[i-k]-1)*100:null),{raw:v,k,d:0});
/* '1Q18' 부터 b 까지 빠짐없이 */
const quarters=(a,b)=>{const o=[];let q=+a[0],y=+a.slice(2);for(;;){const s=q+'Q'+String(y).padStart(2,'0');o.push(s);if(s==b||o.length>200)return o;if(++q>4)q=1,y++}};
const qk=s=>+s.slice(2)*4+ +s[0];
/* 금액 단위: 가장 큰 값이 만 단위를 넘으면 bil 로 */
const usd=v=>{const m=Math.max(...v.flat().map(x=>Math.abs(x||0)));return m>=2e4?['bil USD',1e3]:['mil USD',1]};
/* 칸 폭에 이름을 맞춘다 */
const fit=(t,w,z,min=12)=>{let k=z;while(k>min&&tw(t,k)>w)k-=.5;return k};
/* 탭: [[이름, [[주소, 이름, 그리는 함수] …]] …] */
function site(TABS,ready){
 const at=()=>{const h=decodeURIComponent(location.hash.slice(1)).split('/')[0];for(const t of TABS)for(const s of t[1])if(s[0]==h)return[t,s];return[TABS[0],TABS[0][1][0]]};
 const go=()=>{const[t,s]=at();nav.className=TABS.length%3==1||TABS.length==8?'n4':'';nav.innerHTML=TABS.map(e=>`<a href="#${e[1][0][0]}"${e==t?' class="on" aria-current="page"':''}>${e[0]}</a>`).join('');for(const g in groups)delete groups[g];main.innerHTML='';
  if(t[1].length>1)main.append($(`<div class="sub">${t[1].map(e=>`<a href="#${e[0]}"${e==s?' class="on" aria-current="true"':''}>${e[1]}</a>`).join('')}</div>`));s[2](main);jump(main)};
 /* 다른 화면에 갔다가 뒤로 오면 보던 자리로 돌아간다. 자리는 방문 기록에 적어 두고, 표가 늦게 그려지면 잠깐 기다린다 */
 let t0,back=0;history.scrollRestoration='manual';const keep=()=>{clearTimeout(t0);t0=0;try{history.replaceState({...history.state,y:Math.round(scrollY)},'')}catch(e){}};
 addEventListener('scroll',()=>{if(!back&&!t0)t0=setTimeout(keep,200)},{passive:true});addEventListener('click',e=>{if(e.target.closest&&e.target.closest('a[href]'))keep()},true);
 for(const k of['wheel','touchstart','keydown','pointerdown'])addEventListener(k,()=>back=0,{passive:true});
 const place=()=>{clearTimeout(t0);t0=0;const y=history.state&&history.state.y||0,n=back=y?Date.now()+3000:0;scrollTo(0,y);if(!y)return;const f=()=>{if(back!=n)return;if(Math.abs(scrollY-y)>2)scrollTo(0,y);if(Date.now()<n&&(Math.abs(scrollY-y)>2||Date.now()<n-2400))requestAnimationFrame(f);else back=0};f()};
 return document.fonts.load("800 16px '42dot Sans'").catch(()=>[]).then(L=>{if(!L.length)HW=0;go();place();addEventListener('hashchange',()=>{go();place()});let f=phone();addEventListener('resize',()=>{if(phone()!=f){f=phone();go()}});ready&&ready(go)})}

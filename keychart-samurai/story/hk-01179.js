PG['hk:01179']=A=>{const{S,o,c,N,X}=A,sec=(t,b)=>`<div class="sec">${t}</div>`+b,box=(h,u,b)=>`<section><h2>${h}${u?` <small>(${u})</small>`:''}</h2>${b}</section>`,who=L=>`${L.length==3?'<style>@media(min-width:601px){.who.w3{grid-template-columns:1fr 1fr 1fr}.who.w3>div{grid-column:auto!important}}</style>':''}<div class="who w${L.length}">${L.map(w=>`<div style="--c:${w[1]}"><b>${w[0]}</b><i>${w[2]}</i>${w.slice(3).map(p=>`<p>${p}</p>`).join('')}</div>`).join('')}</div>`,
 wd=(t,z)=>[...(t+'')].reduce((s,q)=>s+(/[가-힣]/.test(q)?.95:q=='%'?.66:/[,.·’ ]/.test(q)?.3:.6),0)*z,
 LB=(W,top,bot)=>{const B=[],hit=q=>B.some(b=>q[0]<b[2]&&b[0]<q[2]&&q[1]<b[3]&&b[1]<q[3]);return{B,pt(x,y,r=3){B.push([x-r,y-r,x+r,y+r])},seg(p,q){const n=Math.max(1,Math.ceil(Math.hypot(q[0]-p[0],q[1]-p[1])/7));for(let i=0;i<=n;i++)this.pt(p[0]+(q[0]-p[0])*i/n,p[1]+(q[1]-p[1])*i/n,1.5)},put(x,y,t,z,c,o={}){const w=wd(t,z),L=o.at||[[0,-9],[0,z+7],[0,-15],[0,z+13],[0,-22],[0,z+20]];for(const l of L){let a=x+l[0],Y=y+l[1];a=Math.max(w/2+2,Math.min(W-w/2-2,a));const q=[a-w/2-1,Y-z*.8,a+w/2+1,Y+2];if(q[1]<top-z||q[3]>bot||hit(q)&&!(o.force&&l==L.at(-1)))continue;B.push(q);return T(a,Y,t,z,c,'middle',800,' class="ln"')}return''}}},
 /* 연도 축 여러 선. ser:{n,c,p:[[x,v]],w,step,dash,every,z} */
 xy=q=>A.put((W,off)=>{const m=W<500,h=m?q.hm||320:q.h||400,r=m?q.rm??120:q.r??190,z=m?13:18,P=q.ser.filter(s=>!off?.has?.(s.n)),V=P.flatMap(s=>s.p.map(p=>p[1])),x=v=>(m?14:22)+(v-q.x0)/(q.x1-q.x0)*(W-r-(m?24:36)),y=sc(q.lo??Math.min(...V),q.hi??Math.max(...V),m?28:36,h-(m?34:42)),L=LB(W-r+(m?8:16),8,h-(m?24:30)),F=q.f||(v=>f(v));let s='';
  for(const[k,t,hid]of q.tk){if(m&&hid===0)continue;s+=`<line x1="${x(k)}" x2="${x(k)}" y1="14" y2="${h-(m?24:30)}" stroke="#26313c"/>`+T(x(k),h-6,m&&/^20\d\d$/.test(t)&&q.tk.length>5?'’'+t.slice(2):t,m?12:16,'#fff','middle',700)}
  if(q.zero)s+=`<line x1="4" x2="${W-r}" y1="${y(0)}" y2="${y(0)}" stroke="#6b7a88"/>`;
  for(const l of P){const Q=[];l.p.forEach((p,i)=>{if(l.step&&i)Q.push([x(p[0]),y(l.p[i-1][1])]);Q.push([x(p[0]),y(p[1])])});l.Q=Q;for(let i=1;i<Q.length;i++)L.seg(Q[i-1],Q[i]);if(l.fill)s+=`<path d="M${Q[0][0]} ${y(q.lo??0)}L${Q.map(p=>p.join(' ')).join('L')}L${Q.at(-1)[0]} ${y(q.lo??0)}Z" fill="${l.c}" opacity=".2"/>`}
  for(const l of [...P].reverse())s+=`<path d="M${l.Q.map(p=>p.join(' ')).join('L')}" fill="none" stroke="${l.c}" stroke-width="${(l.w||3.5)*(m?.8:1)}" stroke-linejoin="round" ${l.dash?'stroke-dasharray="7 6"':''}/>`+l.p.map(p=>`<circle cx="${x(p[0])}" cy="${y(p[1])}" r="${m?3.5:5}" fill="${l.c}" data-t="${l.n}<br>${q.tx?q.tx(p[0]):Math.floor(p[0])} ${F(p[1])}${q.u||''}"/>`).join('');
  const E=P.map(l=>({l,y:y(l.p.at(-1)[1])+z*.35,h:z*2+(m?8:12)+(l.d?(m?14:20)*l.d.length:0)})).sort((a,b)=>a.y-b.y);for(let i=1;i<E.length;i++)E[i].y=Math.max(E[i].y,E[i-1].y+E[i-1].h+3);const ov=E.length?E.at(-1).y+E.at(-1).h-z-h+(m?26:32):0;if(ov>0){E.at(-1).y-=ov;for(let i=E.length-2;i>=0;i--)E[i].y=Math.min(E[i].y,E[i+1].y-E[i].h-3)}
  for(const e of E){const X0=W-r+(m?2:6);s+=T(X0,e.y,m&&e.l.nm||e.l.n,z,e.l.c,'start')+T(X0,e.y+z+(m?5:8),F(e.l.p.at(-1)[1])+(q.u||''),z+(m?3:5),e.l.c,'start');(e.l.d||[]).forEach((d,i)=>s+=T(X0,e.y+z+(m?5:8)+(m?15:21)*(i+1),d,m?11:15,'#fff','start',600))}
  const J=[];for(const l of P)l.p.forEach((p,i)=>{if(i<l.p.length-1&&!l.nolab)J.push([i==0?0:l.pr??1,l,p,i])});J.sort((a,b)=>a[0]-b[0]);for(const[,l,p,i]of J){if(m&&l.p.length>7&&i%2&&!l.step)continue;const a=l.p[i-1]?.[1]??p[1],b=l.p[i+1]?.[1]??p[1],up=p[1]>=(a+b)/2,Z=m?11.5:16,U=[[0,-9],[0,-15]],D=[[0,Z+6],[0,Z+12]];s+=L.put(x(p[0])+(l.step?(x(l.p[i+1][0])-x(p[0]))/2:0),y(p[1]),F(p[1])+(q.lu||''),Z,l.c,{at:l.step||l.up?U.concat(D):up?U.concat(D):D.concat(U)})}
  if(q.mk)s+=q.mk({x,y,W,h,m,L,r});return{s,h}},q.lg&&q.ser.map(s=>[s.n,s.c])),
 /* 가로축 눈금 */ lx=(lo,hi,a,b)=>v=>a+(v-lo)/(hi-lo)*(b-a),
 /* 연말 값: 4Q 값을 그 해 이름 자리에 */ yt=(a,b,k=1)=>{const R=[];for(let i=a;i<=b;i+=k)R.push([i,i+'']);return R},
 /* 분기 여러 선 */
 qls=q=>{const e=Math.max(...q.ser.map(l=>A.li(l[1]))),pd=Math.ceil((e+1-(q.a0||0))*(q.pd||.2)),P=q.ser;return A.qt({n:e+1+pd,a0:q.a0||0,lab:i=>i>e?'':ql(i),draw:(a,b1,W)=>{const g=grd(W,a,b1),b=Math.min(b1,e),m=g.m,h=m?q.hm||270:q.h||330,V=P.flatMap(l=>l[1].slice(a,b+1).filter(v=>!N0(v))),y=sc(q.lo??Math.min(...V),q.hi??Math.max(...V),m?22:28,h-(m?20:26)),L=LB(W,8,h),F=q.f||pc,u=q.u??'%';let s=q.zero?`<line x1="0" x2="${g.x(b)}" y1="${y(0)}" y2="${y(0)}" stroke="#6b7a88"/>`:'';const J=[];for(const l of P){let d='',pv=null;for(let i=a;i<=b;i++){const v=l[1][i];if(N0(v)){pv=null;continue}const p=[g.x(i),y(v)];d+=(pv?'L':'M')+p.join(' ');pv?L.seg(pv,p):L.pt(...p);pv=p;J.push([(b-i)%2,i,l,v])}s+=`<path d="${d}" fill="none" stroke="${l[2]}" stroke-width="${m?3:4}" stroke-linejoin="round"/>`}
  const z0=m?13:17;let E=P.filter(l=>!N0(l[1][b])).map(l=>({l,y:y(l[1][b])-2})).sort((p,r)=>p.y-r.y),eh=z0*2+(m?9:13);for(let i=1;i<E.length;i++)E[i].y=Math.max(E[i].y,E[i-1].y+eh);if(E.length&&E.at(-1).y>h-z0*1.4){E.at(-1).y=h-z0*1.4;for(let i=E.length-2;i>=0;i--)E[i].y=Math.min(E[i].y,E[i+1].y-eh)}for(const r of E){const X=g.x(b)+(m?8:13),t=m&&r.l[3]||r.l[0];s+=T(X,r.y,t,Math.min(z0,z0*(W-X-2)/wd(t,z0)),r.l[2],'start')+T(X,r.y+z0+(m?4:6),F(r.l[1][b])+u,z0+(m?3:5),r.l[2],'start')}
  J.sort((p,r)=>p[0]-r[0]||r[1]-p[1]);for(const[,i,l,v]of J){s+=`<circle class="hl" data-k="${i}" data-f="${l[2]}" cx="${g.x(i)}" cy="${y(v)}" r="${m?3.5:4.5}" fill="${l[2]}"/>`;if(i==b)continue;const t=F(v)+u,z=Math.max(m?10.5:12,fit(m?12:16,g.sw*1.6,[t])),o=P.filter(r=>r!=l).map(r=>r[1][i]).filter(v=>!N0(v)),up=o.length?v>=o[0]:v>=((l[1][i-1]??v)+(l[1][i+1]??v))/2;const U=[[0,-9],[0,-15]],D=[[0,z+6],[0,z+12]];s+=L.put(g.x(i),y(v),t,z,l[2],{at:up?U.concat(D):D.concat(U)})}
  return{s,h,tip:i=>i>e?'':ql(i)+P.filter(l=>!N0(l[1][i])).map(l=>`<br><span style="color:${l[2]}">●</span> ${l[0]} ${F(l[1][i])}${u}`).join('')}}})},
 rp=(h,o)=>{for(const k in o)h=h.replaceAll('@'+k,o[k]);return h};
 /* 키차트: 같은 분기 축에 칸을 위아래로. %는 선, 금액·개수는 막대(bar). pan=[{h,hm,cap,zero,s:[{n,nm,c,V,F,u,bar,est,d}]}], bd=[[시작,끝,글자,폰 글자,칸]] */
 const KP=q=>A.qt({n:q.n,a0:q.a0||0,draw:(a,b,W)=>{const m=W<500,R0=m?6:q.r||150,g=grd(W-R0,a,b),dn=b-a>28,z=m?(dn?10.5:12):dn?13.5:16,Z=m?13:17,tw=(t,k)=>[...t].reduce((u,v)=>u+(/[가-힣]/.test(v)?.92:v=='%'?.62:/[., ]/.test(v)?.28:.58),0)*k;let s='',y0=0;
  q.pan.forEach((p,pi)=>{const hd=m?Z*1.5*p.s.length:0,H=m?p.hm:p.h,cl=v=>p.cap?Math.max(p.cap[0],Math.min(p.cap[1],v)):v,C=p.s.flatMap(l=>l.V.slice(a,b+1).filter(v=>!N0(v)).map(cl)),br=p.s[0].bar,lo=Math.min(...C,br||p.zero?0:1e18),hi=Math.max(...C,br||p.zero?0:-1e18),lp=br?(dn?2.6:1.8):p.s.length>1?3:2.2,y=sc(lo,hi,y0+hd+z*lp,y0+hd+H-(br?lo<0?z*1.5:0:z*lp)),B=[],O=[];let t='';
   if(m)p.s.forEach((l,j)=>{const k=l.V.findLastIndex((v,i)=>i<=b&&!N0(v));s+=T(6,y0+Z*(1+1.5*j),l.n+' '+(l.F||pc)(l.V[k])+(l.u||'')+(l.d?' ('+(l.d.includes('Q')?'':ql(k)+' ')+l.d+')':''),Z,l.c,'start')});
   y0+=hd;(q.bd||[]).forEach(([i,j,tx,tm,on])=>{if(j<a||i>b||on!=null&&on!=pi)return;const x1=g.x(i)-g.sw/2,x2=g.x(j)+g.sw/2,w=m?tm||tx:tx,Y=y0+H-5;s+=R(x1,y0+2,x2-x1,H-2,'#202a34');const zz=Math.min(m?11:15,(x2-x1)/tw(w,1));B.push([(x1+x2)/2-tw(w,zz)/2,Y-zz,(x1+x2)/2+tw(w,zz)/2,Y+3]);t+=T((x1+x2)/2,Y,w,zz,'#fff','middle',700)});
   if(lo<=0)s+=HL(4,y(0),W-R0,y(0),'#8A97A3',1.5);
   const J=[],E=[];p.s.forEach((l,li)=>{let d='',pv=0,ld='';const P=[];for(let i=a;i<=b;i++){const v=l.V[i];if(N0(v)){pv=0;continue}const x=g.x(i),Y=y(cl(v)),es=l.est!=null&&i>=l.est,x1=x-g.sw*.42,Yt=Math.min(Y,y(0)),bh=Math.max(1.5,Math.abs(Y-y(0)));P.push([i,v,x,Y,es]);
     if(l.bar){O.push([x1,Yt,x1+g.sw*.84,Yt+bh]);s+=es?`<rect class="hl" data-k="${i}" data-f="none" x="${x1+1}" y="${Yt+1}" width="${g.sw*.84-2}" height="${Math.max(1,bh-1)}" fill="none" stroke="${l.c}" stroke-width="2" stroke-dasharray="5 4"/>`:HB(i,x1,Yt,g.sw*.84,bh,l.c)}
     else{O.push([x-4,Y-4,x+4,Y+4]);if(pv){const N=Math.ceil(Math.hypot(x-pv[0],Y-pv[1])/4);for(let k=1;k<N;k++){const X=pv[0]+(x-pv[0])*k/N,V=pv[1]+(Y-pv[1])*k/N;O.push([X-1.5,V-1.5,X+1.5,V+1.5])}}if(es&&pv)ld+='M'+pv.join(' ')+'L'+x+' '+Y;else d+=(pv?'L':'M')+x+' '+Y}pv=[x,Y]}
    if(d)s+=PT(d,l.c,m?2.4:3.5)+(ld?`<path d="${ld}" fill="none" stroke="${l.c}" stroke-width="${m?2.4:3.5}" stroke-dasharray="4 4"/>`:'');if(!l.bar)P.forEach(k=>s+=`<circle cx="${k[2]}" cy="${k[3]}" r="${k==P.at(-1)?(m?4:6):m?2.2:3.6}" fill="${k[4]?'#0f1419':l.c}" stroke="${l.c}" stroke-width="2"/>`);
    P.forEach((k,j)=>{const pr=P[j-1]?.[3]??k[3],nx=P[j+1]?.[3]??k[3],o=p.s.filter(o=>o!=l&&!N0(o.V[k[0]])).map(o=>o.V[k[0]]),tx=(l.F||pc)(k[1]).replace(m||dn?'%':'',''),w=tw(tx,z)+(m?1:2),X=Math.min(Math.max(w/2+1,k[2]),W-(m?0:R0-16)-w/2-1),up=l.bar?k[1]>=0:o.length?o.every(v=>v<k[1]||v==k[1]&&!li):(pr+nx)/2>=k[3],K=[];
      for(let u=0;u<(l.bar?26:18);u++)for(const sd of l.bar?[up?1:-1]:[1,-1]){const of=u*z*.25,Y=sd>0?k[3]-(l.bar?4:m?5:8)-of:k[3]+z*.8+(l.bar?4:m?5:8)+of,bx=[X-w/2,Y-z*.76,X+w/2,Y+1.5];if(bx[1]<y0+(m?0:pi?-6:z*.35)||bx[3]>y0+H+(m?9:10))continue;const hit=O.filter(r=>bx[0]<r[2]&&r[0]<bx[2]&&bx[1]<r[3]&&r[1]<bx[3]).length;K.push([bx,Y,(l.bar?hit*60:hit*7)+u*(l.bar?1:3)+(sd>0==up||l.bar?0:o.length?22:4)])}
      J.push({X,tx,c:l.c,K,b:null})});if(P.length){const k=P.at(-1);E.push([k[3]+4,l,k])}});
   const ov=(u,v)=>u[0]<v[2]&&v[0]<u[2]&&u[1]<v[3]&&v[1]<u[3];
   for(let r=0;r<14;r++)for(const j of r%2?J:[...J].reverse()){let be=1e9;for(const k of j.K){let c=k[2];for(const u of B)if(ov(k[0],u))c+=400;for(const o of J)if(o!=j&&o.b&&ov(k[0],o.b[0]))c+=90+r*25;if(c<be){be=c;j.b=k}}}
   const D=[];J.reverse().forEach(j=>{if(j.b&&![...B,...D].some(u=>ov(u,j.b[0]))){D.push(j.b[0]);t+=T(j.X,j.b[1],j.tx,z,j.c,'middle',800,' class="ln"')}});
   if(!m){E.sort((u,v)=>u[0]-v[0]);const eh=l=>Z*2.45+(l.d?Z*1.05:0);for(let i=0;i<E.length;i++)E[i][0]=Math.max(E[i][0],y0+Z*1.1,i?E[i-1][0]+eh(E[i-1][1]):0);let ob=y0+H+14;for(let i=E.length-1;i>=0;i--){E[i][0]=Math.min(E[i][0],ob-eh(E[i][1])+Z);ob=E[i][0]-Z}
   E.forEach(([Y,l,k])=>{const X=W-R0+16;s+=T(X,Y,l.n,Z,l.c,'start')+T(X,Y+Z*1.3,(l.F||pc)(k[1])+(l.u||''),Z+4,l.c,'start')+(l.d?T(X,Y+Z*2.3,l.d,14,l.c,'start',700):'')})}s+=t;y0+=H+(m?16:20)});
  return{s,h:y0-(m?10:14),R:R0,tip:i=>ql(i)+q.pan.flatMap(p=>p.s).filter(l=>!N0(l.V[i])).map(l=>row(l.n+(l.est!=null&&i>=l.est?' 전망':''),(l.F||pc)(l.V[i])+(l.u||''),l.c)).join('')}}});
 const PF=v=>(+v.toFixed(1)<0?'−':'')+Math.abs(v).toFixed(1)+'%',PI=v=>(Math.round(v)<0?'−':'')+Math.round(Math.abs(v))+'%';


const e=A.li(S.hf),
/* 분기 순증 = 분기 말 호텔 수(가맹+직영) 차이 */
AD=S.hf.map((v,i)=>i&&!N0(v)&&!N0(S.hf[i-1])?v+S.hl[i]-S.hf[i-1]-S.hl[i-1]:null),
key=KP({n:e+1,a0:qi('1Q18'),r:158,pan:[{h:235,hm:240,cap:[-22,22],s:[{n:'전체 호텔 YoY',c:YL,V:S.rpy,F:PI},{n:'기존 호텔 YoY',c:OR,V:S.ss,F:PI}]},{h:105,hm:110,s:[{n:'호텔 순증',c:BL,V:AD,F:pc,u:'곳',bar:1}]}]}),
yv=(i)=>S.hf[i]+S.hl[i],
ch=xy({x0:2019,x1:2025,lo:0,hi:14900,h:290,hm:300,r:130,rm:84,f:v=>f(v),u:'곳',tk:yt(2019,2025),tx:v=>v+'년 말',ser:[
{n:'진장',c:'#FF7A6B',p:[8514,9406,10613,11560,12448,13416,14132].map((v,i)=>[2019+i,v])},
{n:'화주',c:YL,w:6,p:[15,19,23,27,31,35,39].map((i,j)=>[2019+j,yv(i)])},
{n:'수뤼',c:BL,p:[4450,4895,5916,5983,6263,7002,7802].map((v,i)=>[2019+i,v])},
{n:'아투어',c:GN,p:[745,932,1210,1619,2015].map((v,i)=>[2021+i,v])}]}),
mx=qls({ser:[['가맹 수수료 비중',S.frs,YL,'수수료 비중'],['회사 전체 OPM',S.opm,GN,'OPM']],a0:28,h:310,hm:260,lo:8,hi:58,pd:.22}),
V=S.rpy&&o.hx.rpy[2026];
return sec('건물은 점주, 이름과 손님은 화주',rp(A.old('biz','호텔 점주에게 이름과 예약을 빌려주는 중국 호텔 체인'),{V:pc(V),a:pc(V*.03),b:pc(V*.065)}))
+sec('가맹 매출이 직영을 추월',A.old('brk'))
+sec('객실당 매출 제자리, 기존 호텔은 10분기째 감소',A.key('객실당 매출 YoY와 호텔 순증, 중국','분기, %, 곳',key,'연 지 18개월 넘은 기존 호텔은 감소, 전체는 새 호텔 덕에 제자리'))
+sec('1위 진장과 격차, 6년 새 절반으로',box('중국 호텔 체인별 호텔 수, 연말','곳',ch+who([['진장','#FF7A6B','중국 상하이, 세계 최대급 호텔 체인','2025년 말 14,132곳. 중저가 전 구간에서 점주가 겹침'],['수뤼',BL,'중국 베이징, 루자 호텔 운영','2025년 말 7,802곳. 작은 도시 점주를 두고 경쟁'],['아투어',GN,'중국, 한 단계 위 방과 침구 판매','2025년 말 2,015곳, 24% 증가. 취안지와 같은 출장 손님']])))
+sec('수수료가 절반을 넘자 OPM 33%',box('가맹 수수료 매출 비중과 OPM, 분기','%',mx)+A.old('now'))
+sec('이익은 사상 최대, 주가는 6년 전 수준',A.old('price','주가·영업이익·PER'))
+A.why()
};

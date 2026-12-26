PG['us:VIK']=A=>{const{S,o,c,N,X}=A,sec=(t,b)=>`<div class="sec">${t}</div>`+b,box=(h,u,b)=>`<section><h2>${h}${u?` <small>(${u})</small>`:''}</h2>${b}</section>`,who=L=>`${L.length==3?'<style>@media(min-width:601px){.who.w3{grid-template-columns:1fr 1fr 1fr}.who.w3>div{grid-column:auto!important}}</style>':''}<div class="who w${L.length}">${L.map(w=>`<div style="--c:${w[1]}"><b>${w[0]}</b><i>${w[2]}</i>${w.slice(3).map(p=>`<p>${p}</p>`).join('')}</div>`).join('')}</div>`,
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

const K=o.hx.bk,CP=['전년 5월','8월','11월','그해 2월','5월','8월'],bc=['#a9b7c4',BL,YL],
bk=A.put(W=>{const m=W<500,h=m?340:400,x=i=>(m?26:50)+i*(W-(m?56:110))/5,y=sc(30,106,m?40:54,h-(m?34:42)),L=LB(W,10,h-(m?26:32)),z=m?13:19;let s='';CP.forEach((c,i)=>s+=`<line x1="${x(i)}" x2="${x(i)}" y1="20" y2="${h-30}" stroke="#26313c"/>`+T(Math.max(m?24:0,Math.min(W-(m?20:0),x(i))),h-8,m&&i==0?'전년 5월':c,m?(i%3?12:11):16,'#fff','middle',700));
 const P=['2025','2026','2027'].map((k,j)=>({k,j,c:bc[j],p:K[k].s.map((v,i)=>[x(i),y(v*K[k].c/100),v*K[k].c/100,v])}));P.forEach(l=>l.p.forEach((p,i)=>i&&L.seg(l.p[i-1],p)));for(const l of P)s+=`<path d="M${l.p.map(p=>p[0]+' '+p[1]).join('L')}" fill="none" stroke="${l.c}" stroke-width="${l.j==2?(m?5:7):(m?3:4)}"/>`;
 for(const l of [...P].reverse())l.p.forEach((p,i)=>s+=`<circle cx="${p[0]}" cy="${p[1]}" r="${l.j==2?(m?5:8):(m?3.5:5)}" fill="${l.c}" data-t="${l.k} 시즌, ${CP[i]}까지<br>판매 좌석 ${pc(p[2])} (전체의 ${p[3]}%)"/>`+L.put(p[0],p[1],pc(p[2]),l.j==2?z+(m?2:5):z,l.c,{at:l.j?[[0,-12],[0,-18],[m?-14:-22,-10]]:[[0,z+7],[0,z+13]]}));
 s+=[...P].reverse().map((l,i)=>T(m?4:10,(m?16:22)+i*(m?19:28),`${l.k} 시즌${l.j==2?' (좌석 68% 판매, 요금 8%↑)':''}`,m?14:20,l.c,'start')).join('');return{s,h}}),
sh=qls({ser:[['바다 크루즈',S.os,YL],['강 크루즈',S.rs,BL]],a0:31,h:280,hm:240,pd:.25}),
om=q=>[2023,2024,2025,2026].map(y=>{const i=(y-2016)*4+q;return[y,S.rivo[i]/S.riv[i]*100]}),
riv=xy({x0:2023,x1:2026,lo:16,hi:36,h:320,hm:270,r:170,rm:104,f:pc,u:'%',tx:v=>v+'년',tk:yt(2023,2026),ser:[{n:'2분기',c:GN,p:om(1)},{n:'3분기',c:OR,w:6,p:om(2)}]}),
fl=xy({x0:2015,x1:2032,lo:0,hi:96,h:400,hm:360,r:270,rm:142,f:pc,u:'척',tx:v=>Math.floor(v)+'년',tk:[[2015,'2015'],[2019,'2019'],[2023,'2023'],[2026,'2026'],[2029,'2029'],[2032,'2032']],ser:[
 {n:'바이킹',c:YL,w:6,p:[[2015,64],[2019,76],[2023,81],[2026.2,89]],d:['스위스 본사, 미국 손님','2026년에만 10척 인도 예정']},
 {n:'아마워터웨이스',nm:'아마',c:GN,dash:1,p:[[2026.8,31],[2032,50]],d:['미국, 고급 강 크루즈 전문','같은 유럽 강, 2032년 목표']},
 {n:'유니월드',c:PU,dash:1,p:[[2028,22]],d:['미국, 최고급 강 크루즈','2028년 계획']},
 {n:'셀러브리티 리버',nm:'셀러브리티',c:'#FF7A6B',dash:1,p:[[2027,0],[2031,20]],d:['로열캐리비안의 강 진출','2031년 20척 계획']}]});
const ei=A.li(S.op),om1=[0,1,2,3].reduce((t,k)=>t+S.op[ei-k],0)/[0,1,2,3].reduce((t,k)=>t+S.rev[ei-k],0)*100;
return sec('도심 선착장을 쥔 강 크루즈 1위',rp(A.old('biz','유럽 강과 바다를 도는 중장년 크루즈'),{O:pc(om1),Y:pc(100-om1)}))
+sec('강과 바다가 반씩, 겨울 석 달은 비수기',A.old('brk'))
+sec('좌석 15% 늘린 2027년도 68% 판매',A.key('시즌별 미리 팔린 좌석, 매년 같은 달까지','2025년 전체 좌석 = 100',bk,'노란 선이 파란 선 아래로 내려오면 새 좌석이 빈 좌석으로'))
+sec('바다 매출, 처음으로 강을 추월',box('강·바다 크루즈 매출 비중, 최근 1년','%',sh))
+sec('라인강 저수위에 강 OPM 9%p 하락',box('강 크루즈 부문 OPM, 성수기 분기별','%',riv)+A.old('now'))
+sec('강 배 89척, 2위 목표의 두 배 가까이',box('강 크루즈 배 수, 점선은 계획','척',fl))
+sec('상장 뒤 주가 세 배, PER은 33배',A.old('price','주가·영업이익·PER'))
+A.why()
};

PG['us:ABNB']=A=>{const{S,o,c,N,X}=A,sec=(t,b)=>`<div class="sec">${t}</div>`+b,box=(h,u,b)=>`<section><h2>${h}${u?` <small>(${u})</small>`:''}</h2>${b}</section>`,who=L=>`${L.length==3?'<style>@media(min-width:601px){.who.w3{grid-template-columns:1fr 1fr 1fr}.who.w3>div{grid-column:auto!important}}</style>':''}<div class="who w${L.length}">${L.map(w=>`<div style="--c:${w[1]}"><b>${w[0]}</b><i>${w[2]}</i>${w.slice(3).map(p=>`<p>${p}</p>`).join('')}</div>`).join('')}</div>`,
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

const Y=[2016,2017,2018,2019,2020,2021,2022,2023,2024,2025],bk=[557,673,760,845,355,591,896,1049,1144,1235],ab=Y.map(y=>o.hx.nty[y]),
nest=A.put(W=>{const m=W<500,h=m?320:390,b0=h-(m?26:32),sw=(W-8)/10,y=sc(0,1235,m?50:62,b0);let s='';Y.forEach((k,i)=>{const X=4+sw*i,w=sw*.86,t=`data-t="${k}년<br>부킹 ${pc(bk[i])}백만 박<br>에어비앤비 ${pc(ab[i])}백만 박"`,l=i==9,z=m?12.5:19;s+=R(X+sw*.07,y(bk[i]),w,b0-y(bk[i]),'#2f5578',t)+R(X+sw*.07+w*.16,y(ab[i]),w*.68,b0-y(ab[i]),YL,t)+T(X+sw/2,y(bk[i])-7,pc(bk[i]),m?11:17,'#8fc0ee')+T(X+sw/2,y(ab[i])-(m?6:8),pc(ab[i]/bk[i]*100)+'%',l?z+(m?2:5):z,YL,'middle',800,' class="ln"')+(b0-y(ab[i])>(m?20:28)?T(X+sw/2,b0-(m?7:10),pc(ab[i]),m?11:16,'#0f1419'):'')+T(X+sw/2,h-6,m?"’"+(k-2000):k,m?12:17,'#fff','middle',700)});
 return{s:s+R(4,4,m?12:16,m?12:16,'#2f5578')+T(m?21:26,m?15:19,'부킹',m?13:17,'#8fc0ee','start')+R(m?62:80,4,m?12:16,m?12:16,YL)+T(m?79:102,m?15:19,'에어비앤비, %는 부킹 대비',m?13:17,YL,'start'),h}}),
pn=S.nt.map((v,i)=>N0(v)||!S.gb[i]?null:S.gb[i]/v/1e6),pny=pn.map((v,i)=>i>=28&&!N0(v)&&pn[i-4]?(v/pn[i-4]-1)*100:null),nyq=S.nty.map((v,i)=>i>=28?v:null),
sea=qls({ser:[['예약 숙박일',nyq,YL],['1박 평균 금액',pny,BL,'1박 금액']],a0:28,zero:1,h:330}),
M=(a,b,y0)=>a.map((v,i)=>[y0+i,v/b[i]*100]),
mk=xy({x0:2018,x1:2025,lo:12,hi:54,h:380,hm:350,r:300,rm:150,tk:yt(2018,2025),f:pc,u:'%',tx:v=>v+'년',ser:[
 {n:'익스피디아',c:OR,p:M([5721,6060,2527,3499,5428,6107,6846,7349],[11223,12067,5199,8598,11667,12839,13691,14733],2018),d:['미국, 호텔·항공·큰 별장 버보','숙박 4억 1,500만 박(2025)']},
 {n:'부킹',c:BL,p:M([4956,4967,2179,3801,5993,6773,7278,8186],[14527,15066,6796,10958,17090,21365,23739,26917],2018),d:['미국 상장, 세계 1위 호텔 예약','숙박 12억 박 중 집이 36%(2025)']},
 {n:'에어비앤비',c:YL,w:6,p:M([1622,1175,1186,1516,1763,2148,2588],[4805,3378,5992,8399,9917,11102,12241],2019),d:['미국, 개인 집이 중심']}]});
const e=A.li(S.nt),t1=S.gb[e]/S.nt[e]/1e6,tk=S.tk[e]/100,op1=[0,1,2,3].reduce((t,k)=>t+S.op[e-k],0)/[0,1,2,3].reduce((t,k)=>t+S.rev[e-k],0);
return sec('개인 집을 여행 숙소로 연결',rp(A.old('biz','개인 집을 여행자에게 이어 주고 수수료를 받는 앱'),{T:pc(t1),Hf:pc(t1*(1-tk)),Kf:pc(t1*tk),H:pc(t1*(1-tk)),K:pc(t1*tk),O:(t1*tk*op1).toFixed(0)}))
+sec('유럽이 북미보다 큰 여름 장사',A.old('brk'))
+sec('부킹의 43%에서 4년째 멈춘 숙박일',A.key('연간 예약 숙박일, 부킹과 에어비앤비','백만 박',nest,'43%를 다시 넘기면 집 숙박의 영역 확대, 못 넘기면 성숙'))
+sec('3Q26 숙박일 16% 증가, 최근 3년 중 최고',box('예약 숙박일 YoY와 1박 평균 금액 YoY, 분기','%',sea+'<div class="nt">나중 결제 도입으로 예약 시점이 당겨진 효과 포함</div>'))
+sec('가격 대신 호텔을 묻기 시작',A.ask())
+sec('광고에 매출 21%, 경쟁사는 30~50%',box('매출 대비 판매·마케팅비, 세 회사 연간','%',mk))
+sec('4Q26 매출 16~18% 전망, 숙박일은 둔화',A.old('now'))
+sec('상장 뒤 5년 제자리, 2026년에 상승',A.old('price','주가·영업이익·PER'))
+A.why()
};

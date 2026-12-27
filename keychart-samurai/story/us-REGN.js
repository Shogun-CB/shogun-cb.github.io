/* 리제네론: 듀피젠트에서 받는 이익을 빼면 회사는 돈을 버나. 특허는 2031년 */
PG['us:REGN']=A=>{const S=A.S,LN=' class="ln"',sec=(t,b)=>`<div class="sec">${t}</div>`+b,box=(h,u,b)=>`<section><h2>${h}${u?` <small>(${u})</small>`:''}</h2>${b}</section>`,who=L=>`<div class="who">${L.map(w=>`<div style="--c:${w[1]}"><b>${w[0]}</b><i>${w[2]}</i><p>${w[3]}</p><p>${w[4]}</p></div>`).join('')}</div>`;
 /* 선 차트: 점마다 값, 선 끝에 이름과 지금 값 */
 const LC=(W,lab,Q,o)=>{const m=W<500,h=m?(o.hm||270):(o.h||330),z=m?12:16,rm=m?(o.rm||84):(o.r||150),l=m?16:26,n=lab.length,x=i=>l+i*(W-l-rm)/(n-1),av=Q.flatMap(q=>q[2]).filter(v=>!N0(v)),hi=Math.max(...av,o.hi??-1e18),lo=Math.min(...av,o.lo??0),y=sc(lo,hi,30,h-32),F=o.f,B=[],E=[];let s=o.bg?o.bg(x,y,m):'';
  if(o.zero!=null)s+=HL(l-6,y(o.zero),W-rm+8,y(o.zero),'#8A97A3',1.5,'5 5');
  const st=Math.max(1,Math.ceil(n*(m?38:46)/(W-l-rm)));lab.forEach((t,i)=>{if((n-1-i)%st==0)s+=T(x(i),h-6,t,z-(m?1:0),i==n-1?YL:'#fff','middle',700)});
  Q.forEach(([nm,c,V,op={}])=>{const I=V.map((v,i)=>i).filter(i=>!N0(V[i])),e=I.at(-1);s+=PT(I.map((i,j)=>(j?'L':'M')+x(i)+' '+y(V[i])).join(''),c,m?3:4.5);
   I.forEach(i=>{const est=op.est===i;s+=`<circle cx="${x(i)}" cy="${y(V[i])}" r="${m?(n>12?2.5:4):(n>16?4:6)}" fill="${est?'#0f1419':c}" stroke="${c}" stroke-width="2"${dt(lab[i]+(est?' 전망':'')+row(nm,F(V[i])+(o.u||''),c))}/>`;const lb=op.lb&&op.lb.find(p=>p[0]==i);if(op.lb?lb:i!=e&&!(op.s0&&i==I[0])&&(e-i)%(st>1&&m?st:Math.max(1,Math.ceil(n*30/(W-l-rm))))==0){const p=V[i-1],q=V[i+1];B.push({x:x(i)+(op.dx||0)*(m?.6:1),y:y(V[i]),t:F(V[i]),c,dn:lb?lb[1]:op.dn||(!N0(p)&&!N0(q)&&V[i]<=q&&V[i]<=p)})}});if(op.left)s+=T(x(e)-10,y(V[e])-z*1.5,nm+' '+F(V[e]),z+1,c,'end');else E.push([x(e),y(V[e]),nm,F(V[e]),c,0,op.dy])});
  E.sort((a,b)=>a[1]-b[1]);const gp=z*2.7;E.forEach((p,i)=>{p[5]=Math.max(p[1]-z*.2,i?E[i-1][5]+gp:z+4)+(p[6]||0)});let ov=(E.at(-1)[5]+z*1.4)-(h-30);if(ov>0)for(let i=E.length-1;i>=0;i--){E[i][5]-=ov;ov=i?Math.max(0,E[i-1][5]+gp-E[i][5]):0}
  E.forEach(p=>s+=T(p[0]+(m?8:12),p[5],p[2],z,p[4],'start')+T(p[0]+(m?8:12),p[5]+z*1.2,p[3],z+3,p[4],'start'));
  return{s:s+labs(B.sort((a,b)=>a.x-b.x),m?11.5:15,7),h}};
 const O=t4(S.op),P=t4(S.pro),X=O.map((v,i)=>N0(v)||N0(P[i])?null:v-P[i]),e=A.li(P),a0=qi('4Q17'),z9=qi('1Q31'),bn=v=>(v<0?'−':'')+f(Math.abs(v)/1e9,1);
 const key=A.put(W=>{const off=new Set(),m=W<500,h=m?320:390,b=h-26,x=i=>(m?14:22)+(i-a0)/(z9-a0)*(W-(m?56:96)),lo=-3.8e9,hi=9e9,y=sc(lo,hi,m?44:50,b),z=m?12:17;let s=R(x(e),y(hi),x(z9)-x(e),b-y(hi),'#1b232c');
  const ar=(V,c)=>{let d='';for(let i=a0;i<=e;i++)d+=(i>a0?'L':'M')+x(i)+' '+y(V[i]);return`<path d="${d}L${x(e)} ${y(0)}L${x(a0)} ${y(0)}Z" fill="${c}" opacity=".3"/>`+PT(d,c,m?3:4.5)};
  if(!off.has('듀피젠트를 뺀 나머지'))s+=ar(X,BL);if(!off.has('듀피젠트 이익 몫'))s+=ar(P,YL);
  s+=HL(x(a0),y(0),x(z9),y(0),'#fff',2)+T(x(z9)-2,y(0)-7,'손익 0',z,'#fff','end');
  const k=qi('1Q22');if(!off.has('듀피젠트를 뺀 나머지'))s+=T(x(k-1),y(X[k-1])-12,bn(X[k-1]),z+2,BL,'middle',800,LN)+T(x(e)+8,y(X[e])-z*.8,'나머지',z,BL,'start',800,LN)+T(x(e)+8,y(X[e])+z*.6,bn(X[e]),z+5,BL,'start',800,LN)+T(x(k-1),y(X[k-1])-(m?28:34),'코로나 항체',z,'#fff','middle',800,LN);
  if(!off.has('듀피젠트 이익 몫'))s+=T(x(e)+8,y(P[e])+22,'듀피젠트 몫',z,YL,'start',800,LN)+T(x(e)+8,y(P[e])+24+z*1.2,bn(P[e]),z+5,YL,'start',800,LN)+[qi('4Q21'),qi('4Q23')].map(i=>T(x(i)+(m?4:0),y(P[i])+(m?17:24),bn(P[i]),z,YL,'middle',800,LN)).join('');
  [['2H27','후속 약','첫 사람 자료',GN,qi('4Q27')],['31.03','듀피젠트','미국 특허 만료',OR,z9]].forEach(p=>{const X=Math.min(W-z*3.6,x(p[4]));s+=HL(x(p[4]),y(hi)+6,x(p[4]),b,p[3],2,'4 4')+T(X,m?12:16,p[1],z,p[3])+T(X,m?27:36,p[2],z,p[3])});
  for(const n of m?[2017,2020,2023,2029]:[2017,2019,2021,2023,2025,2029,2031]){const i=n==2017?a0:n==2031?z9:(n-2016)*4;s+=T(x(i),h-5,n==2017?'4Q17':n==2031?'1Q31':String(n),z,'#fff',n==2017?'start':'middle',700)}
  s+=T(x(e),h-5,'3Q26',z,YL,'middle',700);
  for(let i=a0;i<=e;i++)s+=`<rect${dt(ql(i)+' 최근 1년'+row('듀피젠트 이익 몫',bn(P[i])+' bil USD',YL)+row('나머지',bn(X[i])+' bil USD',BL))} x="${x(i)-6}" y="${y(hi)}" width="12" height="${b-y(hi)}" fill="transparent"/>`;
  return{s,h}});
 /* 같은 날짜 축에 위아래 두 칸. 각 칸 = [이름, 색, 값, 글자로, 'bar'|'line'] */
 const P2=(q,TP,BT)=>A.qt({n:q.n,a0:q.a0,lg:[],draw:(a,b,W)=>{const m=W<500,R0=m?q.rm||78:q.r||132,g=grd(W-R0,a,b),z=m?12:15,Z=m?13:18,H1=m?q.h1m||120:q.h1||150,H2=m?q.h2m||100:q.h2||120,gp=m?30:34;let s='';
  const pan=([nm,c,V,F,kd],y0,H)=>{const C=[];for(let i=a;i<=b;i++)if(!N0(V[i]))C.push(V[i]);const lo=Math.min(0,...C),y=sc(lo,Math.max(...C),y0+z*1.5,y0+H-(lo<0?z+6:0)),wd=Math.max(...C.map(v=>F(v).length))*z*.6,st=Math.max(1,Math.ceil((wd+3)/g.sw));let d='',l=0,t='';
   s+=HL(6,y(0),W-R0,y(0),'#8A97A3',1.5);for(let i=a;i<=b;i++){const v=V[i];if(N0(v)){l=0;continue}const x=g.x(i),Y=y(v);if(kd=='bar')s+=HB(i,x-g.sw*.42,Math.min(Y,y(0)),g.sw*.84,Math.max(1,Math.abs(Y-y(0))),c);else{d+=(l?'L':'M')+x+' '+Y;l=1}if(i!=b&&(b-i)%st==0)t+=T(Math.max(wd/2,x),v<0?Y+z+4:Y-(kd=='bar'?5:9),F(v),z,c,'middle',800,' class="ln"');if(kd!='bar')t+=`<circle cx="${x}" cy="${Y}" r="${i==b?(m?5:7):m?2.5:4}" fill="${c}"/>`}
   if(d)s+=PT(d,c,m?3:4);const e=Math.min(y0+H-Z*1.3,Math.max(y0+Z,y(V[b])+2)),X=W-R0+(m?5:8);s+=t+T(X,e,nm,Z,c,'start')+T(X,e+Z*1.35,F(V[b]),Z+4,c,'start')};
  pan(TP,0,H1);pan(BT,H1+gp,H2);return{s,h:H1+gp+H2+4,R:R0,tip:i=>ql(i)+[TP,BT].map(p=>N0(p[2][i])?'':row(p[0],p[3](p[2][i])+(p[5]||''),p[1])).join('')}}});
 const p0=qi('1Q19'),path=P2({n:e+1,a0:p0,r:150,rm:92},['듀피젠트 판매',YL,S.dup.map(v=>N0(v)?null:v/1e9),v=>v.toFixed(1),'bar',' bil USD'],['이익 몫',GN,S.shr.map(v=>N0(v)?null:v),v=>pc(v)+'%','line']);
 /* 눈 주사: 기존 → HD, 로슈 바비스모 */
 const EY=[2022,2023,2024,2025].map(y=>{const i=(y-2016)*4,sm=V=>[0,1,2,3].reduce((t,k)=>t+(V[i+k]||0),0)/1e9;return[y,sm(S.eyl),sm(S.ehd)]}),VB=[null,2.7,4.3,4.9];
 const eye=A.put((W,off)=>{const m=W<500,h=m?270:330,z=m?13:18,b=h-26,x=i=>W*(i+.5)/4,y=sc(0,7,30,b),bw=W/4*.34;let s='';
  EY.forEach(([n,a,c],i)=>{const X=x(i)-bw*1.08;let k=b;if(!off.has('아일리아 기존(미국)')){s+=R(X,y(a),bw,b-y(a),BL)+T(X+bw/2,b-(b-y(a))/2+6,f(a,1),z,INK);k=y(a)}if(!off.has('아일리아 HD(미국)')&&c>.02){const H=y(0)-y(c);s+=R(X,k-H,bw,H,YL);if(H>z)s+=T(X+bw/2,k-H/2+6,f(c,1),z,INK);k-=H}
   s+=T(X+bw/2,k-7,f(a+c,1),z+1,'#fff');
   if(VB[i]&&!off.has('바비스모(세계)'))s+=R(x(i)+bw*.08,y(VB[i]),bw,b-y(VB[i]),OR)+T(x(i)+bw*.58,y(VB[i])-7,f(VB[i],1),z+1,OR);s+=T(x(i),h-5,String(n),z,'#fff','middle',700)});
  return{s:s+HL(6,b,W-6,b),h}},[['아일리아 기존(미국)',BL],['아일리아 HD(미국)',YL],['바비스모(세계)',OR]]);
 /* 듀피젠트에 도전하는 아토피 주사 두 가지 */
 const Q=['1Q25','2Q25','3Q25','4Q25','1Q26','2Q26','3Q26'],BB=[['네믈루비오',PU,[39,92,132,188,185,248,302],{lb:[[0,1],[1,0],[2,0],[3,0],[4,0],[5,0]]}],['엡글리스',OR,[60,87,127,134,145,201,202],{lb:[[0,0],[1,1],[2,1],[3,1],[4,1],[5,1]]}]],bub=A.put(W=>LC(W,Q,BB,{f:pc,u:' mil USD',h:300,hm:260}));
 return sec('판매는 사노피, 이익은 나눠 갖는 항체 약',A.old('biz','면역 신호를 막는 항체 약을 만들어 이익을 나누는 회사'))
 +sec('눈 주사 자리를 사노피 몫이 차지',A.old('brk'))
 +sec('듀피젠트를 빼면 2.7 bil USD 적자',A.key('영업이익 나누기: 듀피젠트 이익 몫과 나머지, 최근 1년','bil USD',key,'2031년 전에 파란 선이 0 위로 못 오면 이익의 근거가 사라짐'))
 +sec('개발비를 다 갚고 받는 비율이 38%로',box('듀피젠트 분기 판매와 리제네론 이익 몫','bil USD, %',path))
 +sec('아토피는 독주, 눈 주사는 바비스모에 추월',box('네믈루비오와 엡글리스 분기 매출','mil USD',bub+'<div class="nt">3Q26 듀피젠트는 6,541 mil USD, 두 약 합계의 13배</div>')+box('눈 주사 연간 매출','bil USD',eye)+who([['바비스모',OR,'스위스 로슈의 눈 주사','2025년 세계 매출 4.1 bil CHF','아일리아와 같은 황반변성·당뇨 눈병'],['네믈루비오',PU,'스위스 갈더마의 가려움 주사','3Q26 매출 302 mil USD','아토피 환자를 두고 듀피젠트와 경쟁'],['엡글리스',OR,'미국 릴리의 아토피 주사','3Q26 매출 202 mil USD','아토피 첫 주사 자리를 다툼'],['린보크',GN,'미국 애브비의 먹는 약','3Q26 매출 2.7 bil USD','주사가 싫은 아토피 환자를 가져감']]))
 +sec('4Q26 매출 급증, 절반은 한 번뿐인 선급금',A.old('now','4Q26 회사 전망과 증권사 예상'))
 +sec('이익 몫은 급증, PER은 10년 전의 절반 아래',A.old('price','주가·영업이익·PER'))
 +A.why()};

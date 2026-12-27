/* 케어디엑스: 검사가 늘 때 한 건당 받는 돈도 같이 오르나 */
PG['us:CDNA']=A=>{const S=A.S,LN=' class="ln"',sec=(t,b)=>`<div class="sec">${t}</div>`+b,box=(h,u,b)=>`<section><h2>${h}${u?` <small>(${u})</small>`:''}</h2>${b}</section>`,who=L=>`<div class="who">${L.map(w=>`<div style="--c:${w[1]}"><b>${w[0]}</b><i>${w[2]}</i><p>${w[3]}</p><p>${w[4]}</p></div>`).join('')}</div>`;
 /* 선 차트: 점마다 값, 선 끝에 이름과 지금 값 */
 const LC=(W,lab,Q,o)=>{const m=W<500,h=m?(o.hm||270):(o.h||330),z=m?12:16,rm=m?(o.rm||84):(o.r||150),l=m?16:26,n=lab.length,x=i=>l+i*(W-l-rm)/(n-1),av=Q.flatMap(q=>q[2]).filter(v=>!N0(v)),hi=Math.max(...av,o.hi??-1e18),lo=Math.min(...av,o.lo??0),y=sc(lo,hi,30,h-32),F=o.f,B=[],E=[];let s=o.bg?o.bg(x,y,m):'';
  if(o.zero!=null)s+=HL(l-6,y(o.zero),W-rm+8,y(o.zero),'#8A97A3',1.5,'5 5');
  const st=Math.max(1,Math.ceil(n*(m?38:46)/(W-l-rm)));lab.forEach((t,i)=>{if((n-1-i)%st==0)s+=T(x(i),h-6,t,z-(m?1:0),i==n-1?YL:'#fff','middle',700)});
  Q.forEach(([nm,c,V,op={}])=>{const I=V.map((v,i)=>i).filter(i=>!N0(V[i])),e=I.at(-1);s+=PT(I.map((i,j)=>(j?'L':'M')+x(i)+' '+y(V[i])).join(''),c,m?3:4.5);
   I.forEach(i=>{const est=op.est===i;s+=`<circle cx="${x(i)}" cy="${y(V[i])}" r="${m?(n>12?2.5:4):(n>16?4:6)}" fill="${est?'#0f1419':c}" stroke="${c}" stroke-width="2"${dt(lab[i]+(est?' 전망':'')+row(nm,F(V[i])+(o.u||''),c))}/>`;const lb=op.lb&&op.lb.find(p=>p[0]==i);if(op.lb?lb:i!=e&&!(op.s0&&i==I[0])&&(e-i)%(st>1&&m?st:Math.max(1,Math.ceil(n*30/(W-l-rm))))==0){const p=V[i-1],q=V[i+1];B.push({x:x(i)+(op.dx||0)*(m?.6:1),y:y(V[i]),t:F(V[i]),c,dn:lb?lb[1]:op.dn||(!N0(p)&&!N0(q)&&V[i]<=q&&V[i]<=p)})}});if(op.left)s+=T(x(e)-10,y(V[e])-z*1.5,nm+' '+F(V[e]),z+1,c,'end');else E.push([x(e),y(V[e]),nm,F(V[e]),c,0,op.dy])});
  E.sort((a,b)=>a[1]-b[1]);const gp=z*2.7;E.forEach((p,i)=>{p[5]=Math.max(p[1]-z*.2,i?E[i-1][5]+gp:z+4)+(p[6]||0)});let ov=(E.at(-1)[5]+z*1.4)-(h-30);if(ov>0)for(let i=E.length-1;i>=0;i--){E[i][5]-=ov;ov=i?Math.max(0,E[i-1][5]+gp-E[i][5]):0}
  E.forEach(p=>s+=T(p[0]+(m?8:12),p[5],p[2],z,p[4],'start')+T(p[0]+(m?8:12),p[5]+z*1.2,p[3],z+3,p[4],'start'));
  return{s:s+labs(B.sort((a,b)=>a.x-b.x),m?11.5:15,7),h}};
 const a0=qi('1Q18'),e=A.li(S.tst),P=[];for(let i=a0;i<=e;i++){const t=S.tst[i]-(S.onc[i]||0),r=i==e?1514:i>=qi('1Q24')?(N0(S.tex[i])?null:S.tex[i]/S.tst[i]):S.rpt[i];if(!N0(r))P.push([i,t/1e3,r])}
 /* 같은 날짜 축에 위아래 두 칸. 각 칸 = [이름, 색, 값, 글자로, 'bar'|'line'] */
 const P2=(q,TP,BT)=>A.qt({n:q.n,a0:q.a0,lg:[],draw:(a,b,W)=>{const m=W<500,R0=m?q.rm||78:q.r||132,g=grd(W-R0,a,b),z=m?12:15,Z=m?13:18,H1=m?q.h1m||120:q.h1||150,H2=m?q.h2m||100:q.h2||120,gp=m?30:34;let s='';
  const pan=([nm,c,V,F,kd],y0,H)=>{const C=[];for(let i=a;i<=b;i++)if(!N0(V[i]))C.push(V[i]);const lo=Math.min(0,...C),y=sc(lo,Math.max(...C),y0+z*1.5,y0+H-(lo<0?z+6:0)),wd=Math.max(...C.map(v=>F(v).length))*z*.6,st=Math.max(1,Math.ceil((wd+3)/g.sw));let d='',l=0,t='';
   s+=HL(6,y(0),W-R0,y(0),'#8A97A3',1.5);for(let i=a;i<=b;i++){const v=V[i];if(N0(v)){l=0;continue}const x=g.x(i),Y=y(v);if(kd=='bar')s+=HB(i,x-g.sw*.42,Math.min(Y,y(0)),g.sw*.84,Math.max(1,Math.abs(Y-y(0))),c);else{d+=(l?'L':'M')+x+' '+Y;l=1}if(i!=b&&(b-i)%st==0)t+=T(Math.max(wd/2,x),v<0?Y+z+4:Y-(kd=='bar'?5:9),F(v),z,c,'middle',800,' class="ln"');if(kd!='bar')t+=`<circle cx="${x}" cy="${Y}" r="${i==b?(m?5:7):m?2.5:4}" fill="${c}"/>`}
   if(d)s+=PT(d,c,m?3:4);const e=Math.min(y0+H-Z*1.3,Math.max(y0+Z,y(V[b])+2)),X=W-R0+(m?5:8);s+=t+T(X,e,nm,Z,c,'start')+T(X,e+Z*1.35,F(V[b]),Z+4,c,'start')};
  pan(TP,0,H1);pan(BT,H1+gp,H2);return{s,h:H1+gp+H2+4,R:R0,tip:i=>ql(i)+[TP,BT].map(p=>N0(p[2][i])?'':row(p[0],p[3](p[2][i])+(p[5]||''),p[1])).join('')}}});
 const cQ=S.tst.map(()=>null),cR=S.tst.map(()=>null);P.forEach(([i,t,r])=>{cQ[i]=t;cR[i]=r});cQ[qi('4Q24')]=(S.tst[qi('4Q24')]-(S.onc[qi('4Q24')]||0))/1e3;
 const key=P2({n:e+1,a0,r:140,rm:84},['이식 검사',YL,cQ,v=>v.toFixed(1),'bar','천 건'],['1건당 매출',BL,cR,v=>pc(v),'line','달러']);
 const Y=['2018','2019','2020','2021','2022','2023','2024','2025'],sum=(V,y)=>{const i=(y-2016)*4;return V.slice(i,i+4).reduce((a,b)=>a+b)},TX=[36527,null,null,41354,42887,46600,48149,49064],CN=TX.map((v,i)=>v?sum(S.tst,+Y[i])/v:null);
 /* 같은 바닥에서 시작하는 나란한 막대 */
 const GB=(lab,Q,o)=>A.put(W=>{const m=W<500,h=m?o.hm||270:o.h||330,n=lab.length,g=W/n,b0=h-(m?26:34),y=sc(0,Math.max(...Q.flatMap(q=>q[2]).filter(v=>!N0(v))),m?24:32,b0),bw=g*.84/Q.length,z=m?12.5:18;let s=HL(4,b0,W-4,b0,'#8A97A3',1.5);lab.forEach((t,i)=>{Q.forEach(([nm,c,V],k)=>{const v=V[i];if(N0(v))return;const x=g*i+g*.08+bw*k;s+=R(x+1,y(v),bw-2,b0-y(v),c,dt(t+row(nm,o.f(v)+(o.u||''),c)))+T(x+bw/2,y(v)-6,o.f(v),Math.min(z,bw/o.f(v).length/.56),c)});s+=T(g*(i+.5),h-6,t,m?12:17,i==n-1?YL:'#fff','middle',700)});return{s,h}},Q.length>1&&Q.map(q=>[q[0],q[1]]));
 const cnt=GB(Y,[['검사 횟수','#E8706A',CN]],{f:v=>v.toFixed(1),u:'회',h:290,hm:250});
 const riv=A.put(W=>LC(W,Y,[['나테라',BL,[258,302,391,625,820,1083,1697,2306]],['케어디엑스',YL,Y.map(y=>sum(S.rev,+y)/1e6),{dn:1}]],{f:pc,u:' mil USD',h:310}));
 return sec('이식 장기가 상하기 전에 피에서 신호',A.old('biz','장기이식 뒤 거부반응을 피로 찾는 검사 회사'))
 +sec('검사가 9할, 나머지는 병원 프로그램과 약국',A.old('brk'))
 +sec('건수는 2년 넘게, 단가는 4분기 연속 상승',A.key('이식 검사 건수와 1건당 매출, 분기','천 건, 달러',key+'<div class="nt">2024년부터 지난 분기 치 보험금 제외, 4Q24는 미공개</div>','한 건당 1,500달러가 무너지면 건수 증가만으로는 부족'))
 +sec('환자는 2%씩, 한 명이 받는 횟수는 4회로',box('미국 장기이식 1건당 케어디엑스 검사 횟수, 연간','회',cnt+'<div class="nt">2019·2020년은 이식 건수 미확인으로 제외</div>'))
 +sec('암 검사로 큰 나테라가 이식까지 진입',box('케어디엑스와 나테라 연간 매출','mil USD',riv)+who([['나테라',BL,'미국의 피검사 회사, 임신·암·이식','3Q26 매출 794 mil USD','이식 검사 건수가 케어디엑스보다 빨리 증가'],['유로핀스',OR,'룩셈부르크의 분석·검사 회사','2025년 전체 매출 7.3 bil EUR','신장 거부반응 피검사 트루그래프 판매']]))
 +sec('4Q26, 지난 보험금이 절반으로 축소',A.old('now','4Q26 회사 전망과 증권사 예상'))
 +sec('메디케어 규정에 95% 빠지고 다시 회복',A.old('price','주가·영업이익·PSR'))
 +A.why()};

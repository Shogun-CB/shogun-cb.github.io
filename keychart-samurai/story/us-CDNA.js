/* 케어디엑스: 검사가 늘 때 한 건당 받는 돈도 같이 오르나 */
PG['us:CDNA']=A=>{const S=A.S,LN=' class="ln"',sec=(t,b)=>`<div class="sec">${t}</div>`+b,box=(h,u,b)=>`<section><h2>${h}${u?` <small>(${u})</small>`:''}</h2>${b}</section>`,who=L=>`<div class="who">${L.map(w=>`<div style="--c:${w[1]}"><b>${w[0]}</b><i>${w[2]}</i><p>${w[3]}</p><p>${w[4]}</p></div>`).join('')}</div>`;
 /* 선 차트: 점마다 값, 선 끝에 이름과 지금 값 */
 const LC=(W,lab,Q,o)=>{const m=W<500,h=m?(o.hm||270):(o.h||330),z=m?12:16,rm=m?(o.rm||84):(o.r||150),l=m?16:26,n=lab.length,x=i=>l+i*(W-l-rm)/(n-1),av=Q.flatMap(q=>q[2]).filter(v=>!N0(v)),hi=Math.max(...av,o.hi??-1e18),lo=Math.min(...av,o.lo??0),y=sc(lo,hi,30,h-32),F=o.f,B=[],E=[];let s=o.bg?o.bg(x,y,m):'';
  if(o.zero!=null)s+=HL(l-6,y(o.zero),W-rm+8,y(o.zero),'#8A97A3',1.5,'5 5');
  const st=Math.max(1,Math.ceil(n*(m?38:46)/(W-l-rm)));lab.forEach((t,i)=>{if((n-1-i)%st==0)s+=T(x(i),h-6,t,z-(m?1:0),i==n-1?YL:'#fff','middle',700)});
  Q.forEach(([nm,c,V,op={}])=>{const I=V.map((v,i)=>i).filter(i=>!N0(V[i])),e=I.at(-1);s+=PT(I.map((i,j)=>(j?'L':'M')+x(i)+' '+y(V[i])).join(''),c,m?3:4.5);
   I.forEach(i=>{const est=op.est===i;s+=`<circle cx="${x(i)}" cy="${y(V[i])}" r="${m?(n>12?2.5:4):(n>16?4:6)}" fill="${est?'#0f1419':c}" stroke="${c}" stroke-width="2"${dt(lab[i]+(est?' 전망':'')+row(nm,F(V[i])+(o.u||''),c))}/>`;if(i!=e&&!(op.s0&&i==I[0])&&(e-i)%(st>1&&m?st:Math.max(1,Math.ceil(n*30/(W-l-rm))))==0){const p=V[i-1],q=V[i+1];B.push({x:x(i),y:y(V[i]),t:F(V[i]),c,dn:op.dn||(!N0(p)&&!N0(q)&&V[i]<=q&&V[i]<=p)})}});if(op.left)s+=T(x(e)-10,y(V[e])-z*1.5,nm+' '+F(V[e]),z+1,c,'end');else E.push([x(e),y(V[e]),nm,F(V[e]),c,0,op.dy])});
  E.sort((a,b)=>a[1]-b[1]);const gp=z*2.7;E.forEach((p,i)=>{p[5]=Math.max(p[1]-z*.2,i?E[i-1][5]+gp:z+4)+(p[6]||0)});let ov=(E.at(-1)[5]+z*1.4)-(h-30);if(ov>0)for(let i=E.length-1;i>=0;i--){E[i][5]-=ov;ov=i?Math.max(0,E[i-1][5]+gp-E[i][5]):0}
  E.forEach(p=>s+=T(p[0]+(m?8:12),p[5],p[2],z,p[4],'start')+T(p[0]+(m?8:12),p[5]+z*1.2,p[3],z+3,p[4],'start'));
  return{s:s+labs(B.sort((a,b)=>a.x-b.x),m?11.5:14,7),h}};
 const a0=qi('1Q18'),e=A.li(S.tst),P=[];for(let i=a0;i<=e;i++){const t=S.tst[i]-(S.onc[i]||0),r=i==e?1514:i>=qi('1Q24')?(N0(S.tex[i])?null:S.tex[i]/S.tst[i]):S.rpt[i];if(!N0(r))P.push([i,t/1e3,r])}
 const key=A.put(W=>{const m=W<500,h=m?345:385,z=m?12:16,b=h-(m?26:32),l=m?6:14,x=sc(2,68,l,W-(m?8:14)),X=v=>l+(v-2)/66*(W-l-14),y=sc(1050,2300,m?30:28,b);let s=HL(l,b,W-6,b);
  for(const M of[25,50,75,100]){let d='';for(let v=3;v<=67;v+=1){const r=M*1e3/v;if(r>1080&&r<2300)d+=(d?'L':'M')+X(v)+' '+y(r)}s+=`<path d="${d}" fill="none" stroke="#4a5b69" stroke-width="1.5" stroke-dasharray="4 5"/>`;const v=Math.min(66,M*1e3/2230);s+=T(X(v)+(m?3:6),y(Math.min(2290,M*1e3/v))+(m?9:12),M+(m?'':' mil'),m?11:14,'#c3ccd4','start',800,LN)}
  const SG=[[a0,qi('1Q23'),BL],[qi('1Q23'),qi('2Q23'),'#FF8A5B'],[qi('2Q23'),e,YL]];SG.forEach(([p,q,c])=>{const L=P.filter(r=>r[0]>=p&&r[0]<=q);s+=PT(L.map((r,j)=>(j?'L':'M')+X(r[1])+' '+y(r[2])).join(''),c,m?3:4.5)});
  P.forEach(([i,t,r])=>{const c=i<=qi('1Q23')?BL:YL,z9=i==e;s+=`<circle cx="${X(t)}" cy="${y(r)}" r="${z9?(m?7:10):m?3:5}" fill="${c}"${dt(ql(i)+'<br>이식 검사 '+t.toFixed(1)+'천 건<br>한 건당 '+pc(r)+'달러')}/>`});
  const lb=(q,t,dx,dy,an,c)=>{const r=P.find(p=>p[0]==qi(q));t.forEach((w,k)=>s+=T(X(r[1])+dx,y(r[2])+dy+k*z*1.25,w,z+(q=='3Q26'?2:0),c,an,800,LN))};
  lb('1Q18',['1Q18',m?'2,165':'2,165달러'],m?-1:0,m?20:26,'start',BL);lb('1Q21',['1Q21 '+pc(P.find(p=>p[0]==qi('1Q21'))[2])],m?-8:-12,m?12:16,'end',BL);lb('1Q23',['1Q23 청구 제한 전'],m?0:4,m?20:26,'middle',BL);lb('2Q23',['2Q23','청구 제한 뒤 건수 25% 감소'],m?-8:-12,m?-14:-22,'end','#FF8A5B');lb('3Q26',['3Q26',pc(1514)+'달러'],0,m?-30:-40,'end',YL);
  return{s:s+T(l,m?14:18,'세로: 한 건당 매출(달러)',z,'#fff','start')+T(W-6,h-(m?8:10),'가로: 분기 이식 검사(천 건), 점선은 분기 매출(mil USD)',m?11.5:z,'#fff','end'),h}});
 const Y=['2018','2019','2020','2021','2022','2023','2024','2025'],sum=(V,y)=>{const i=(y-2016)*4;return V.slice(i,i+4).reduce((a,b)=>a+b)},TX=[36527,null,null,41354,42887,46600,48149,49064],CN=TX.map((v,i)=>v?sum(S.tst,+Y[i])/v:null);
 const cnt=A.put(W=>{const m=W<500,h=m?250:300,z=m?13:19,L=Y.map((t,i)=>[t,CN[i]]).filter(p=>p[1]),g=W/L.length,b=h-30,r=m?9:14,st=(b-26)/5;let s='';L.forEach(([t,v],i)=>{const x=g*(i+.5);for(let k=0;k<Math.ceil(v);k++){const fr=Math.min(1,v-k),cy=b-st*(k+.5),id='c'+i+k;s+=`<circle cx="${x}" cy="${cy}" r="${r}" fill="#26313b"/><clipPath id="${id}"><rect x="${x-r}" y="${cy+r-2*r*fr}" width="${2*r}" height="${2*r*fr}"/></clipPath><circle cx="${x}" cy="${cy}" r="${r}" fill="#d8504a" clip-path="url(#${id})"/>`}s+=T(x,b-st*Math.ceil(v)-6,v.toFixed(1)+'회',z,'#fff')+T(x,h-6,t,m?12.5:17,i==L.length-1?YL:'#fff','middle',700)});return{s,h}});
 const riv=A.put(W=>LC(W,Y,[['나테라',BL,[258,302,391,625,820,1083,1697,2306]],['케어디엑스',YL,Y.map(y=>sum(S.rev,+y)/1e6),{dn:1}]],{f:pc,u:' mil USD',h:310}));
 return sec('이식 장기가 상하기 전에 피에서 신호',A.old('biz','장기이식 뒤 거부반응을 피로 찾는 검사 회사'))
 +sec('검사가 9할, 나머지는 병원 프로그램과 약국',A.old('brk'))
 +sec('건수는 2년 넘게, 단가는 4분기 연속 상승',A.key('이식 검사 건수 × 한 건당 매출, 1Q18~3Q26','',key+'<div class="nt">2024년부터 지난 분기 치 보험금 제외, 4Q24는 미공개</div>','한 건당 1,500달러가 무너지면 건수 증가만으로는 부족'))
 +sec('환자는 2%씩, 한 명이 받는 횟수는 4회로',box('미국 장기이식 1건당 케어디엑스 검사 횟수, 연간','회',cnt+'<div class="nt">2019·2020년은 이식 건수 미확인으로 제외</div>'))
 +sec('암 검사로 큰 나테라가 이식까지 진입',box('케어디엑스와 나테라 연간 매출','mil USD',riv)+who([['나테라',BL,'미국의 피검사 회사, 임신·암·이식','3Q26 매출 794 mil USD','이식 검사 건수가 케어디엑스보다 빨리 증가'],['유로핀스',OR,'룩셈부르크의 분석·검사 회사','2025년 전체 매출 7.3 bil EUR','신장 거부반응 피검사 트루그래프 판매']]))
 +sec('4Q26, 지난 보험금이 절반으로 축소',A.old('now','4Q26 회사 전망과 증권사 예상'))
 +sec('메디케어 규정에 95% 빠지고 다시 회복',A.old('price','주가·영업이익·PSR'))
 +A.why()};

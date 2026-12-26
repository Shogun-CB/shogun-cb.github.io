/* 뉴로크라인: 2029년 인그레자 값이 깎이기 전에 새 약이 그만큼을 채우나 */
PG['us:NBIX']=A=>{const S=A.S,LN=' class="ln"',sec=(t,b)=>`<div class="sec">${t}</div>`+b,box=(h,u,b)=>`<section><h2>${h}${u?` <small>(${u})</small>`:''}</h2>${b}</section>`,who=L=>`<div class="who">${L.map(w=>`<div style="--c:${w[1]}"><b>${w[0]}</b><i>${w[2]}</i><p>${w[3]}</p><p>${w[4]}</p></div>`).join('')}</div>`;
 /* 선 차트: 점마다 값, 선 끝에 이름과 지금 값 */
 const LC=(W,lab,Q,o)=>{const m=W<500,h=m?(o.hm||270):(o.h||330),z=m?12:16,rm=m?(o.rm||84):(o.r||150),l=m?16:26,n=lab.length,x=i=>l+i*(W-l-rm)/(n-1),av=Q.flatMap(q=>q[2]).filter(v=>!N0(v)),hi=Math.max(...av,o.hi??-1e18),lo=Math.min(...av,o.lo??0),y=sc(lo,hi,30,h-32),F=o.f,B=[],E=[];let s=o.bg?o.bg(x,y,m):'';
  if(o.zero!=null)s+=HL(l-6,y(o.zero),W-rm+8,y(o.zero),'#8A97A3',1.5,'5 5');
  const st=Math.max(1,Math.ceil(n*(m?38:46)/(W-l-rm)));lab.forEach((t,i)=>{if((n-1-i)%st==0)s+=T(x(i),h-6,t,z-(m?1:0),i==n-1?YL:'#fff','middle',700)});
  Q.forEach(([nm,c,V,op={}])=>{const I=V.map((v,i)=>i).filter(i=>!N0(V[i])),e=I.at(-1);s+=PT(I.map((i,j)=>(j?'L':'M')+x(i)+' '+y(V[i])).join(''),c,m?3:4.5);
   I.forEach(i=>{const est=op.est===i;s+=`<circle cx="${x(i)}" cy="${y(V[i])}" r="${m?(n>12?2.5:4):(n>16?4:6)}" fill="${est?'#0f1419':c}" stroke="${c}" stroke-width="2"${dt(lab[i]+(est?' 전망':'')+row(nm,F(V[i])+(o.u||''),c))}/>`;if(i!=e&&!(op.s0&&i==I[0])&&(e-i)%(st>1&&m?st:Math.max(1,Math.ceil(n*30/(W-l-rm))))==0){const p=V[i-1],q=V[i+1];B.push({x:x(i),y:y(V[i]),t:F(V[i]),c,dn:op.dn||(!N0(p)&&!N0(q)&&V[i]<=q&&V[i]<=p)})}});if(op.left)s+=T(x(e)-10,y(V[e])-z*1.5,nm+' '+F(V[e]),z+1,c,'end');else E.push([x(e),y(V[e]),nm,F(V[e]),c,0,op.dy])});
  E.sort((a,b)=>a[1]-b[1]);const gp=z*2.7;E.forEach((p,i)=>{p[5]=Math.max(p[1]-z*.2,i?E[i-1][5]+gp:z+4)+(p[6]||0)});let ov=(E.at(-1)[5]+z*1.4)-(h-30);if(ov>0)for(let i=E.length-1;i>=0;i--){E[i][5]-=ov;ov=i?Math.max(0,E[i-1][5]+gp-E[i][5]):0}
  E.forEach(p=>s+=T(p[0]+(m?8:12),p[5],p[2],z,p[4],'start')+T(p[0]+(m?8:12),p[5]+z*1.2,p[3],z+3,p[4],'start'));
  return{s:s+labs(B.sort((a,b)=>a.x-b.x),m?11.5:14,7),h}};
 const e=A.li(S.ig),a0=S.cr.findIndex(v=>!N0(v)),q=(V,i)=>(V[i]||0)/S.ig[i]*100,tot=i=>q(S.cr,i)+q(S.vy,i),CUT=38,end9=qi('1Q29');
 const key=A.put(W=>{const m=W<500,h=m?320:370,b=h-26,n=end9-a0,x=i=>(m?18:30)+(i-a0)/n*(W-(m?62:110)),y=sc(0,48,m?84:90,b),z=m?12:18;let s='';
  s+=R(x(e),y(48),x(end9)-x(e),b-y(48),'#1b232c');
  const ar=(lo,hi,c)=>{let u='',d='';for(let i=a0;i<=e;i++){u+=(i>a0?'L':'M')+x(i)+' '+y(hi(i));d=`L${x(i)} ${y(lo(i))}`+d}return`<path d="${u+d}Z" fill="${c}" opacity=".88"/>`};
  s+=ar(()=>0,i=>q(S.cr,i),YL)+ar(i=>q(S.cr,i),tot,OR);
  [['1Q27','오스테도','협상가 시행',BL],['4Q27','우울증','3상 결과',GN],['1Q29','인그레자','협상가 시행',PU]].forEach(p=>{const X=x(qi(p[0]));s+=HL(X,m?48:60,X,b,p[3],2,'4 4')+`<circle cx="${X}" cy="${m?46:56}" r="5" fill="${p[3]}"/>`+T(Math.min(W-z*2.9,X),z+2,p[1],z,p[3])+T(Math.min(W-z*2.9,X),z*2.2+3,p[2],z,p[3])});
  s+=HL(x(a0),y(CUT),x(end9),y(CUT),'#fff',2.5,'8 6')+T((x(qi('4Q27'))+x(end9))/2,y(CUT)+z*1.5,'오스테도 인하율',z,'#fff','middle',800,LN)+T((x(qi('4Q27'))+x(end9))/2,y(CUT)+z*2.9,CUT+'%',z+4,'#fff','middle',800,LN);
  [['바이캣',S.vy,OR,q(S.cr,e)+q(S.vy,e)/2],['크레네시티',S.cr,YL,q(S.cr,e)/2]].forEach(p=>s+=T(x(e)+8,y(p[3])-1,p[0],z,p[2],'start',800,LN)+T(x(e)+8,y(p[3])+z*1.15,pct(q(p[1],e)),z+2,p[2],'start',800,LN));
  for(let i=a0;i<=e;i++){if(tot(i)>1&&(!m||(e-i)%2==0))s+=T(x(i)-(m?4:6),y(tot(i))-(i==e?14:9),pct(tot(i)),i==e?z+5:z,'#fff','middle',800,LN);s+=`<rect${dt(ql(i)+row('크레네시티 ÷ 인그레자',pct(q(S.cr,i)),YL)+row('바이캣 ÷ 인그레자',pct(q(S.vy,i)),OR))} x="${x(i)-9}" y="${y(48)}" width="18" height="${b-y(48)}" fill="transparent"/>`}
  for(const p of['4Q24','4Q25','3Q26','4Q27','1Q29'])s+=T(x(qi(p)),h-5,p,z,p=='3Q26'?YL:'#fff','middle',700);
  return{s:s+HL(x(a0),b,x(end9),b),h}});
 const mil=v=>pc(v/1e6),at=(V,n)=>{const i=V.findIndex(v=>!N0(v)&&v>1e6);return Array.from({length:8},(_,j)=>V[i+j]??null)};
 const run=A.put(W=>LC(W,[1,2,3,4,5,6,7,8].map(i=>i+(W<500?'':'분기째')),[['크레네시티',YL,at(S.cr)],['인그레자',PU,at(S.ig),{dn:1}],['바이캣',OR,at(S.va),{dy:24}]],{f:mil,u:' mil USD',h:320}));
 const AU=[145,174,201,282,155,204,260,344,170,308,339,408,282,407,435,518,396,495,601,725,559,676,727],IG=S.ig.slice(20,43).map(v=>v/1e6);
 const gap=A.put(W=>LC(W,AU.map((_,i)=>ql(20+i)),[['인그레자',PU,IG],['오스테도',BL,AU,{dn:1}]],{f:pc,u:' mil USD',h:330,bg:(x,y)=>`<path d="${IG.map((v,i)=>(i?'L':'M')+x(i)+' '+y(v)).join('')}${AU.map((v,i)=>[i,v]).reverse().map(p=>`L${x(p[0])} ${y(p[1])}`).join('')}Z" fill="${PU}" opacity=".18"/>`}));
 return sec('몸이 멋대로 움직이는 병과 희귀 호르몬병',A.old('biz','뇌와 호르몬의 희귀병 약을 파는 미국 제약사'))
 +sec('한 약뿐이던 매출, 2년 새 세 약으로',A.old('brk'))
 +sec('2029년 약값 인하분, 새 약이 이미 채움',A.key('새 약 분기 매출 ÷ 인그레자 분기 매출','%',key+'<div class="nt">38%는 정가 대비 인하율, 메디케어 판매에만 적용</div>','38% 아래로 다시 내려가면 2029년 인하분을 못 메움'))
 +sec('크레네시티, 인그레자의 첫 2년보다 빠름',box('출시 뒤 분기 매출, 세 약','mil USD',run))
 +sec('4Q25에 역전했던 오스테도, 다시 바짝',box('인그레자와 오스테도 분기 매출, 미국','mil USD',gap)+who([['오스테도',BL,'이스라엘 복제약 회사 테바의 약','2025년 미국 매출 2.2 bil USD','인그레자와 같은 두 병을 치료, 값 인하는 2년 먼저'],['아투멜난트',PU,'미국 버텍스가 산 크리네틱스의 약','2026년 9월 약 10 bil USD에 회사째 인수','크레네시티와 같은 부신 병, 아직 3상']]))
 +sec('4Q26, 앞당겨진 주문만큼 쉬어 감',A.old('now','4Q26 회사 전망과 증권사 예상'))
 +sec('이익은 최대, PER은 평소의 절반',A.old('price','주가·영업이익·PER'))
 +A.why()};

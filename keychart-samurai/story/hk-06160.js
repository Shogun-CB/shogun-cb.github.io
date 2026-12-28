/* 비원 메디슨: 백혈병 알약 시장에서 브루킨사 몫이 더 커지나 */
PG['hk:06160']=A=>{const S=A.S,LN=' class="ln"',sec=(t,b)=>`<div class="sec">${t}</div>`+b,box=(h,u,b)=>`<section><h2>${h}${u?` <small>(${u})</small>`:''}</h2>${b}</section>`,who=L=>`<div class="who">${L.map(w=>`<div style="--c:${w[1]}"><b>${w[0]}</b><i>${w[2]}</i><p>${w[3]}</p><p>${w[4]}</p></div>`).join('')}</div>`;
 /* 선 차트: 점마다 값, 선 끝에 이름과 지금 값 */
 const LC=(W,lab,Q,o)=>{const m=W<500,h=m?(o.hm||270):(o.h||330),z=m?12:16,rm=m?(o.rm||84):(o.r||150),l=m?16:26,n=lab.length,x=i=>l+i*(W-l-rm)/(n-1),av=Q.flatMap(q=>q[2]).filter(v=>!N0(v)),hi=Math.max(...av,o.hi??-1e18),lo=Math.min(...av,o.lo??0),y=sc(lo,hi,30,h-32),F=o.f,B=[],E=[];let s=o.bg?o.bg(x,y,m):'';
  if(o.zero!=null)s+=HL(l-6,y(o.zero),W-rm+8,y(o.zero),'#8A97A3',1.5,'5 5');
  const st=Math.max(1,Math.ceil(n*(m?38:46)/(W-l-rm)));lab.forEach((t,i)=>{if((n-1-i)%st==0)s+=T(x(i),h-6,t,z-(m?1:0),i==n-1?YL:'#fff','middle',700)});
  Q.forEach(([nm,c,V,op={}])=>{const I=V.map((v,i)=>i).filter(i=>!N0(V[i])),e=I.at(-1);s+=PT(I.map((i,j)=>(j?'L':'M')+x(i)+' '+y(V[i])).join(''),c,m?3:4.5);
   I.forEach(i=>{const est=op.est===i;s+=`<circle cx="${x(i)}" cy="${y(V[i])}" r="${m?(n>12?2.5:4):(n>16?4:6)}" fill="${est?'#0f1419':c}" stroke="${c}" stroke-width="2"${dt(lab[i]+(est?' 전망':'')+row(nm,F(V[i])+(o.u||''),c))}/>`;const lb=op.lb&&op.lb.find(p=>p[0]==i);if(op.lb?lb:i!=e&&!(op.s0&&i==I[0])&&(e-i)%(st>1&&m?st:Math.max(1,Math.ceil(n*30/(W-l-rm))))==0){const p=V[i-1],q=V[i+1];B.push({x:x(i)+(op.dx||0)*(m?.6:1),y:y(V[i]),t:F(V[i]),c,dn:lb?lb[1]:op.dn||(!N0(p)&&!N0(q)&&V[i]<=q&&V[i]<=p)})}});if(op.left)s+=T(x(e)-10,y(V[e])-z*1.5,nm+' '+F(V[e]),z+1,c,'end');else E.push([x(e),y(V[e]),nm,F(V[e]),c,0,op.dy])});
  E.sort((a,b)=>a[1]-b[1]);const gp=z*2.7;E.forEach((p,i)=>{p[5]=Math.max(p[1]-z*.2,i?E[i-1][5]+gp:z+4)+(p[6]||0)});let ov=(E.at(-1)[5]+z*1.4)-(h-30);if(ov>0)for(let i=E.length-1;i>=0;i--){E[i][5]-=ov;ov=i?Math.max(0,E[i-1][5]+gp-E[i][5]):0}
  E.forEach(p=>s+=T(p[0]+(m?8:12),p[5],p[2],z,p[4],'start')+T(p[0]+(m?8:12),p[5]+z*1.2,p[3],z+3,p[4],'start'));
  return{s:s+labs(B.sort((a,b)=>a.x-b.x),m?11.5:15,7),h}};
 const Y=['2020','2021','2022','2023','2024','2025','최근 1년'],B=[42,218,565,1291,2644,3929,4880],C=[522,1238,2057,2514,3129,3518,3976],I=[5314,5408,4568,3596,3347,2869,2280],L=[['브루킨사',YL,B],['칼퀀스',BL,C],['임브루비카',PU,I]],T0=Y.map((_,i)=>B[i]+C[i]+I[i]);
 /* 칸 높이 = 몫, 위 숫자 = 세 약 매출 합계 */
 const key=A.put(W=>{const m=W<500,h=m?320:365,z=m?12:19,t0=m?24:30,b=h-(m?28:34),gp=m?3:5,w=(W-gp*6)/7;let x=0,s='';
  Y.forEach((n,i)=>{let y=b;L.forEach(([nm,c,V])=>{const p=V[i]/T0[i],H=p*(b-t0),t=pct(p*100);y-=H;s+=R(x,y,w,H-1.5,c,dt(n+row(nm,f(V[i]/1e3,1)+' bil USD · '+t,c)));if(H>z+4)s+=T(x+w/2,y+H/2+(i==6?z*.95:z*.36),t,Math.min(z,w/2.3),INK)+(i==6?T(x+w/2,y+H/2-z*.35,nm,z,INK):'')});
   s+=T(x+w/2,t0-9,(T0[i]/1e3).toFixed(1),z-1,'#fff')+T(x+w/2,h-7,m&&n=='최근 1년'?'최근':m?"'"+n.slice(2):n,z-1,i==6?YL:'#fff','middle',700);x+=w+gp});
  return{s,h}});
 /* 해마다 누가 늘고 누가 줄었나 */
 const Z=Y.slice(1,6),df=A.put((W,off)=>{const m=W<500,h=m?270:320,z=m?12:17,g=W/5,y=sc(-1000,1400,24,h-34),bw=g*.27;let s=HL(4,y(0),W-4,y(0),'#8A97A3',1.5);
  Z.forEach((n,i)=>{L.forEach(([nm,c,V],j)=>{if(off.has(nm))return;const d=V[i+1]-V[i],X=g*(i+.5)+(j-1.5)*bw;s+=R(X+1,Math.min(y(0),y(d)),bw-2,Math.abs(y(d)-y(0)),c,dt(n+row(nm,(d>0?'+':'')+pc(d)+' mil USD',c)))+T(X+bw/2,y(d)+(d<0?z+2:-6),(d>0?'+':'')+pc(d).replace(',',''),m?10.5:15,c)});s+=T(g*(i+.5),h-6,n,z,'#fff','middle',700)});return{s,h}},L.map(l=>[l[0],l[1]]));
 /* 매출 100달러를 올리는 데 쓴 돈 */
 const K=S.cost.map((v,i)=>S.rvq[i]>5e7?v/S.rvq[i]*100:null),e=A.li(K),a0=qi('1Q22'),co=A.qt({n:e+1,a0,draw:(a,b,W)=>{const g=grd(W,a,b),h=g.m?260:310,y=sc(0,Math.max(...cut(K,g).filter(v=>!N0(v)),1),30,h-4);let s='';for(let i=a;i<=b;i++){const v=K[i],o=v>100;if(N0(v))continue;s+=HB(i,g.x(i)-g.sw*.42,y(v),g.sw*.84,y(0)-y(v),o?OR:GN)+T(g.x(i),o?y(v)-7:Math.min(y(0)-3,y(v)+(g.m?17:24)),pc(v),sz1(pc(v),g.sw,g.m?12:17),o?OR:INK)}
  return{s:s+HL(6,y(100),W-6,y(100),'#fff',2),h,tip:i=>ql(i)+(N0(K[i])?'':'<br>매출 100달러당 비용 '+pc(K[i])+'달러')}}});
 /* 분기 매출·재고(mil USD)와 재고 개월수 = 재고 ÷ 분기 매출원가 × 3 */
 const vR=[1,0,null,0,null,null,220,18,33,53,54,59,78,243,50,57,52,66,91,100,606,150,206,214,307,342,388,380,448,595,781,634,752,929,1002,1128,1117,1315,1412,1498,1513,1705,1890].map(v=>N0(v)?null:v*1e6),vI=[null,null,null,null,null,null,6,11,7,6,20,16,13,49,38,29,29,33,36,89,73,118,151,243,246,262,291,282,297,321,317,416,447,443,432,495,495,503,532,608,682,733,808].map(v=>N0(v)?null:v*1e6),vM=[null,null,null,null,null,null,8.8,10.8,4.9,3.0,6.8,5.3,2.6,8.2,5.6,4.8,6.1,7.0,5.0,12.7,6.7,9.7,9.6,15.0,11.3,11.1,11.4,11.5,10.9,10.0,9.9,11.8,10.7,9.6,7.6,9.2,9.0,9.2,8.1,12.8,12.2,12.6,11.2],stk=A.inv({rv:vR,inv:vI,mo:vM,a0:qi('1Q18'),hot:i=>i>=39});
 return sec('미국은 백혈병 알약 하나, 중국은 여러 항암제',A.old('biz','매일 먹는 백혈병 알약을 세계에 파는 항암제 회사'))
 +sec('중국 회사로 시작해 매출의 절반은 미국',A.old('brk'))
 +sec('세 알약 가운데 1%에서 44%까지',A.key('같은 계열 세 알약의 매출 점유율과 합계, 연간','%, 합계는 bil USD',key+'<div class="nt">임브루비카는 애브비가 인식한 매출만</div>','이 비율이 더 안 오르면 시장이 커지는 만큼만 성장'))
 +sec('임브루비카가 잃은 환자, 브루킨사가 더 차지',box('세 알약 매출의 전년 대비 증감액','mil USD',df)+who([['칼퀀스',BL,'영국 아스트라제네카의 알약','2025년 매출 3.5 bil USD','같은 방식, 백혈병 첫 치료에서 경쟁'],['임브루비카',PU,'미국 애브비·존슨앤드존슨의 원조 약','2025년 애브비 매출 2.9 bil USD','맞대결 시험에서 브루킨사에 짐'],['제이퍼카',OR,'미국 릴리의 새 방식 알약','1Q26 매출 165 mil USD, YoY 79%','내성 환자용에서 26년 10월 첫 치료로 확대']]))
 +sec('2025년부터 매출 안에서 임상비를 해결',box('매출 100달러당 비용, 분기','달러',co+'<div class="nt">흰 선 100 위는 영업적자</div>'))
 +sec('재고 YoY 52%, 매출 34%보다 빠름',box('분기 매출과 재고, 재고 개월수',A.u(A.cv(vR))[1]+', 막대는 개월수',stk+'<div class="nt">완제품 재고가 9개월 새 249에서 468 mil USD로 증가</div>'))
 +sec('3Q26에 당겨 받은 50 mil, 4Q26은 제자리',A.old('now','4Q26 회사 전망과 증권사 예상'))
 +sec('흑자 뒤 이익이 늘며 PER은 33배로',A.old('price','주가·영업이익·PSR'))
 +A.why()};

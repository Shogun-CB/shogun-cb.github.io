PG['jp:7936']=A=>{const{S}=A,sec=(t,b)=>`<div class="sec">${t}</div>`+b,box=(h,u,b)=>`<section><h2>${h}${u?` <small>(${u})</small>`:''}</h2>${b}</section>`,usd=(A.cy(2020,1)!=1);
 /* 사업별 이익 = 매출 × OPM, 최근 1년 합 */
 const G=[['러닝화',S.run,S.runm,BL],['스포츠스타일',S.sps,S.spsm,OR],['오니츠카타이거',S.ot,S.otm,YL]].map(g=>[g[0],t4(A.cv(g[1].map((v,i)=>N0(v)||N0(g[2][i])?null:v*g[2][i]/100))),g[3]]),e=A.li(G[0][1]),U=A.u(G[0][1]);
 const riv=A.qt({n:e+1,a0:19,draw:(a,b,W,off)=>{const g=grd(W,a,b),H=g.m?340:380,z=g.m?12:16,Q=G.filter(q=>!off.has(q[0])),sum=i=>Q.reduce((t,q)=>t+(q[1][i]||0),0);let mx=1;for(let i=a;i<=b;i++)mx=Math.max(mx,sum(i));const y=sc(0,mx,z*2+6,H-4);let s='',base=i=>0;
  Q.forEach(q=>{const lo=base,hi=i=>lo(i)+q[1][i];let up='',dn='';for(let i=a;i<=b;i++){up+=(i==a?'M':'L')+g.x(i)+' '+y(hi(i));dn='L'+g.x(i)+' '+y(lo(i))+dn}s+=PT(up+dn+'Z','#0f1419',1.5,q[2]);
   for(let i=a;i<=b;i++){const h=y(lo(i))-y(hi(i)),st=g.m?4:2;if((b-i)%st==0&&h>z+4&&(i==b||i<b-(g.m?3:2)))s+=i==b?T(g.x(i)-5,y(lo(i)+q[1][i]/2)+z*.36,f(q[1][i]/U[0]),z+6,INK,'end'):T(Math.max(14,g.x(i)),y(lo(i)+q[1][i]/2)+z*.36,f(q[1][i]/U[0]),z,INK)}
   const j=b-(g.m?6:7);if(j>a&&y(lo(j))-y(hi(j))>z*2.6);base=hi});
  for(let i=a;i<=b;i++)if((b-i)%(g.m?4:2)==0)s+=T(Math.max(16,Math.min(W-18,g.x(i))),y(sum(i))-8,f(sum(i)/U[0]),i==b?z+7:z+1,'#fff','middle',800,' class="ln"');
  [...Q].reverse().forEach((q,k)=>s+=T(g.m?14:22,(g.m?26:44)+k*(g.m?20:30),q[0]+' '+f(q[1][b]/U[0]),g.m?14:21,q[2],'start'));
  return{s,h:H,tip:i=>ql(i)+' 최근 1년'+Q.map(q=>row(q[0],f(q[1][i]/U[0])+' '+U[1],q[2])).join('')}}});
 /* 하코네 역전 마라톤 착용 비중: 띠 */
 const B=[['아식스',YL],['나이키',BL],['아디다스',GN],['미즈노',PU],['그 밖',GR]],HK={2017:[67,36,49,54,4],2018:[54,58,35,37,26],2019:[51,95,39,24,21],2020:[7,177,7,9,10],2021:[0,201,0,0,9],2022:[24,154,28,2,2],2023:[32,130,38,0,10],2024:[57,98,42,0,33],2025:[54,49,76,0,31],2026:[60,35,75,0,40]};
 const hk=A.put((W,off)=>{const m=W<500,H=m?350:400,Y=Object.keys(HK),z=m?12:17,w=(W-8)/Y.length,bw=w*(m?.62:.5),x=i=>4+w*(i+.5),top=8,bot=H-(m?26:34),P=Y.map(q=>{let t=0;const s=HK[q].reduce((a,b)=>a+b,0);return HK[q].map(v=>{const o=[t,v/s];t+=v/s;return o})}),y=v=>bot-v*(bot-top);let s='';
  B.forEach((b,j)=>{if(off.has(b[0]))return;for(let i=0;i<Y.length-1;i++){const p=P[i][j],q=P[i+1][j],x1=x(i)+bw/2,x2=x(i+1)-bw/2,c=(x1+x2)/2;if(p[1]+q[1]>0)s+=`<path d="M${x1} ${y(p[0]+p[1])}C${c} ${y(p[0]+p[1])} ${c} ${y(q[0]+q[1])} ${x2} ${y(q[0]+q[1])}L${x2} ${y(q[0])}C${c} ${y(q[0])} ${c} ${y(p[0])} ${x1} ${y(p[0])}Z" fill="${b[1]}" opacity=".38"/>`}
   Y.forEach((q,i)=>{const p=P[i][j],h=p[1]*(bot-top);if(!p[1])return;s+=R(x(i)-bw/2,y(p[0]+p[1]),bw,h,b[1],dt(q+'년 '+b[0]+' '+Math.round(p[1]*100)+'%, '+HK[q][j]+'명'));if(h>z+3)s+=T(x(i),y(p[0]+p[1]/2)+z*.36,Math.round(p[1]*100)+'%',Math.min(z,bw/2.4),INK)})});
  Y.forEach((q,i)=>s+=T(x(i),H-6,m?"’"+q.slice(2):q,m?13:17,'#fff','middle',700));if(!off.has('아식스'))s+=T(x(4),y(0)-6,'0%',z,YL,'middle',800,' class="ln"');return{s,h:H}},B);
 /* 러닝화 브랜드 연매출, 달러 */
 const L=[['아식스',YL,'일본',[[2016,3.67],[2017,3.57],[2018,3.5],[2019,3.47],[2020,3.08],[2021,3.68],[2022,3.68],[2023,4.06],[2024,4.48],[2025,5.42]]],['뉴발란스',PU,'미국 비상장사',[[2019,4],[2020,3.4],[2021,4.4],[2022,5.3],[2023,6.5],[2024,7.8],[2025,9.2]]],['온',GN,'스위스',[[2019,.27],[2020,.45],[2021,.79],[2022,1.28],[2023,1.99],[2024,2.63],[2025,3.64]]],['호카',OR,'미국 데커스',[[2022,1.41],[2023,1.81],[2024,2.23],[2025,2.59]]]];
 const rc=A.put(W=>{const m=W<500,H=m?330:390,z=m?12:17,rm=m?112:200,x=t=>26+(t-2016)/9*(W-rm-26),y=sc(0,9.6,16,H-32);let s='';for(let q=2016;q<=2025;q++)s+=T(x(q),H-7,m?"’"+(q-2000):q,z-(m?0:1),'#fff','middle',700);const Z=[];for(const l of L){s+=PT(l[3].map((p,i)=>(i?'L':'M')+x(p[0])+' '+y(p[1])).join(''),l[1],l[1]==YL?6:3.5);l[3].forEach((p,i)=>{const n=l[3].length-1;s+=`<circle cx="${x(p[0])}" cy="${y(p[1])}" r="${l[1]==YL?6:4.5}" fill="${l[1]}"${dt(l[0]+' '+p[0]+'<br>'+f(p[1])+' bil USD')}/>`;if(i<n&&(!m||i%2==0)&&!(l[1]==PU&&i==0&&m))s+=T(x(p[0]),y(p[1])+(l[1]==OR||l[1]==YL&&p[0]>2018?z+9:-10),f(p[1]),z-1,l[1],'middle',800,' class="ln"')});const p=l[3].at(-1),Y=y(p[1])+(l[1]==GN?(m?-9:-14):l[1]==OR?(m?6:10):0);s+=T(x(2025)+12,Y+(m?-1:-2),l[0]+' '+f(p[1]),m?15:22,l[1],'start')+T(x(2025)+12,Y+(m?14:19),l[2],m?12:16,'#fff','start',700)}return{s,h:H}});
 const who=[['나이키',BL,'미국, 세계 1위 운동화','연매출 51.4 → 46.4 bil USD(24.5 → 26.5월 결산)','미국 전문점 러닝화가 되살아나 아식스와 재대결'],['아디다스',GN,'독일, 세계 2위 운동화','2025년 매출 24.8 bil EUR, 5% 증가','러닝화와 옛 운동화 유행 모두에서 경쟁'],['호카·온',OR,'푹신한 밑창으로 큰 신생 브랜드','2025년 매출 2.6·3.6 bil USD','비싼 러닝화 손님을 두고 경쟁'],['뉴발란스',PU,'미국, 옛 러닝화를 평상복으로 유행시킨 회사','2025년 매출 9.2 bil USD, 19% 증가','스포츠스타일의 가장 가까운 상대']];
 return sec('러닝화로 이름을 쌓고 평상복·패션 신발로 이익',A.old('biz','러닝화 이름으로 평상복 신발까지 파는 회사'))
 +sec('오니츠카·스포츠스타일이 매출의 40%',A.old('brk'))
 +sec('평상복 이익이 4Q25부터 러닝화를 추월',A.key('사업별 영업이익, 최근 1년 합',U[1]+', 본사 비용 빼기 전',riv,'러닝화 이익은 정체 시작, 스포츠스타일 주문이 꺾이면 성장도 멈춤'))
 +sec('대학 마라톤 점유율 0%에서 29%로 회복',box('하코네 역전 마라톤 출전 선수의 신발 브랜드','%, 매년 1월',hk))
 +sec('세계 러닝화 붐, 뉴발란스가 가장 크게 성장',box('운동화 브랜드 연매출','bil USD, 호카는 이듬해 3월 결산',rc)+box('경쟁사 규모와 겹치는 곳','',`<div class="who" style="grid-template-columns:repeat(auto-fit,minmax(230px,1fr));margin-top:4px">${who.map(w=>`<div style="--c:${w[1]};grid-column:auto"><b>${w[0]}</b><i>${w[2]}</i><p>${w[3]}</p><p>${w[4]}</p></div>`).join('')}</div>`))
 +sec('4Q26 매출은 27% 성장으로 반등 예상',A.old('now','이번 분기, 4Q26'))
 +sec('이익은 2년 새 두 배, PER은 5년 최저권',A.old('price','주가·영업이익·PER'))
 +A.why()};

PG['us:EAT']=A=>{const{S}=A,nf=A.o.base.now.f,now=()=>A.old('now',nf.h+` <small>(${nf.u})</small>`).replace(/<h3 class="rh">.*?<\/h3>/,''),why=()=>A.why().replace(/(<section class="gosp"><h2>).*?<\/h2>/,'$1매출 YoY, 회사 전체 <small>(%)</small></h2>'),sec=(t,b)=>`<div class="sec">${t}</div>`+b,box=(h,u,b)=>`<section><h2>${h}${u?` <small>(${u})</small>`:''}</h2>${b}</section>`;
 /* 1년 전 대비 증감을 이어 붙인 지수, 2015년 평균 = 100, 최근 4분기 평균 */
 const ix=V=>{const v=[100,100,100,100];V.forEach((x,i)=>v[i+4]=N0(x)?null:v[i]*(1+x/100));return V.map((x,i)=>N0(x)?null:(v[i+1]+v[i+2]+v[i+3]+v[i+4])/4)},G=ix(S.trf),C=ix(S.cmp),K=C.map((v,i)=>N0(v)?null:v/G[i]*100),e=A.li(G);
 const gap=A.qt({n:e+1,a0:0,lg:[['손님 수',YL],['1인당 주문액',BL]],draw:(a,b,W,off)=>{const g=grd(W,a,b),h=g.m?300:350,on=[[K,BL,'1인당 주문액'],[G,YL,'손님 수']].filter(q=>!off.has(q[2])),v=on.flatMap(q=>cut(q[0],g)),y=sc(Math.min(80,...v)-3,Math.max(110,...v),34,h-10),y0=y(100);let s='';
  if(!off.has('손님 수'))for(let i=a;i<=b;i++){const Y=y(G[i]);s+=R(g.x(i)-g.sw/2-.3,Math.min(Y,y0),g.sw+.6,Math.abs(Y-y0),G[i]<100?OR:YL,' opacity=".3"')}
  s+=HL(10,y0,W-10,y0,'#8A97A3',1.5,'5 5');
  for(const[V,c,nm]of on){let d='';for(let i=a;i<=b;i++)d+=(d?'L':'M')+g.x(i)+' '+y(V[i]);s+=PT(d,c,4);for(let i=a;i<=b;i++){s+=`<circle class="hl" data-k="${i}" data-f="${c}" cx="${g.x(i)}" cy="${y(V[i])}" r="3.4" fill="${c}"/>`;const low=nm=='손님 수'&&V[i]==Math.min(...cut(V,g)),st=g.m?8:5;if(i==b||low||((b-i)%st==0&&b-i>2&&!(nm=='손님 수'&&Math.abs(i-V.indexOf(Math.min(...cut(V,g))))<3)&&i>a+(g.m?4:3))){const z=i==b?(g.m?19:26):g.m?14:17,t=pc(V[i]);s+=T(Math.min(W-z*t.length*.32,g.x(i)-(c==BL&&i<b&&V[i]>112?z*1.1:0)),y(V[i])+(c==YL&&V[i]<100?z+7:-10),t,z,c,'middle',800,' class="ln"')}}}
  return{s,h,tip:i=>ql(i)+`<br>손님 수 ${pc(G[i])}<br>1인당 주문액 ${pc(K[i])}<br>둘을 곱한 매장 매출 ${pc(C[i])}`}}});
 /* 가로 = 한 곳 연 매출, 세로 = 식당 OPM, 결산연도 순서로 이은 길 */
 const P=[[16,3.0,16.7],[17,2.9,15.7],[18,2.8,14.9],[20,2.6,11.1],[21,2.9,13.6],[22,3.2,12.2],[23,3.4,11.2],[24,3.6,13.3],[25,4.5,17.5],[26,5.0,17.8]];
 const path=A.put(W=>{const m=W<500,h=m?300:350,x=v=>(m?34:52)+(v-2.45)/(5.2-2.45)*(W-(m?56:90)),y=sc(10,19.4,m?34:36,h-(m?44:52)),z=m?14:19;let s='';for(const t of[12,14,16,18])s+=HL(m?34:52,y(t),W-6,y(t),'#2a3540')+T(m?30:46,y(t)+5,t+'%',m?12:16,'#fff','end',700);for(const t of[3,4,5])s+=HL(x(t),20,x(t),h-(m?40:46),'#2a3540')+T(x(t),h-(m?24:26),t.toFixed(1),m?12:16,'#fff','middle',700);
  s+=T(W-6,h-(m?6:5),'매장당 연 매출 (mil USD)',m?13:17,'#fff','end')+T(2,m?14:18,'식당 OPM',m?13:17,'#fff','start');
  const seg=(i,j,c,w)=>{let d='';for(let k=i;k<=j;k++)d+=(k>i?'L':'M')+x(P[k][1])+' '+y(P[k][2]);s+=PT(d,c,w)};seg(0,3,OR,m?3.5:5);seg(3,6,'#6b7a88',m?3.5:5);seg(6,9,YL,m?4.5:7);
  const at={16:[0,-13],17:[-6,-13,'end'],18:[-10,-10,'end'],20:[0,24],21:[-12,2,'end'],22:[8,-12,'start'],23:[4,24],24:[14,14,'start'],25:[-6,-15,'end'],26:[0,-18]};
  P.forEach(([q,a,b],i)=>{const c=i<4?OR:i<6?'#c3ccd4':YL,l=i==9,o=at[q];s+=`<circle cx="${x(a)}" cy="${y(b)}" r="${l?(m?8:12):m?5:7}" fill="${c}" stroke="#0f1419" stroke-width="2" data-t="20${q}.6 결산<br>한 곳 ${a.toFixed(1)} mil USD<br>식당 OPM ${pc(b)}%"/>`+T(x(a)+o[0],y(b)+o[1]*(m?.85:1),"’"+q+(l||i==0||q==23?` ${pc(b)}%`:''),l?z+5:z,c,o[2]||'middle',800,' class="ln"')});
  return{s,h}});
 /* 체인별 한 곳 연 매출. 결산이 끝난 시점에 점 */
 const L=[['텍사스 로드하우스',[4.805,4.973,5.209,5.555,4.649,6.364,6.943,7.642,8.342,8.687].map((v,i)=>[2016.99+i,v]),OR],['올리브가든',[4.5,4.7,4.8,5,4.5,4.1,5.1,5.5,5.6,5.6,5.8].map((v,i)=>[2016.4+i,v]),BL],['칠리스',[[2016.48,3],[2017.48,2.9],[2018.48,2.8],[2020.48,2.6],[2021.48,2.9],[2022.48,3.2],[2023.48,3.4],[2024.48,3.6],[2025.48,4.5],[2026.48,5]],YL],['애플비',[45.3,43.6,46.7,47.3,37.1,50.9,53.7,54,52.3,54.3].map((v,i)=>[2016.99+i,v*.052]),PU]];
 const auv=A.put(W=>{const m=W<500,h=m?300:350,rt=m?128:210,z=m?14:19,X=t=>8+(t-2016.3)/(2026.6-2016.3)*(W-rt-16),y=sc(1.5,9,18,h-30);let s='';for(let q=2017;q<=2026;q+=m?3:1)s+=HL(X(q),8,X(q),h-24,'#2a3540')+T(X(q),h-6,"’"+(q-2000),m?13:17,'#fff','middle',700);
  for(const[n,V,c]of L){const me=c==YL;s+=PT(V.map((p,i)=>(i?'L':'M')+X(p[0])+' '+y(p[1])).join(''),c,me?6:3.5);V.forEach((p,i)=>{s+=`<circle cx="${X(p[0])}" cy="${y(p[1])}" r="${me?6:4.5}" fill="${c}" data-t="${n}<br>${Math.floor(p[0])}년 결산 ${p[1].toFixed(1)} mil USD"/>`;if(i<V.length-1&&(m?i%3==0:i%2==0))s+=T(Math.max(12,X(p[0])),y(p[1])+(c==PU?z+6:-10),p[1].toFixed(1),z-2,c,'middle',800,' class="ln"')});const p=V.at(-1);s+=T(X(2026.6)+12,y(p[1])+(n=='올리브가든'?-2:n=='칠리스'?z*.7:6),n+' '+p[1].toFixed(1),m&&n.length>6?11.5:z,c,'start')}
  return{s,h}});
 const who=[['텍사스 로드하우스',OR,'미국 스테이크 체인','연 매출 5.9 bil USD, 한 곳 매출이 가장 큰 상대','가족 저녁 한 끼를 두고 경쟁. 가격대는 한 단계 위'],['올리브가든',BL,'다든이 운영하는 이탈리아 식당','연 매출 5.6 bil USD, 빵·수프 무한 제공','같은 쇼핑몰 옆자리. 기존점 4% 증가, 칠리스는 10%'],['애플비',PU,'가맹점 위주의 미국식 식당','연 매출 4.2 bil USD, 한 곳 매출은 칠리스의 절반 남짓','버거·안주·맥주까지 메뉴가 거의 같은 상대'],['패스트푸드',GN,'맥도날드 같은 햄버거 체인','미국 매출만 55 bil USD. 세트값이 10달러 안팎까지 상승','10.99달러 세트가 직접 겨누는 상대']];
 return sec('10.99달러로 부르고 안주로 더 받는 식당',A.old('biz','10.99달러 세트로 부르는 미국 식당 체인'))
 +sec(`매출의 ${pc(S.chs[A.li(S.chs)])}%는 칠리스, 마지아노스는 6분기째 감소`,A.old('brk'))
 +sec('8년 잃은 손님, 다섯 분기 만에 회복',A.key('칠리스 손님 수와 1인당 주문액, 기존 매장','2015년 = 100, 최근 1년 평균',gap,'손님 수가 다시 줄면 가격 인상만 남아 2023년으로 후퇴'))
 +sec('10년 새 매장 매출 67%, OPM은 1%p 상승',box('매장당 연 매출 × 식당 OPM, 칠리스 직영','6월 결산',path))
 +sec('애플비는 따돌렸고 올리브가든이 바로 앞',box('매장당 연 매출, 체인별','mil USD',auv)+box('손님이 겹치는 식당 네 곳','',`<div class="who">${who.map(w=>`<div style="--c:${w[1]}"><b>${w[0]}</b><i>${w[2]}</i><p>${w[3]}</p><p>${w[4]}</p></div>`).join('')}</div>`))
 +sec('4Q26 전망은 5%, 10월 출발은 그 위',now())
 +sec('손님이 돌아오자 30달러에서 220달러로',A.old('price','주가·영업이익·PER'))
 +why()};

PG['us:NVDA']=A=>{const{S}=A,sec=(t,b)=>`<div class="sec">${t}</div>`+b,box=(h,u,b)=>`<section><h2>${h}${u?` <small>(${u})</small>`:''}</h2>${b}</section>`;
 const cap=t4(S.cxs),dc=t4(S.dc),e=Math.min(end(cap),end(dc)),st=qi('4Q21');
 /* 가로 빅테크 투자, 세로 데이터센터 매출. 둘 다 최근 1년 */
 const way=A.put(W=>{const m=W<500,h=m?360:400,L=m?40:58,B=h-(m?46:54),x=v=>L+v/630e9*(W-L-(m?14:26)),y=v=>B-v/375e9*(B-24),z=m?12:16;let s='';
  for(const[r,c]of[[.1,'#3a4a57'],[.3,'#3a4a57'],[.6,'#3a4a57']]){const X=Math.min(630e9,375e9/r);s+=HL(x(0),y(0),x(X),y(X*r),c,1.5,'5 6')+T(x(X)-(m?3:6),y(X*r)+(r==.6?-6:-8),`투자의 ${r*100}%`,z,'#A9B4BF','end',700)}
  s+=HL(L,B,W-8,B,'#6b7a88')+HL(L,18,L,B,'#6b7a88');for(const v of[200,400,600])s+=T(x(v*1e9),B+(m?17:21),v,z,'#fff','middle',700);for(const v of[100,200,300])s+=T(L-6,y(v*1e9)+5,v,z,'#fff','end',700);
  s+=T(W-8,h-6,'빅테크 4사 설비투자 →',m?13:17,BL,'end')+T(L+8,m?20:24,'↑ 데이터센터 매출',m?13:17,YL,'start');let d='';for(let i=st;i<=e;i++)d+=(i==st?'M':'L')+x(cap[i])+' '+y(dc[i]);s+=PT(d,YL,m?3:4);
  for(let i=st;i<=e;i++){const k=i%4==3||i==e;s+=`<circle cx="${x(cap[i])}" cy="${y(dc[i])}" r="${i==e?(m?6:8):k?(m?4.5:6):3}" fill="${YL}"${dt(`${ql(i)}까지 1년<br>설비투자 ${f(cap[i]/1e9)} bil USD<br>데이터센터 ${f(dc[i]/1e9)} bil USD<br>투자의 ${pc(dc[i]/cap[i]*100)}%`)}/>`;
   if(k&&i!=st+4)s+=T(x(cap[i])-(m?7:11),y(dc[i])-(m?6:9),(i==e?ql(i):2016+(i>>2)+'년')+' '+pc(dc[i]/1e9),i==e?(m?16:23):(m?13:17),i==e?YL:'#fff','end')}
  return{s,h}});
 /* AI칩 세 회사 매출을 100으로 */
 const D0=qi('2Q23'),amd=S.dc.map(()=>null);[1321,1598,2282,2337,2834,3549,3859,3674,3240,4341,5380,5775,6718,8546].forEach((v,i)=>amd[D0+i]=v*1e6);const av=D.cos.find(c=>c.k=='us:AVGO').deep.s.ai,P=[['엔비디아',S.dc,YL],['브로드컴 AI칩',av,OR],['에이엠디 데이터센터',amd,BL]],n=Math.min(end(S.dc),end(av),end(amd)),tot=i=>P.reduce((t,p)=>t+(p[1][i]||0),0),sh=i=>S.dc[i]/tot(i)*100;
 const mix=A.qt({n:n+1,a0:D0,lg:P.map(p=>[p[0],p[2]]),draw:(a,b,W,off)=>{const g=grd(W,a,b),h=g.m?250:215;let s='';const Q=P.filter(p=>!off.has(p[0]));for(let i=a;i<=b;i++){let y=h-2;for(const p of Q){const v=p[1][i]/tot(i)*100,H=v/100*(h-6),t=pct(v),c=p[2];y-=H;s+=`<rect class="hl" data-st="1" data-k="${i}" x="${g.x(i)-g.sw*.47}" y="${y}" width="${g.sw*.94}" height="${H}" fill="${c}" stroke="#0f1419"/>`;const z=Math.min(g.m?12.5:17,g.sw*.94/(t.length*.6),H*.82);if(z>=8)s+=T(g.x(i),y+H/2+z*.36,t,z,INK,'middle',i==b?800:700)}}return{s,h,tip:i=>ql(i)+P.map(p=>row(p[0],`${f(p[1][i]/1e9)} bil USD, ${pct(p[1][i]/tot(i)*100)}`,p[2])).join('')}}});
 const who=[['구글 맞춤칩',GN,'알파벳이 직접 설계한 티피유','올해 약 430만 개, 2027년 1,000만 개 출하 계획','앤트로픽에 판매 시작. 빅테크 밖 고객까지 경쟁'],['브로드컴',OR,'구글·앤트로픽 칩을 대신 설계','3Q26 AI칩 매출 22 bil USD, YoY +243%','빅테크가 엔비디아 대신 고르는 첫 번째 길'],['에이엠디',BL,'미국의 두 번째 범용 AI칩 회사','3Q26 데이터센터 매출 8.5 bil USD, YoY +97%','오픈AI·메타가 고객. CPU 매출도 포함된 숫자'],['화웨이',PU,'중국 1위 통신장비 회사의 어센드 칩','올해 AI칩 매출 목표 12 bil USD, 작년 7.5','상반기 중국 점유율 엔비디아 34%, 화웨이 28%']];
 /* 미리 산 부품과 1년 매출 */
 const rt=t4(S.rev),sb=S.supb.map(v=>N0(v)?null:v*1e9),ep=end(S.supb),q0=qi('1Q22');
 const pre=A.qt({n:ep+1,a0:q0,draw:(a,b,W,off)=>{const g=grd(W,a,b),h=g.m?270:330,L=[[rt,BL,'최근 1년 매출'],[sb,OR,'부품 선주문']].filter(p=>!off.has(p[2])),y=sc(0,Math.max(1,...L.flatMap(p=>cut(p[0],g))),g.m?44:52,h-24);let s='';for(const p of L){let d='',f0=null,l0;for(let i=a;i<=b;i++)if(!N0(p[0][i])){f0??=i;l0=i;d+=(d?'L':'M')+g.x(i)+' '+y(p[0][i])}s+=PT(d+`L${g.x(l0)} ${h}L${g.x(f0)} ${h}Z`,'none',0,p[1],p[1]==OR?.45:.25)+PT(d,p[1],3.5)}
  s+=all(...L.map(p=>ln(p[0],y,p[1],g,v=>f(v/1e9),{join:1,dn:p[1]==OR&&0,sz:g.m?12:15.5})))+T(W-3,y(sb[ep])-(g.m?24:30),'부품 선주문',g.m?14:20,OR,'end')+T(W-3,h-(g.m?30:34),'최근 1년 매출',g.m?14:20,BL,'end');return{s,h,tip:i=>ql(i)+`<br>부품 선주문 ${N0(sb[i])?'공시 없음':f(sb[i]/1e9)+' bil USD'}<br>최근 1년 매출 ${f(rt[i]/1e9)} bil USD`}}});
 return sec('AI를 돌리려면 칩 수만 개가 한 몸처럼 필요',A.old('biz','AI 계산용 칩을 서버째 묶어 파는 회사'))
 +sec(`2023년 초 7 bil USD, 지금은 ${f(S.rev[end(S.rev)]/1e9)}`,A.old('brk'))
 +sec(`빅테크 투자 ${f(cap[e]/cap[qi('4Q22')])}배, 엔비디아는 ${f(dc[e]/dc[qi('4Q22')])}배`,A.key('빅테크 4사 설비투자와 엔비디아 데이터센터 매출, 최근 1년','bil USD',way,'선이 눕기 시작하면 투자가 늘어도 매출은 맞춤칩으로 이동'))
 +sec(`AI칩 중 엔비디아 비중, ${pc(sh(qi('2Q24')))}%에서 ${pc(sh(n))}%로`,box('AI칩 매출 비중, 세 회사 합계 기준','%',mix+`<div class="who" style="grid-template-columns:repeat(auto-fit,minmax(210px,1fr))">${who.map(w=>`<div style="--c:${w[1]};grid-column:auto"><b>${w[0]}</b><i>${w[2]}</i><p>${w[3]}</p><p>${w[4]}</p></div>`).join('')}</div>`))
 +sec('1년 매출보다 많아진 부품 선주문',box('부품 선주문 잔액과 최근 1년 매출','bil USD',pre+'<div class="nt">수요가 꺾여도 사야 하는 약정, 그대로 재고 손실로 전환</div>'))
 +sec('다음 분기 매출 +91%, GPM은 71%대로',A.old('now','4Q26 회사 전망과 증권사 예상'))
 +sec('이익이 주가보다 빨라 PER은 15배',A.old('price','주가·영업이익·PER'))
 +A.why().replace(/(gosp"[^>]*><h2>).*?<\/small>/,'$1매출 YoY, 회사 전체·점선은 예상 <small>(%)</small>')};

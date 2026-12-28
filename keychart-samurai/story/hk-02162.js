/* 키메드 바이오사이언스: 보험 첫해가 지난 뒤에도 캉웨다 판매가 느나, 본업은 언제 흑자인가 */
PG['hk:02162']=A=>{const S=A.S,LN=' class="ln"',sec=(t,b)=>`<div class="sec">${t}</div>`+b,box=(h,u,b)=>`<section><h2>${h}${u?` <small>(${u})</small>`:''}</h2>${b}</section>`,who=L=>`<div class="who">${L.map(w=>`<div style="--c:${w[1]}"><b>${w[0]}</b><i>${w[2]}</i><p>${w[3]}</p><p>${w[4]}</p></div>`).join('')}</div>`;
 const cur=A.cur,sx=(a,b,l,r)=>v=>l+(v-a)/(b-a)*(r-l),mu='mil '+cur,mi=v=>N0(v)?null:v/1e6,mn=v=>(v<0?'−':'')+pc(Math.abs(v)),dash=(x,y,w,h,c,t='')=>`<rect x="${x}" y="${y}" width="${Math.max(0,w)}" height="${Math.max(0,h)}" fill="${c}" fill-opacity=".16" stroke="${c}" stroke-width="2.5" stroke-dasharray="7 5"${t}/>`;
 const HQ=['1H22','2H22','1H23','2H23','1H24','2H24','1H25','2H25','1H26'],yr=q=>2000+ +q.slice(2),C=(q,v)=>A.cy(yr(q),v);
 /* 1. 부문별 매출(막대)과 YoY(꺾은선), 앞 세 반기는 증권사 예상 */
 const FQ=['2H26','1H27','2H27'],P0=[0,0,0,0,0,35.9,169.3,145.5,392.7,457,0,0],T0=[100,.1,327.1,27,54.7,337.5,329.5,72.1,224.4,46,0,0],N0F=[0,0,0,0,0,0,0,0,0,0,800,1000],BQ=[...HQ,...FQ],PV=BQ.map((q,i)=>C(q,P0[i])),TV=BQ.map((q,i)=>C(q,T0[i])),R0=P0.map((v,i)=>v+T0[i]+N0F[i]),NV=BQ.map((q,i)=>C(q,N0F[i])),yo=(V,i)=>i>1&&V[i-2]>1?(V[i]/V[i-2]-1)*100:null;
 const BK=[['약 판매 (캉웨다)',YL],['기술수출·협업',BL]];
 const brk=A.put((W,off)=>{const m=W<500,h=m?390:430,n=12,rm=m?52:104,g=(W-rm-4)/n,x=i=>4+g*(i+.5),b1=m?196:216,z=m?11:16,y=sc(0,Math.max(...NV),m?46:56,b1),yb=h-(m?14:18),yt=b1+(m?64:78),q=v=>Math.sign(v)*Math.sqrt(Math.abs(v)),ys=v=>sc(q(-85),q(1285),yt,yb-(m?16:22))(q(v));let s=R(x(9)-g*.5,0,g*3,h,'#212b35')+T(x(10),m?14:20,m?'궈투증권 예상':'궈투증권 예상, 반기 배분은 계산',m?12:17,YL);
  BQ.forEach((k,i)=>{let u=b1;const f=i>8,w=g*.84;[[YL,PV,0],[BL,TV,1]].forEach(([c,V,j])=>{const v=V[i];if(off.has(BK[j][0])||v<1)return;const H=b1-y(v);u-=H;const t=dt(k+(f?' 예상':'')+row(BK[j][0],pc(v)+' '+mu,c));s+=f?dash(x(i)-w/2+1,u+1,w-2,H-2,c,t):R(x(i)-w/2,u,w,Math.max(1,H-1),c,t);if(H>(m?13:17))s+=T(x(i),u+H/2+z*.36,pc(v),z,f?c:INK)});
   if(i>9){const H=b1-y(NV[i]);u-=H;s+=dash(x(i)-w/2+1,u+1,w-2,H-2,'#ffffff',dt(k+' 예상'+row('매출',pc(NV[i])+' '+mu,'#fff')))}
   if(!off.size&&i!=1)s+=T(x(i),u-(m?5:7),pc(PV[i]+TV[i]+NV[i]),m?11.5:17,'#fff');s+=T(x(i),b1+(m?16:23),k,m?(i%2?0:11.5):15,f?YL:'#fff','middle',700)});
  s+=HL(4,b1,W-rm,b1,'#fff',1.5)+T(6,b1+(m?38:50),'YoY (%)',m?13:18,'#fff','start')+HL(4,ys(0),W-rm,ys(0),'#4a5b69',1.5,'4 5');const E=[];
  [['전체','#fff',R0,4],['약 판매',YL,P0.slice(0,10),7]].forEach(([nm,c,V,a])=>{const P=[];for(let i=a;i<V.length;i++){const v=yo(V,i);if(!N0(v))P.push([i,v])}const seg=(L,d)=>L.length>1?`<path d="M${L.map(p=>x(p[0])+' '+ys(p[1])).join('L')}" fill="none" stroke="${c}" stroke-width="${m?2.8:4}"${d?' stroke-dasharray="6 5"':''}/>`:'';s+=seg(P.filter(p=>p[0]<9),0)+seg(P.filter(p=>p[0]>7),1);
   P.forEach(([i,v],j)=>{s+=`<circle cx="${x(i)}" cy="${ys(v)}" r="${m?3:5}" fill="${i>8?'#0f1419':c}" stroke="${c}" stroke-width="2"${dt(BQ[i]+(i>8?' 예상':'')+row(nm+' YoY',mn(v)+'%',c))}/>`;const up=c==YL||(v>0&&i<8);if(i<11)s+=T(x(i),ys(v)+(up?-(m?7:11):(m?16:23)),mn(v),m?11.5:16,c,'middle',800,LN)});const l=P.at(-1);E.push([ys(l[1]),nm,c,l[1]])});
  s+=T(x(11)+(m?6:12),E[0][0]+(m?4:6),'전체 '+mn(E[0][3]),m?11.5:17,'#fff','start')+T(x(9)+(m?14:26),E[1][0]-(m?7:10),'약 판매',m?11.5:17,YL,'start');
  return{s,h}},BK);
 /* 2. 300mg 한 개 값과 한 달·1년 약값 */
 const D8=(a,mo=1,d=1)=>a+(mo-1)/12+(d-1)/365,e0=2027.1,prc=A.put(W=>{const m=W<500,h=m?300:320,rm=m?92:170,a=2024.6,x=sx(a,2027,m?6:10,W-rm),y=sc(900,1950,m?30:36,h-(m?28:34)),z=m?12.5:19,b=h-(m?24:30);let s=HL(4,b,W-4,b,'#fff',1.5);
  for(const Y of[2025,2026,2027])s+=HL(x(Y),16,x(Y),b,'#33414d',1)+T(x(Y),h-5,Y+'년',m?12:17,'#fff','middle',700);
  const p1=x(D8(2024,9,12)),p2=x(2026),p3=x(2027);s+=PT(`M${p1} ${y(1812)}H${p2}V${y(1039)}H${p3}`,YL,m?4:6)+PT(`M${p2} ${y(1508)}H${p3}`,BL,m?4:6);
  s+=T((p1+p2)/2,y(1812)-(m?8:12),'보험 전 1,812',z,YL)+T((p2+p3)/2,y(1039)-(m?8:12),'보험 뒤 1,039',m?11.5:z,YL)+T((p2+p3)/2,y(1508)-(m?8:12),'1,508',z,BL)+T((p1+p2)/2,y(1812)+(m?18:28),m?'2개 사면 1개 증정':'2개 사면 1개 증정, 실제 1,208 안팎',m?11.5:17,'#fff','middle',700);
  s+=T(p2-(m?6:12),y(1300),m?'26년 1월 43% 인하':'26년 1월 건강보험, 43% 인하',m?11.5:18,YL,'end');
  s+=T(p3+(m?6:12),y(1508)+6,'듀피젠트',m?13:19,BL,'start')+T(p3+(m?6:12),y(1039)+6,'캉웨다',m?13:19,YL,'start');return{s,h}});
 const mon=A.put(W=>{const m=W<500,h=m?282:300,L=[['캉웨다 보험 전',GR,3624,48924],['듀피젠트',BL,3016,40716],['캉웨다 보험 뒤',YL,2078,28053],['환자 부담 30%',GN,623,8416]],l=m?96:190,g=(h-(m?24:30))/4,x=sx(0,48924,0,W-l-(m?98:180)),z=m?12.5:18;let s=T(l,m?14:20,m?'1년 27개 (괄호는 한 달 2개)':'첫 1년 27개 약값, 괄호는 한 달 2개',m?12.5:18,'#fff','start',700);
  L.forEach(([n,c,a,b],i)=>{const y=(m?24:30)+g*i+g*.16,H=g*.68;s+=T(l-8,y+H/2+z*.36,n,z,c,'end')+R(l,y,x(b),H,c,dt(n+row('1년',pc(b)+' CNY',c)+row('한 달',pc(a)+' CNY',c)))+T(l+x(b)+(m?5:10),y+H/2+z*.36,pc(b)+' ('+pc(a)+')',z,c,'start')});return{s,h}});
 /* 3. 키차트: 병원 수와 영업 인력, 같은 날짜 축 */
 const HP=[[2025.24,1100],[2026.24,1500],[2026.5,1600],[2026.75,2200]],PP=[[2025,240],[2025.24,300],[2025.5,370],[2026,407],[2026.24,480],[2026.5,500],[2026.75,550]];
 const key=A.put(W=>{const m=W<500,h=m?372:400,rm=m?12:20,x=sx(2025,2026.75,m?24:46,W-(m?24:46)),z=m?13:20,b1=m?196:216,b=h-(m?24:30),y=sc(0,2200,m?50:62,b1),y2=sc(150,560,b1+(m?62:74),b-(m?8:12)),w=m?34:74,nm=t=>{const Y=Math.floor(t+.01),q=Math.round((t-Y)*4);return q==0?`${Y-2001}.12월`:`${Y-2000}.${q*3}월`};let s=T(6,m?16:22,'캉웨다를 쓰는 병원 (곳)',m?13.5:19,YL,'start');
  HP.forEach(([t,v])=>s+=R(x(t)-w/2,y(v),w,b1-y(v),YL,dt(nm(t)+row('병원',pc(v)+'곳',YL)))+T(x(t),y(v)-(m?6:9),pc(v),z,YL));
  s+=T(x(2025.75),y(1700),m?'26.1 보험 적용':'26년 1월 건강보험 적용',m?12:18,GN)+T(x(2025.75),y(1700)+(m?17:26),m?'26.9 필수의약품':'26년 9월 국가필수의약품',m?12:18,GN);
  s+=HL(4,b1,W-4,b1,'#fff',1.5)+T(6,b1+(m?22:28),'영업 인력 (명)',m?13.5:19,BL,'start')+PT('M'+PP.map(p=>x(p[0])+' '+y2(p[1])).join('L'),BL,m?3.5:5);
  PP.forEach(([t,v],i)=>s+=`<circle cx="${x(t)}" cy="${y2(v)}" r="${m?4:6}" fill="${BL}"${dt(nm(t)+row('영업 인력',v+'명',BL))}/>`+T(x(t),y2(v)+(i%2&&i<6&&m||i==5?(m?18:25):-(m?8:12)),v,m?12.5:19,BL,'middle',800,LN));
  [2025,2025.5,2026,2026.5].forEach(t=>s+=T(x(t),h-5,nm(t),m?11.5:16,'#fff','middle',700));if(!m)s+=T(x(2026.75),h-5,nm(2026.75),16,'#fff','middle',700);
  return{s:s+HL(4,b,W-4,b,'#fff',1.5),h}});
 /* 4. 해가 바뀌며 쌓인 캉웨다 판매, 25년과 26년 */
 const cum=A.put(W=>{const m=W<500,h=m?290:330,rm=m?84:150,x=i=>(m?26:60)+i*(W-rm-(m?26:60))/3,b=h-(m?26:32),y=sc(0,A.cy(2026,850),m?34:42,b),z=m?13:20,L=[['25년',BL,[0,169,202,315],2025],['26년',YL,[0,393,660,850],2026]];let s=HL(4,b,W-4,b,'#fff',1.5);
  ['1월 1일','6월 말','9월 말','12월 말'].forEach((t,i)=>s+=T(x(i),h-6,t,m?12:17,'#fff','middle',700));
  L.forEach(([n,c,V0,Y],j)=>{const V=V0.map(v=>A.cy(Y,v)),k=j?3:4;s+=PT('M'+V.slice(0,k).map((v,i)=>x(i)+' '+y(v)).join('L'),c,m?4:6);if(j)s+=`<path d="M${x(2)} ${y(V[2])}L${x(3)} ${y(V[3])}" stroke="${c}" stroke-width="${m?4:6}" stroke-dasharray="9 7" fill="none"/>`;
   V.forEach((v,i)=>{if(!i)return;const f=j&&i==3;s+=`<circle cx="${x(i)}" cy="${y(v)}" r="${m?5:7}" fill="${f?'#0f1419':c}" stroke="${c}" stroke-width="3"${dt(n+' '+['','1~6월','1~9월','1~12월'][i]+row('캉웨다'+(f?' 회사 목표':''),pc(v)+' '+mu,c))}/>`;if(i<3)s+=T(x(i)-(j?(m?8:14):0),y(v)+(j?-(m?8:12):(m?20:30)),pc(v),z+1,c,j?'end':'middle',800,LN)});
   s+=T(x(3)+(m?9:14),y(V[3])+(m?0:2),n+(j?' 목표':''),m?13:19,c,'start')+T(x(3)+(m?9:14),y(V[3])+(m?17:26),pc(V[3]),m?14:22,c,'start')});
  s+=T(x(2),y(A.cy(2026,430)),'+227%',m?16:26,GN)+HL(x(2),y(A.cy(2026,490)),x(2),y(A.cy(2026,650)),GN,2,'4 4')+HL(x(2),y(A.cy(2026,415)),x(2),y(A.cy(2026,220)),GN,2,'4 4');
  s+=T(x(0)+(m?0:10),m?20:28,m?'7~9월 석 달만 33에서 267로':'7~9월 석 달만 보면 '+pc(A.cy(2025,33))+'에서 '+pc(A.cy(2026,267))+'로 증가 (계산)',m?12.5:19,'#fff','start',700);return{s,h}});
 /* 5. 순이익 나누기: 본업, 지분 매각 이익, 순이익 */
 const NQ=HQ.slice(2),OP=[-20,-437,-393,-225,-122,-478,-144],EQ=[0,0,0,0,0,0,1640],NI=[48,-406,-337,-178,-79,-444,1218],PN=[['본업 영업손익',OR,OP],['우로 지분 매각 이익',GN,EQ],['순이익',BL,NI]];
 const prf=A.put((W,off)=>{const m=W<500,h=m?330:380,n=7,g=(W-6)/8,gl=i=>3+g*i,b=h-(m?22:28),y=sc(C('2H25',-520),C('1H26',1640),m?28:34,b-(m?24:20)),z=m?11.5:18;let s='';
  NQ.forEach((q,i)=>{const L=PN.filter(p=>!off.has(p[0])&&p[2][i]),w=(i==6?2*g*.95/3:g*.92/2);L.forEach(([nm,c,V],j)=>{const v=C(q,V[i]),k=i==6?j:(c==OR?0:1),X=gl(i)+g*.04+k*w,yy1=Math.min(y(v),y(0)),H=Math.abs(y(v)-y(0));s+=R(X,yy1,w-1.5,Math.max(1.5,H),c,dt(q+row(nm,mn(v)+' '+mu,c)));const nr=m&&i<6;s+=T(Math.min(X+w/2,W-(m?18:24)),v<0?(nr&&c!=OR?Math.max(...L.map(p=>y(C(q,p[2][i]))))+26:yy1+H+(nr?13:z+4)):yy1-(m?5:8),mn(v),nr?11.5:z,c,'middle',800,LN)});s+=T(gl(i)+(i==6?g:g/2),h-5,q,m?11.5:17,i==6?YL:'#fff','middle',700)});
  return{s:s+HL(4,y(0),W-4,y(0),'#fff',1.5),h}},PN);
 /* 6. 약과 기술에서 남긴 돈과 쓴 비용 */
 const RD=[164,343,250,347,331,404,360,364,339],AD=[51,83,82,95,90,98,89,93,86],SL=[0,0,0,0,23,88,138,184,218],GP=[97,0,312,5,51,365,465,163,498],CN=[['연구개발비',PU,RD],['관리비',GR,AD],['판매비',OR,SL]];
 const cst=A.put((W,off)=>{const m=W<500,h=m?320:370,rm=m?6:10,n=9,g=(W-rm-4)/n,x=i=>4+g*(i+.5),b=h-(m?22:28),y=sc(0,C('2H25',641),m?30:36,b),z=m?11:16;let s='';
  HQ.forEach((q,i)=>{let u=b;const w=g*.5,X=x(i)-g*.46;CN.forEach(([nm,c,V])=>{const v=C(q,V[i]);if(off.has(nm)||!v)return;const H=b-y(v);u-=H;s+=R(X,u,w,Math.max(1,H-1),c,dt(q+row(nm,pc(v)+' '+mu,c)));if(H>14&&!m)s+=T(X+w/2,u+H/2+5.5,pc(v),15,INK)});const t=C(q,RD[i]+AD[i]+SL[i]);if(!off.size)s+=T(X+w/2,u-(m?5:7),pc(t),m?11.5:17,'#fff');
   const v=C(q,GP[i]);if(!off.has('매출총이익')){s+=R(X+w+1,y(v),g*.4,Math.max(1.5,b-y(v)),YL,dt(q+row('매출총이익',pc(v)+' '+mu,YL)));s+=T(X+w+1+g*.2,y(v)-(m?5:7),pc(v),m?11.5:17,YL,'middle',800,LN)}s+=T(x(i),h-5,q,m?11.5:16,'#fff','middle',700)});
  return{s:s+HL(4,b,W-4,b,'#fff',1.5),h}},[['매출총이익',YL],...CN]);
 const ann=A.put(W=>{const m=W<500,h=m?260:290,Y=[2022,2023,2024,2025,2026,2027,2028],V=[-304,-358,-515,-523,1105,-63,364].map((v,i)=>A.cy(Math.min(Y[i],2026),v)),g=(W-8)/7,x=i=>4+g*(i+.5),b=h-(m?24:30),y=sc(A.cy(2025,-600),A.cy(2026,1105),m?46:58,b-(m?18:26)),z=m?14:22;let s=R(x(4)-g/2,0,g*3,h,'#212b35')+T(x(5),m?15:22,m?'궈타이하이퉁증권 예상':'궈타이하이퉁증권 예상',m?12.5:18,YL);
  V.forEach((v,i)=>{const f=i>3,c=v<0?OR:GN,yy1=Math.min(y(v),y(0)),H=Math.abs(y(v)-y(0)),t=dt(Y[i]+'년'+(f?' 예상':'')+row('순이익',mn(v)+' '+mu,c));s+=f?dash(x(i)-g*.34,yy1,g*.68,H,c,t):R(x(i)-g*.34,yy1,g*.68,H,c,t);s+=T(x(i),v<0?yy1+H+z+2:yy1-(m?6:9),mn(v),z,c)+T(x(i),h-5,Y[i]+'년',m?11.5:17,'#fff','middle',700)});
  s+=T(x(4),y(A.cy(2026,620)),'지분',m?12:18,GN)+T(x(4),y(A.cy(2026,620))+(m?16:24),'매각',m?12:18,GN)+T(x(4),y(A.cy(2026,620))+(m?32:48),'포함',m?12:18,GN);return{s:s+HL(4,y(0),W-4,y(0),'#fff',1.5),h}});
 /* 7. 같은 표적 약, 중국 허가 */
 const now=D8(2026,12,28),TC=[['듀피젠트',BL,2020.5,null,'20년 허가','사노피'],['캉웨다',YL,D8(2024,9,12),null,'24.9 허가','키메드'],['카타이치바트',OR,D8(2026,2),2027.9,'26.2 신청','삼생국건'],['만도치바트',PU,D8(2026,2),2027.9,'26.2 신청','아케소'],['텔리치바트',GN,D8(2026,4),2027.9,'26년 신청','지샹진타이'],['오토키바트',GR,D8(2026,12),2028,'26.12 신청','촨신바이오']];
 const cmp=A.put(W=>{const m=W<500,h=m?300:330,l=m?104:220,x=sx(2024,2028.2,l,W-6),t=6,b=h-(m?22:28),g=(b-t)/TC.length,z=m?12:18;let s='';for(let Y=2024;Y<2029;Y++)s+=HL(x(Y),t,x(Y),b,'#33414d',1)+(Y<2028?T(x(Y+.5),h-5,Y+'년',m?12:17,'#fff','middle',700):'');
  const P=[];TC.forEach(([n,c,a,e,tx,o],i)=>{const y=t+g*i,H=g*.62,yc=y+g*.5;s+=T(4,yc+(m?-1:-2),n,m?13:19,c,'start')+T(4,yc+(m?13:18),o,m?11.5:15,'#fff','start',700);const X=x(Math.max(a,2024));if(!e){s+=R(X,yc-H/2,x(now)-X,H,c,dt(n+' 판매 중<br>'+tx));P.push(T(X+(m?6:12),yc+z*.36,tx+(i==1&&!m?', 아토피·콧속 물혹·비염':', 판매 중'),z,INK,'start'))}else{s+=dash(X,yc-H/2,x(e)-X,H,c,dt(n+' 허가 심사<br>'+tx));P.push(x(e)-X>(m?100:230)?T(X+(m?6:12),yc+z*.36,tx,z,c,'start')+(m?'':T(x(now)+10,yc+z*.36,'심사 중',z,c,'start')):T(X-(m?6:10),yc+z*.36,tx,z,c,'end'))}});
  return{s:s+HL(x(now),t,x(now),b,'#fff',2,'5 4')+P.join(''),h}});
 const mkt=A.put(W=>{const m=W<500,h=m?210:240,D=[['듀피젠트 24년',BL,1841,2024],['캉웨다 24년',YL,36,2024],['캉웨다 25년',YL,315,2025],['캉웨다 26년 목표',YL,850,2026]],l=m?116:210,g=h/4,x=sx(0,A.cy(2024,1841),0,W-l-(m?50:90)),z=m?12.5:19;let s='';D.forEach(([n,c,v0,Y],i)=>{const v=A.cy(Y,v0),y=g*i+g*.16,H=g*.68;s+=T(l-8,y+H/2+z*.36,n,z,c,'end')+(i==3?dash(l,y,x(v),H,c):R(l,y,x(v),H,c,dt(n+row('매출',pc(v)+' '+mu,c))))+T(l+x(v)+(m?6:10),y+H/2+z*.36,pc(v),z+2,c,'start')});return{s,h}});
 /* 8. 다음 약 일정 */
 const TL=[['캉웨다',YL],['소아 아토피',YL,2026.2,2028,'3상 환자 모집 중',0],['청소년 비염',YL,D8(2026,7),2028.2,'3상 26.7 시작',0],['해외: 아스트라제네카',OR],['위암 2차 이상',OR,D8(2026,7,28),2027.5,'3상 성공, 미국 우선심사',0],['위암 1차',OR,D8(2026,2),2029,'3상 26.2 시작',0],['해외: 벨레노스',BL],['CM512 콧속 물혹',BL,D8(2026,8,10),2029,'2상 성공, 3상 준비',0],['해외: 길리어드·레이크프런트',GN],['CM336 자가면역',GN,D8(2026,6,5),2029,'1·2상, 단계마다 기술료',0],['중국: 스야오그룹',PU],['CM326 천식·콧속 물혹',PU,2026,2028,'3상 중',0]];
 const tl=A.put(W=>{const m=W<500,h=m?380:410,l=m?122:220,x=sx(2026,2029,l,W-6),t=4,b=h-(m?22:28),g=(b-t)/TL.length,z=m?11.5:17;let s='';for(let Y=2026;Y<2029;Y++)s+=HL(x(Y),t,x(Y),b,'#33414d',1)+T(x(Y+.5),h-5,Y+'년',m?12.5:17,'#fff','middle',700);const P=[],NL=HL(x(now),t,x(now),b,'#fff',2,'5 4');
  TL.forEach(([n,c,p,q,tx],i)=>{const yc=t+g*(i+.5),H=g*.74;if(p==null){s+=T(4,yc+(m?6:7),n,m?13:19,c,'start');return}s+=T(m?4:12,yc+(m?4:6),n,m?11.5:17,'#fff','start',700)+dash(x(p),yc-H/2,x(q)-x(p),H,c,dt(n+'<br>'+tx));P.push(T(x(p)+(m?6:10),yc+z*.36,tx,z,c,'start',800,LN))});
  return{s:s+NL+P.join(''),h}});
 const mo=S.stock.map((v,i)=>v&&S.cg[i]?v/S.cg[i]*6:null),inv=A.inv({rv:S.prod,inv:S.stock.map((v,i)=>i<qi('2H24')?null:v),mo,a0:qi('2H24'),name:'재고'});
 return sec('아토피·비염 항체 주사, 중국은 직접 판매',A.old('biz','아토피·비염 항체 주사 개발·판매'))
 +sec('1H26 매출 24% 증가, 약 판매는 132% 증가',box('부문별 반기 매출과 YoY',mu,brk))
 +sec('보험 적용 뒤 1년 약값 43% 인하',box('300mg 한 개 값','CNY',prc)+box('첫 1년 약값과 한 달 약값','CNY, 26년 보험가 계산',mon))
 +sec('석 달 새 병원 600곳 증가',A.key('캉웨다를 쓰는 병원과 영업 인력','',key,'26년 9월 말 2,200곳. 10월 청소년 아토피, 12월 결절성 양진 허가'))
 +sec('1~3분기 캉웨다 판매 227% 증가',box('해마다 1월부터 쌓인 캉웨다 매출',mu,cum))
 +sec('1H26 순이익은 지분 매각 이익, 본업은 적자',box('본업 영업손익·지분 매각 이익·순이익',mu,prf)+box('매출총이익과 비용',mu,cst)+box('연간 순이익, 증권사 예상은 28년 흑자',mu,ann))
 +sec('같은 표적 국산 약 5개 넘게 허가 심사',box('같은 표적 약의 중국 허가 일정','',cmp)+box('중국 연 매출',mu,mkt)+who([['듀피젠트',BL,'프랑스 사노피·미국 리제네론, 상장','세계 첫 같은 표적 약. 25년 세계 매출 15.7 bil EUR','27년 1월 천식·폐질환 등 4개 병 보험 추가'],['삼생국건',OR,'중국, 상하이 상장 688336','류머티즘 항체 주사 이싸이푸 판매 회사','1~3분기 매출 1,392 mil CNY, 25% 증가'],['지샹진타이',GN,'중국, 상하이 상장 688443','건선 항체 주사 셀리치맙 판매 회사','아토피·비염·콧속 물혹 약 허가 심사 중'],['아케소',PU,'중국, 홍콩 상장 9926','항암 이중항체로 큰 회사','아토피 약 만도치바트 26년 2월 허가 신청']]))
 +sec('해외 판권 7개, 다음은 위암 약과 6개월 주사',box('다음 약의 임상·허가 일정','',tl)+who([['아스트라제네카',OR,'영국, 상장','위암 항체약(ADC) 세계 권리. 선급 63 mil USD','3차 이상 치료 생존 5개월에서 10개월로 연장'],['벨레노스',BL,'미국, 비상장 (오비메드 투자)','CM512·CM536 중국 밖 권리','키메드가 지분 약 30% 보유'],['길리어드·레이크프런트',GN,'미국·벨기에, 상장','CM336을 가진 우로 메디신스 인수','키메드 지분값 257 mil USD 지급'],['팀버라인·프롤리움',PU,'미국, 비상장','CM313·CM355 중국 밖 권리','25년 상반기 계약금 지급']]))
 +sec('재고는 약 판매보다 느리게 증가',box('약 판매와 재고',mu,inv))
 +sec('허가·계약에 상승, 업종 급락에 하락',A.old('price','주가·영업이익·PSR'))
 +A.why()};

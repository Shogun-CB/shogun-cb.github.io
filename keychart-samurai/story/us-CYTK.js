/* 사이토키네틱스: 기술료를 뺀 약 매출, 분기마다 느는 환자, 캄지오스와 나눈 미국 시장 */
PG['us:CYTK']=A=>{const S=A.S,X=A.o.hx,LN=' class="ln"',sec=(t,b)=>`<div class="sec">${t}</div>`+b,box=(h,u,b)=>`<section><h2>${h}${u?` <small>(${u})</small>`:''}</h2>${b}</section>`,nt=t=>`<div class="nt">${t}</div>`,who=L=>`<div class="who">${L.map(w=>`<div style="--c:${w[1]}"><b>${w[0]}</b><i>${w[2]}</i><p>${w[3]}</p><p>${w[4]}</p></div>`).join('')}</div>`;
 const mi=v=>N0(v)?0:v/1e6,cm=v=>String(Math.round(v)).replace(/\B(?=(\d{3})+$)/g,','),dash=(x,y,w,h,c,t='')=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${c}" fill-opacity=".18" stroke="${c}" stroke-width="2.5" stroke-dasharray="7 5"${t}/>`,dot=(x,y,r,c,o)=>`<circle cx="${x}" cy="${y}" r="${r}" fill="${o?'#0f1419':c}" stroke="${c}" stroke-width="2.5"/>`,nf=v=>v<10?f(v):pc(v);
 /* 매출: 위 1년 매출 YoY, 아래 분기 매출을 약과 기술료로 */
 const b0=qi('1Q25'),PN=[['마이코르조 미국',YL],['마이코르조 유럽',GN],['협업 정산',GR],['기술료·마일스톤',PU]];
 const rv=A.put((W,off)=>{const m=W<500,h=m?392:470,g=(W-8)/12,x=i=>4+g*(i+.5),z=m?11.5:16.5,ty=m?48:56,t1=m?116:132,t=m?166:188,b=h-(m?24:30),y=sc(0,125,t,b),yy=sc(96,377,ty,t1);let s='';
  s+=T(4,m?14:18,'연간 매출 YoY',m?13:18,'#fff','start');
  const Y=[[1.5,377,'2025년'],[5.5,96,'2026년 예상'],[9.5,161,'2027년 예상']];
  s+=HL(x(Y[0][0]),yy(377),x(Y[1][0]),yy(96),'#fff',m?3:4)+HL(x(Y[1][0]),yy(96),x(Y[2][0]),yy(161),BL,m?3:4,'7 5');
  Y.forEach(([p,v,n],i)=>{const c=i?BL:'#fff';s+=dot(x(p),yy(v),m?4:6,c,i)+T(x(p)-(i?0:(m?6:8)),yy(v)-(m?10:14),v+'%',m?17:24,c,i?'middle':'start')+T(x(p)+(i?0:(m?60:86)),i?yy(v)+(m?19:27):yy(v)-(m?10:14),n,m?12:16.5,c,i?'middle':'start')});
  s+=T(4,t-(m?22:26),'분기 매출',m?13:18,'#fff','start');
  for(let i=1;i<3;i++)s+=HL(4+g*4*i,ty-10,4+g*4*i,b,'#33414d',1.5,'4 5');
  for(let i=0;i<7;i++){const q=ql(b0+i),V=[X.us[q]||0,X.eu[q]||0,mi(S.col[b0+i]),mi(S.lic[b0+i])],w=g*.8;let u=b;V.forEach((v,j)=>{if(!v||off.has(PN[j][0]))return;const H=b-y(v);u-=H;s+=R(x(i)-w/2,u,w,Math.max(1,H-1),PN[j][1],dt(q+row(PN[j][0],nf(v)+' mil USD',PN[j][1])));if(H>(m?17:20))s+=T(x(i),u+H/2+(m?4:6),nf(v),z,INK)});
   if(!off.size)s+=T(x(i),u-(m?5:8),nf(V.reduce((p,v)=>p+v,0)),m?12.5:18,'#fff')}
  [[7,70.5],[8,75.9],[9,125],[10,125],[11,125]].forEach(([i,v])=>{const e=i>8,w=g*.8;s+=dash(x(i)-w/2,y(v),w,b-y(v),BL,dt(ql(b0+i)+row(e?'남은 석 분기 평균(계산)':'증권사 예상',nf(v)+' mil USD',BL)))+T(x(i),y(v)-(m?5:8),nf(v),m?12.5:18,BL)});
  for(let i=0;i<12;i++)if(!m||i%2==0)s+=T(x(i),h-6,ql(b0+i),m?11:15,i>6?BL:'#fff','middle',700);
  return{s:s+HL(4,b,W-4,b,'#fff',1.5),h}},[...PN,['증권사 예상',BL]]);
 /* 키차트: 신규 처방 점유율, 환자, 처방 의사 */
 const Q4=['1Q26','2Q26','3Q26','4Q26'],SH=[30,40,45,50],PT0=[400,1500,2800],DC=[275,700,1100];
 const key=A.put(W=>{const m=W<500,h=m?470:548,l=m?4:210,g=(W-l-4)/4,x=i=>l+g*(i+.5),z=m?14:21,w=g*(m?.72:.6),b1=m?104:112,p0=m?150:142,b2=m?316:366,d0=m?362:398,b3=h-(m?24:32),ys=sc(30,50,m?50:44,b1-8),yp=sc(0,4000,p0+24,b2),yd=sc(0,1100,d0+22,b3);let s='';
  const L=(y,a,b,c)=>m?T(4,y-(c==OR?0:0),a+(b?', '+b:''),13,c,'start'):T(4,y+22,a,19,c,'start')+(b?T(4,y+46,b,16,'#fff','start'):'');
  s+=L(m?14:24,'신규 처방 점유율','분기 말, %',OR)+L(m?p0-4:p0+30,'약을 받은 환자','미국 누적, 명',YL)+L(m?d0-6:d0+10,'처방한 의사','미국 누적, 명',GN);
  s+=PT('M'+[0,1,2].map(i=>x(i)+' '+ys(SH[i])).join('L'),OR,m?3.5:5)+HL(x(2),ys(45),x(3),ys(50),OR,m?3:4,'7 5');
  SH.forEach((v,i)=>s+=dot(x(i),ys(v),m?4:6,OR,i==3)+T(x(i),ys(v)-(m?9:13),v+'%'+(i==3?(m?' 목표':' 초과 목표'):''),i==3?z-(m?2:3):z,OR));
  PT0.forEach((v,i)=>{const p=i?PT0[i-1]:0,H=yp(p)-yp(v);if(p)s+=R(x(i)-w/2,yp(p),w,b2-yp(p),'#8f7410')+(b2-yp(p)>30?T(x(i),(yp(p)+b2)/2+6,cm(p),z-3,'#fff'):'');
   s+=R(x(i)-w/2,yp(v),w,H,YL,dt(Q4[i]+row('새 환자','+'+cm(v-p)+'명',YL)+row('누적',cm(v)+'명')))+(H>22?T(x(i),yp(v)+H/2+(m?5:7),'+'+cm(v-p),m?14:20,INK):'')+T(x(i),yp(v)-(m?6:9),cm(v)+(i==2?'+':''),m?16:24,'#fff')});
  s+=dash(x(3)-w/2,yp(4000),w,b2-yp(4000),BL,dt('4Q26<br>12월 8일 회사 발언 3,000~4,000명'))+HL(x(3)-w/2,yp(3000),x(3)+w/2,yp(3000),BL,2.5,'5 4')+T(x(3),yp(4000)-(m?6:9),m?'3,000~4,000':'3,000~4,000',m?13:21,BL)+T(x(3),yp(1500),'회사',m?13:18,BL)+T(x(3),yp(1500)+(m?17:24),'연말 전망',m?13:18,BL);
  DC.forEach((v,i)=>s+=R(x(i)-w/2,yd(v),w,b3-yd(v),GN,dt(Q4[i]+row('처방 의사',cm(v)+'명',GN)))+T(x(i),yd(v)-(m?6:8),cm(v),z,GN));
  s+=T(x(3),b3-(m?22:34),'2월 발표',m?13:18,GN);
  Q4.forEach((q,i)=>s+=T(x(i),h-6,q,m?13:18,i==3?BL:'#fff','middle',700));
  return{s:s+HL(l,b2,W-4,b2,'#6b7a87',1.5)+HL(l,b3,W-4,b3,'#fff',1.5),h}});
 /* 미국 시장: 캄지오스 + 마이코르조, 아래는 YoY */
 const c0=qi('4Q23'),CM=X.cam,MQ=CM.map((_,i)=>X.us[ql(c0+i)]||0),TT=CM.map((v,i)=>v+MQ[i]);
 const mk=A.put((W,off)=>{const m=W<500,h=m?400:470,rm=m?70:150,g=(W-rm-4)/12,x=i=>4+g*(i+.5),w=g*.82,t=26,b1=m?210:236,xb=b1+(m?17:23),t2=xb+(m?34:36),b=h-(m?18:22),y=sc(0,345,t,b1),yy=sc(20,150,t2,b),z=m?11:16.5;let s='';
  CM.forEach((v,i)=>{const q=ql(c0+i),k=MQ[i];if(!off.has('캄지오스'))s+=R(x(i)-w/2,y(v),w,b1-y(v),BL,dt(q+row('캄지오스',v+' mil USD',BL)))+T(x(i),y(v)+(m?15:20),v,z,INK);
   if(k&&!off.has('마이코르조')){const B=off.has('캄지오스')?0:v;s+=R(x(i)-w/2,y(B+k),w,y(B)-y(B+k),YL,dt(q+row('마이코르조',nf(k)+' mil USD',YL)));if(y(B)-y(B+k)>13)s+=T(x(i),(y(B)+y(B+k))/2+(m?4:6),pc(k),z,INK);if(!off.size)s+=T(x(i),y(B+k)-(m?5:8),pc(v+k),m?12:18,'#fff')}
   if(!m||i%2)s+=T(x(i),xb,q,m?10.5:15,'#fff','middle',700)});
  s+=T(x(11)+w/2+(m?5:10),y(CM[11]/2),'캄지오스',m?12.5:18,BL,'start')+T(x(11)+w/2+(m?5:10),y(CM[11]+21)+(m?0:4),'마이코르조',m?12.5:18,YL,'start');
  s+=T(4,t2-(m?10:8),'YoY (%)',m?13:18,'#fff','start');
  const yo=(V,i)=>(V[i]/V[i-4]-1)*100,P=[4,5,6,7,8,9,10,11];
  s+=PT('M'+P.map(i=>x(i)+' '+yy(yo(CM,i))).join('L'),BL,m?2.8:4)+PT('M'+P.slice(4).map(i=>x(i)+' '+yy(yo(TT,i))).join('L'),'#fff',m?2.8:4);
  P.forEach(i=>{const v=yo(CM,i),u=yo(TT,i);s+=dot(x(i),yy(v),m?2.5:4,BL);if(i<9)s+=T(x(i),yy(v)+(i==5||i==8?(m?15:21):-(m?8:12)),pc(v)+'%',z,BL,'middle',800,LN);if(i>8){s+=dot(x(i),yy(u),m?2.5:4,'#fff');if(i<11)s+=T(x(i),yy(u)-(m?8:12),pc(u)+'%',z,'#fff','middle',800,LN)+T(x(i),yy(v)+(m?15:21),pc(v)+'%',z,BL,'middle',800,LN)}});
  s+=T(x(11)+(m?8:12),yy(yo(TT,11))+(m?-2:3),(m?'합계 ':'두 약 합계 ')+pc(yo(TT,11))+'%',m?11.5:17,'#fff','start')+T(x(11)+(m?8:12),yy(yo(CM,11))+(m?5:9),'캄지오스 '+pc(yo(CM,11))+'%',m?10.5:17,BL,'start');
  return{s:s+HL(4,b1,W-rm,b1,'#fff',1.5),h}},[['캄지오스',BL],['마이코르조',YL]]);
 /* 지역·적응증별 날짜 줄 */
 const D=(a,mo=1,d=1)=>a+(mo-1)/12+(d-1)/365,now=D(2026,12,27),RD='#FF6B5B',RW=[
  ['미국 폐쇄성','대상 환자 12만 명',YL,D(2025,12,19),[[D(2025,12,19),'25.12 허가'],[D(2026,11,16),'26.11 라벨 추가']]],
  ['미국 비폐쇄성','증상 환자 12만 명 이상',OR,null,[[D(2026,5,5),'26.05 3상 성공'],[D(2027,9),'27년 하반기 허가 기대']]],
  ['유럽','성숙기 매출의 약 15%',GN,D(2026,2,15),[[D(2026,2,15),'26.02 허가'],[D(2026,6,15),'26.06 독일'],[D(2027,4),'27년 8~10개국 추가']]],
  ['중국','사노피가 판매',BL,D(2025,12,17),[[D(2025,12,17),'25.12 허가']]],
  ['약 50개국','메디슨이 판매',PU,D(2026,12,8),[[D(2026,12,8),'26.12 계약, 선급금 100 mil USD']]],
  ['엣지와이즈','경쟁 후보약',RD,null,[[D(2026,12),'3상 준비, 시판까지 4~5년']]]];
 const tl=A.put(W=>{const m=W<500,h=m?440:470,l=m?6:206,a=2025.75,e=2028,x=v=>l+(v-a)/(e-a)*(W-l-6),t=m?24:30,b=h-(m?22:28),g=(b-t)/6,H=m?12:16;let s='';
  for(let Y=2026;Y<2028;Y++)s+=HL(x(Y),t,x(Y),b,'#33414d',1.5);
  [[2025.875,"25년"],[2026.5,'2026년'],[2027.5,'2027년']].forEach(([v,n])=>s+=T(x(v),h-5,n,m?12:16.5,'#fff','middle',700));
  RW.forEach(([n,d,c,st,M],i)=>{const y=t+g*i+(m?g*.5:g*.7);if(m)s+=T(l,y-11,n,13,c,'start',800,LN)+T(W-6,y-11,d,12,'#fff','end',700,LN);else s+=T(4,y-10,n,19.5,c,'start')+T(4,y+13,d,16,'#fff','start');
   if(st){s+=R(x(st),y-H/2,x(now)-x(st),H,c)+dash(x(now),y-H/2,x(e)-x(now),H,c)}else{const f0=i==1?D(2027,9):null;if(f0)s+=HL(x(M[0][0]),y,x(f0),y,c,3,'3 5')+dash(x(f0),y-H/2,x(e)-x(f0),H,c);else s+=HL(x(now),y,x(e),y,c,3,'3 5')}
   M.forEach(([v,tx],j)=>{const fu=v>now||i==5,rt=i==0&&j==1||i==4||i==5;s+=dot(x(v),y,m?6:9,c,fu);const en=i==1&&j==1;s+=T(rt?x(now)-(m?6:8):en?W-6:x(v)+(m?-4:-6),y+(m?21:-15),tx,m?11.5:16.5,'#fff',rt||en?'end':'start',800,LN)})});
  return{s:s+HL(x(now),t-4,x(now),b,'#fff',2,'3 4')+T(x(now),m?14:18,'26.12.27',m?12:16,'#fff'),h}});
 /* 현금과 분기 소진 */
 const m0=qi('2Q24'),cs=A.put(W=>{const m=W<500,h=m?330:356,n=10,g=(W-8)/n,x=i=>4+g*(i+.5),w=g*.8,z=m?11:17,t=m?40:46,b1=m?178:192,t2=b1+(m?46:54),b=h-(m?22:28),y=sc(0,1704,t,b1),y2=sc(0,160,t2+(m?14:18),b);let s=T(4,m?14:18,'분기 말 현금·투자자산',m?13:18,BL,'start')+T(4,b1+(m?24:30),'분기 영업활동으로 쓴 돈',m?13:18,OR,'start');
  X.cash.forEach((v,i)=>{const q=ql(m0+i),k=X.ocf[i];s+=R(x(i)-w/2,y(v),w,b1-y(v),BL,dt(q+row('현금·투자자산',cm(v)+' mil USD',BL)))+T(x(i),y(v)-(m?5:8),m?v:cm(v),z,BL)+R(x(i)-w/2,y2(k),w,b-y2(k),OR,dt(q+row('쓴 돈',pc(k)+' mil USD',OR)))+T(x(i),y2(k)-(m?5:7),pc(k),z,OR)+(m&&i%2==0?'':T(x(i),h-5,q,m?11:15.5,'#fff','middle',700))});
  return{s:s+HL(4,b1,W-4,b1,'#6b7a87',1.5)+HL(4,b,W-4,b,'#fff',1.5),h}});
 return sec('첫 약을 직접 팔기 시작한 심장약 회사',A.old('biz','심장벽이 두꺼워지는 병의 알약'))
 +sec('2025년은 기술료, 2026년부터는 약 매출',box('연간 매출 YoY와 분기 매출 구성','mil USD',rv+nt('기술료는 바이엘 등에서 받은 일회성 돈. 2027년 예상 450 mil USD에서 1Q27을 뺀 나머지를 석 분기로 나누면 125씩 필요. 메디슨 선급금 100의 매출 반영 시점은 미공개')))
 +sec('새 환자는 분기 400, 1,100, 1,300명',A.key('마이코르조 신규 처방 점유율, 환자, 처방 의사','',key,'최근 두 번 콜, 질문 29개 중 13개가 환자·처방'))
 +sec('캄지오스는 주춤, 두 약 합계는 44% 증가',box('비후성 심근병증 약 분기 매출, 미국','mil USD',mk+nt('비엠에스는 3Q26 캄지오스 감소를 통상적인 재고 축소로 설명. 3Q26에 늘어난 계열 환자의 약 70%는 이런 약을 처음 쓰는 의사에게서 나옴'))+who([['비엠에스',BL,'캄지오스, 2022년 나온 첫 번째 약','미국 대형 제약사. 마이코르조처럼 심장 근육 수축을 줄이는 알약','26년 9월 소아까지 허가. 비폐쇄성 3상은 실패'],['엣지와이즈',RD,'개발 중인 알약 EDG-7500','미국 바이오 회사. 심초음파 없이 용량을 올리는 3상 준비','마이코르조는 심부전 위험 때문에 정기 심초음파 필수'],['베타차단제',GR,'메토프롤롤, 수십 년 쓴 값싼 약','심박수를 낮추는 약. 보험사가 먼저 써 보도록 요구','마이코르조가 비교 임상에서 우월, 26년 11월 라벨에 추가'],['사노피·바이엘·메디슨',PU,'해외 판매를 맡은 회사들','중국은 사노피, 일본은 바이엘, 약 50개국은 메디슨','메디슨 몫은 순매출의 30%대 초반을 로열티로 받음']]))
 +sec('2027년 하반기, 비폐쇄성 허가가 다음 단계',box('지역·적응증별 허가와 출시','',tl+nt('비폐쇄성 FDA 신청은 4Q26 예정, 12월 18일까지 신청 발표 없음. 3상에서 심부전 부작용은 12명, 가짜 약은 3명')))
 +sec('4Q26, 점유율 50%와 비용 증가 확인',A.old('now','4Q26'))
 +sec('현금 1.6 bil USD, 분기 소진 124~160 mil',box('현금·투자자산과 분기 소진액','mil USD',cs+nt('26년 5월 유상증자로 760 mil USD 조달. 회사는 2~2년 반 안에 현금흐름 흑자 가능하다고 11월에 언급'))+A.old('price','주가·영업이익·PSR'))
 +A.why()};

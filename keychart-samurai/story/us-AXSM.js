/* 액섬: 오벨리티 신규 처방이 초조 적응증과 영업인력 증원으로 다시 빨라지나 */
PG['us:AXSM']=A=>{const S=A.S,X=A.o.hx,LN=' class="ln"',sec=(t,b)=>`<div class="sec">${t}</div>`+b,box=(h,u,b)=>`<section><h2>${h}${u?` <small>(${u})</small>`:''}</h2>${b}</section>`,who=L=>`<div class="who">${L.map(w=>`<div style="--c:${w[1]}"><b>${w[0]}</b><i>${w[2]}</i><p>${w[3]}</p><p>${w[4]}</p></div>`).join('')}</div>`;
 const mi=v=>N0(v)?0:v/1e6,cm=v=>Math.round(v).toLocaleString('en-US'),VI='#B99AF0',dash=(x,y,w,h,c,t='')=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${c}" fill-opacity=".2" stroke="${c}" stroke-width="2.5" stroke-dasharray="7 5"${t}/>`;
 const PR=[['오벨리티',YL,'auv'],['수노시',BL,'sun'],['심브라보',GN,'sym'],['로열티·기술료',GR,'royx']],EX=[275.9,291.6];
 /* 제품별 쌓은 막대, 위에 YoY 선, 아래에 연간 YoY 띠 */
 const b0=qi('2Q24'),bk=A.put((W,off)=>{const m=W<500,h=m?365:398,n=12,rm=m?34:84,g=(W-rm-4)/n,x=i=>4+g*(i+.5),yt=m?30:36,yb=m?78:88,ys=sc(38,90,yt,yb),t=m?118:132,b=h-(m?66:78),y=sc(0,300,t,b),z=m?11:16;let s='';
  const V=[...Array(10)].map((_,i)=>mi(S.rev[b0+i])),TV=[...V,...EX],YY=TV.map((v,i)=>{const p=i<4?mi(S.rev[b0+i-4]):TV[i-4];return(v/p-1)*100});
  s+=T(x(11)+(m?8:14),ys(YY[11])+(m?4:6),'YoY',m?12:18,OR,'start')+PT('M'+YY.slice(0,10).map((v,i)=>x(i)+' '+ys(v)).join('L'),'#fff',m?2.6:4)+HL(x(9),ys(YY[9]),x(10),ys(YY[10]),OR,m?2.6:4,'6 5')+HL(x(10),ys(YY[10]),x(11),ys(YY[11]),OR,m?2.6:4,'6 5');
  YY.forEach((v,i)=>{const c=i>9?OR:'#fff';s+=`<circle cx="${x(i)}" cy="${ys(v)}" r="${m?3:5}" fill="${c}"${dt(ql(b0+i)+row(i>9?'예상 YoY':'YoY',pc(v)+'%',c))}/>`+T(x(i),ys(v)-(m?7:10),pc(v)+(m?'':'%'),m?11.5:17,c)});
  TV.forEach((v,i)=>{const w=g*.8;if(i>9){s+=dash(x(i)-w/2,y(v),w,b-y(v),OR,dt(ql(b0+i)+row('증권사 예상',pc(v)+' mil USD',OR)))+T(x(i),y(v)-(m?5:8),pc(v),m?11.5:17,OR)+T(x(i),(y(v)+b)/2,'예상',m?11.5:17,OR)}
   else{let u=b;PR.forEach(([nm,c,k])=>{const q=mi(S[k][b0+i]);if(off.has(nm)||!q)return;const H=b-y(q);u-=H;s+=R(x(i)-w/2,u,w,Math.max(1,H-1),c,dt(ql(b0+i)+row(nm,(q<10?f(q):pc(q))+' mil USD',c)));if(H>=(m?11:15))s+=T(x(i),u+H/2+(m?4:5.5),pc(q),z,INK)});if(!off.size)s+=T(x(i),u-(m?5:8),pc(v),m?11.5:17,'#fff')}
   if(!m||i%2==0)s+=T(x(i),b+(m?15:21),ql(b0+i),m?10.5:15,i>9?OR:'#fff','middle',700)});
  [[3,6,'2025','+66%','#fff'],[7,10,m?'2026 예상':'2026 예상','+48%',OR],[11,11,'2027 예상','+49%',OR]].forEach(([a,e,p,q,c])=>{const l=x(a)-g*.42,r=e==11?W-2:x(e)+g*.42,k=b+(m?24:32),H=h-k-2;s+=R(l,k,r-l,H,c==OR?'#3a2a1c':'#26313c')+T((l+r)/2,k+(m?15:H/2+6),m?p:p+' '+q,m?11.5:e==11?17:19,c)+(m?T((l+r)/2,k+32,q,14,c):'')});
  return{s:s+HL(4,b,W-rm,b,'#fff',1.5),h}},PR);
 /* 키차트: 위 주당 신규 처방, 아래 분기 총 처방 */
 const k0=qi('1Q24'),NB=[...S.nbw.slice(k0,k0+11),...X.nbx],TX=S.trx.slice(k0,k0+11),YX=S.trxy.slice(k0,k0+11);
 const key=A.put(W=>{const m=W<500,h=m?380:405,n=13,g=(W-6)/n,x=i=>3+g*(i+.5),w=g*.82,z=m?11.5:18,t=m?42:52,b1=m?146:160,y=sc(0,3980,t,b1),t2=b1+(m?64:74),b2=t2+(m?76:78),y2=sc(0,302,t2,b2),t3=b2+(m?46:50),b3=h-4,L=i=>i<11?ql(k0+i):i==11?'10월':'11월말';let s='';
  s+=T(3,m?14:18,m?'한 주 신규 처방 (백 건)':'한 주 신규 처방 (건)',m?13.5:19,YL,'start');
  NB.forEach((v,i)=>{const c=i>9?OR:YL;s+=R(x(i)-w/2,y(v),w,b1-y(v),c,dt((i<11?ql(k0+i):i==11?'26년 10월':'26년 11월 마지막 주')+row('한 주 신규 처방','약 '+cm(v)+'건',c)))+T(x(i),y(v)-(m?6:9),m?pc(v/100):cm(v),i>9?z+(m?1:2):z,c);if(!m||i%2==0||i==11)s+=T(x(i),b1+(m?15:21),m&&i==12?'11월':L(i),m?10.5:15,i>10?OR:'#fff','middle',700)});
  s+=HL(3,b1,W-3,b1,'#fff',1.5)+T(3,t2-(m?24:22),'분기 총 처방 (만 건)',m?13.5:19,BL,'start');
  TX.forEach((v,i)=>{const c=i==10?OR:BL;s+=R(x(i)-w/2,y2(v),w,b2-y2(v),c,dt(ql(k0+i)+row('총 처방',f(v/10)+'만 건',c)+row('YoY',pc(YX[i])+'%','#fff')))+T(x(i),y2(v)-(m?6:9),v<100?f(v/10):pc(v/10),z,c)});
  s+=HL(3,b2,W-3,b2,'#fff',1.5);
  const y3=sc(30,210,t3-(m?18:22),b3-(m?6:8));s+=PT('M'+YX.map((v,i)=>x(i)+' '+y3(v)).join('L'),VI,m?2.8:4);
  YX.forEach((v,i)=>s+=`<circle cx="${x(i)}" cy="${y3(v)}" r="${m?3:5}" fill="${VI}"/>`+(i<3?T(x(i)+(m?6:10),y3(v)-(m?3:5),pc(v)+(m&&i==2?'':'%'),m?11.5:17,VI,'start',800,LN):T(x(i),y3(v)-(m?7:11),pc(v)+(m?'':'%'),m?11.5:17,VI)));
  return{s:s+T(x(10)+(m?8:14),y3(40)+(m?4:6),m?'YoY %':'총 처방 YoY',m?12:17,VI,'start'),h}});
 /* YoY 기여 */
 const d0=qi('1Q25'),dec=A.put((W,off)=>{const m=W<500,h=m?340:390,n=9,rm=4,g=(W-rm-4)/n,x=i=>4+g*(i+.5),w=g*.76,t=m?30:38,b=h-(m?22:28),y=sc(0,74,t,b),z=m?12:18;let s='';
  for(let i=0;i<7;i++){const p=mi(S.rev[d0+i-4]);let u=b,sum=0;PR.forEach(([nm,c,k])=>{const v=(mi(S[k][d0+i])-mi(S[k][d0+i-4]))/p*100;sum+=v;if(off.has(nm)||v<.05)return;const H=b-y(v);u-=H;s+=R(x(i)-w/2,u,w,Math.max(1,H-1),c,dt(ql(d0+i)+row(nm,'+'+pc(v)+'%p',c)));if(H>=(m?12:16))s+=T(x(i),u+H/2+(m?4.5:6),'+'+pc(v),z,INK)});if(!off.size)s+=T(x(i),u-(m?7:11),pc((mi(S.rev[d0+i])/p-1)*100)+'%',m?14:21,'#fff');s+=T(x(i),h-4,ql(d0+i),m?11:15,'#fff','middle',700)}
  [[7,40.8],[8,52.5]].forEach(([i,v])=>s+=dash(x(i)-w/2,y(v),w,b-y(v),OR,dt(ql(d0+i)+row('예상 YoY',pc(v)+'%',OR)))+T(x(i),y(v)-(m?7:11),pc(v)+'%',m?14:21,OR)+T(x(i),(y(v)+b)/2,'예상',m?12:18,OR)+T(x(i),h-4,ql(d0+i),m?11:15,OR,'middle',700));
  return{s:s+HL(4,b,W-4,b,'#fff',1.5),h}},PR);
 /* 65세 이상 한 달 신규 처방, 달력 */
 const old=A.put(W=>{const m=W<500,h=m?290:340,n=22,g=(W-8)/n,x=i=>4+g*(i+.5),t=m?50:58,b=h-(m?26:32),y=sc(0,3700,t,b),z=m?14:21;let s='';
  s+=dash(x(0)-g*.45,y(1000),g*15.9,b-y(1000),GN,dt('25년 1월~26년 4월'+row('한 달 신규 처방','약 1,000건',GN)))+T(x(7.5),y(1000)-(m?9:13),m?'승인 전 16개월, 월 약 1,000건 유지':'승인 전 16개월, 매달 약 1,000건으로 제자리',m?13.5:20,GN);
  [[20,3600],[21,3700]].forEach(([i,v],j)=>s+=R(x(i)-g*.42,y(v),g*.84,b-y(v),j?OR:YL,dt((j?'26년 10월':'26년 9월')+row('한 달 신규 처방','약 '+cm(v)+'건',YL)))+T(j?x(i)+g*.42:x(i)-g*.42-6,j?y(v)-(m?7:10):y(v)+(m?14:20),cm(v),z,j?OR:YL,'end'));
  s+=HL(x(15.5),t+(m?8:4),x(15.5),b,'#fff',2,'4 4')+T(x(15.5)-6,t+(m?20:22),'4.30 승인',m?12.5:18,'#fff','end')+HL(x(17),t+(m?40:44),x(17),b,VI,2,'4 4')+T(x(17)+6,t+(m?70:76),m?'6월':'6월 출시',m?12.5:18,VI,'start')+(m?T(x(17)+6,t+86,'출시',12.5,VI,'start'):'');
  [[0,'25.01'],[5,'25.06'],[11,'25.12'],[15,'26.04'],[21,m?'26.10':'26.10']].forEach(([i,l])=>s+=T(i==21?W-4:i?x(i):4,h-6,l,m?11.5:15,'#fff',i==21?'end':i?'middle':'start',700));
  return{s:s+HL(4,b,W-4,b,'#fff',1.5),h}});
 /* 영업인력과 새 처방 의사 */
 const w0=qi('2Q24'),RP=[[0,260],[3,300],[8,630],[10,650]],wr=A.put(W=>{const m=W<500,h=m?310:360,n=11,g=(W-8)/n,x=i=>4+g*(i+.5),w=g*.8,b=h-(m?22:28),t=m?112:132,y=sc(0,8200,t,b),ya=sc(260,650,m?34:42,m?72:84),z=m?11.5:18;let s=T(4,m?14:18,'오벨리티 영업인력 (명)',m?13.5:19,VI,'start');
  s+=PT(`M${x(0)} ${ya(260)}L${x(2.5)} ${ya(260)}L${x(2.5)} ${ya(300)}L${x(7.4)} ${ya(300)}L${x(7.4)} ${ya(630)}L${x(9.5)} ${ya(630)}L${x(9.5)} ${ya(650)}L${x(10)+w/2} ${ya(650)}`,VI,m?3:4.5)+T(x(0),ya(260)-(m?7:10),'260',m?13:20,VI)+T(x(4),ya(300)-(m?7:10),'300',m?13:20,VI)+T(x(8.3),ya(630)-(m?6:9),'630',m?13:20,VI)+T(x(10)+w/2,ya(650)-(m?6:9),'650+',m?13:20,VI,'end');
  s+=T(4,t-(m?16:22),'분기 새 처방 의사 (명)',m?13.5:19,BL,'start');
  X.wr.forEach((v,i)=>{const c=i==9?OR:BL;s+=N0(v)?'':R(x(i)-w/2,y(v),w,b-y(v),c,dt(ql(w0+i)+row('새 처방 의사',cm(v)+'명',c)))+T(x(i),y(v)+(m?15:24),m?f(v/1e3)+'천':cm(v),z,INK);s+=T(x(i),h-4,ql(w0+i),m?10.5:15,'#fff','middle',700)});
  s+=T(x(10),h-4,'4Q26',m?10.5:15,'#fff','middle',700)+(m?'':T(x(4),b-10,'미공개',16,'#fff'));
  return{s:s+HL(4,b,W-4,b,'#fff',1.5),h}});
 /* 오벨리티 매출 YoY 와 처방 YoY, 할인율 단계 */
 const g0=qi('3Q24'),GT=[[1,'약 50'],[1,'약 50'],[3,'50대 중반'],[3,'50대 중반'],[0,'40대 후반'],[0,'40대 후반'],[2,'50대 초중반'],[1,'약 50'],[-1,'40대 중후반']];
 const gtn=A.put(W=>{const m=W<500,h=m?372:410,n=9,rm=m?58:128,g=(W-rm-4)/n,x=i=>4+g*(i+.5),t=m?26:32,b=m?196:214,y=sc(30,115,t,b),z=m?11.5:18;let s='';
  const a=[...Array(9)].map((_,i)=>(S.auv[g0+i]/S.auv[g0+i-4]-1)*100),c=S.trxy.slice(g0,g0+9);
  [[a,YL,'매출'],[c,BL,'처방']].forEach(([V,cl,nm],j)=>{s+=PT('M'+V.map((v,i)=>x(i)+' '+y(v)).join('L'),cl,m?3:4.5);V.forEach((v,i)=>{s+=`<circle cx="${x(i)}" cy="${y(v)}" r="${m?3.5:5.5}" fill="${cl}"${dt(ql(g0+i)+row('오벨리티 '+nm+' YoY',pc(v)+'%',cl))}/>`;if(i<8)s+=T(x(i),y(v)+((j?1:-1)*(m?j?17:8:j?25:12)),pc(v)+(m?'':'%'),z,cl)});s+=T(x(8)+(m?8:14),y(V[8])+(j?m?10:12:m?-4:0),nm+' '+pc(V[8])+'%',m?12.5:20,cl,'start')});
  const q=b+(m?46:52),e=h-(m?26:34),yy=sc(-1,3,q+(m?20:22),e-(m?22:16));s+=T(4,q-(m?10:14),'오벨리티 할인율 (정가 대비 %)',m?13:19,VI,'start');
  s+=PT('M'+GT.map((v,i)=>x(i)+' '+yy(v[0])).join('L'),VI,m?3:4.5);GT.forEach(([v,l],i)=>{s+=`<circle cx="${x(i)}" cy="${yy(v)}" r="${m?3.5:5.5}" fill="${VI}"${dt(ql(g0+i)+row('할인율',l,VI))}/>`;const up=v>0;if(!m)s+=i==8?T(x(8)+14,yy(v)+6,l,17,VI,'start'):T(x(i),yy(v)+(up?-11:23),l,16.5,VI);else if([0,2,4,6,8].includes(i))s+=i==8?T(W-2,yy(v)+17,l,11.5,VI,'end'):T(i?x(i):4,yy(v)+(up?-8:17),l,11.5,VI,i?'middle':'start');s+=T(x(i),h-5,ql(g0+i),m?10.5:15,'#fff','middle',700)});
  return{s,h}});
 /* 재고 */
 const IV=S.rev.map((_,i)=>X.inv[ql(i)]?X.inv[ql(i)]*1e6:null),IM=S.rev.map((_,i)=>X.inv[ql(i)]&&X.cg[ql(i)]&&i>=qi('3Q22')?X.inv[ql(i)]/X.cg[ql(i)]*3:null),RV=S.rev.map((v,i)=>i>=qi('2Q22')?v:null);
 /* 경쟁 약 */
 const c0=qi('3Q24'),V3=[['스프라바토',BL,X.spr],['캡리타',GN,X.cap],['오벨리티',YL,X.cap.map((_,i)=>mi(S.auv[c0+i]))]],GY=['38%','66%','53%'],riv=A.put((W,off)=>{const m=W<500,h=m?330:380,rm=m?76:170,n=9,g=(W-rm-6)/n,x=i=>6+g*(i+.5),b=h-(m?22:28),y=sc(0,580,m?24:30,b),z=m?11.5:17.5;let s='';
  V3.forEach(([nm,c,V],j)=>{if(off.has(nm))return;let d='',on=0;V.forEach((v,i)=>{if(N0(v)){on=0;return}d+=(on?'L':'M')+x(i)+' '+y(v);on=1});s+=PT(d,c,j==2?(m?4:6):(m?2.8:4));
   V.forEach((v,i)=>{if(N0(v))return;s+=`<circle cx="${x(i)}" cy="${y(v)}" r="${m?3:5}" fill="${c}"${dt(ql(c0+i)+row(nm,pc(v)+' mil USD',c))}/>`;if(i<n-1&&!off.has(nm))s+=T(x(i),y(v)+(j==2?(m?17:25):-(m?8:12)),pc(v),z,c,'middle',800,LN)});
   s+=T(x(8)+(m?8:14),y(V[8])-(m?2:3),nm,m?13:19,c,'start')+T(x(8)+(m?8:14),y(V[8])+(m?14:21),pc(V[8])+(m?'':', YoY '+GY[j]),m?13.5:19,c,'start')});
  for(let i=0;i<n;i++)s+=T(x(i),h-4,ql(c0+i),m?10.5:15,'#fff','middle',700);
  return{s:s+HL(6,b,W-rm,b,'#fff',1.5),h}},V3);
 return sec('우울증 약에 치매 초조를 더한 회사',A.old('biz','오벨리티 한 알로 우울증과 치매 초조를 치료'))
 +sec('내년도 올해만큼 성장, 매출의 80%가 오벨리티',box('제품별 매출과 YoY, 연간 YoY','mil USD, YoY는 %',bk+'<div class="nt">3Q26 로열티·기술료 9.7에는 한 번뿐인 마일스톤 8.5 포함, 빼면 YoY 47%. 인수 몫은 없음</div>'))
 +sec('초조 출시 뒤 신규 처방 최고치 경신',A.key('오벨리티 한 주 신규 처방, 분기 총 처방과 YoY, 미국','',key+'<div class="nt">신규 처방은 새로 시작한 환자. 1Q24~2Q25는 분기 신규 환자를 13주로 나눔, 4Q25는 12월 초 한 주</div>','3Q26 콜 질문자 21명 중 12명이 물은 숫자')
  +box('매출 YoY에 제품별로 보탠 몫','막대 속은 %p',dec+'<div class="nt">계산. 3Q26 52% 가운데 오벨리티 42, 마일스톤 5. 4Q26·1Q27은 증권사 예상</div>'))
 +sec('초조 신규 처방 넉 달 만에 세 배 이상',box('오벨리티 65세 이상 한 달 신규 처방, 미국','건',old+'<div class="nt">회사는 65세 이상을 초조 환자로 봄. 5~8월은 회사가 말한 값이 없어 비움</div>')
  +box('오벨리티 영업인력과 분기 새 처방 의사','명',wr))
 +sec('매출이 처방보다 빨리 증가, 할인율은 하락',box('오벨리티 매출 YoY와 처방 YoY, 할인율','%',gtn+'<div class="nt">할인율은 회사가 콜에서 말한 구간. 4Q26은 조금 상승, 2027년은 2026년과 비슷하다는 회사 전망</div>')
  +box('분기 매출과 재고, 재고 개월수',A.u(A.cv(S.rev))[1]+', 막대는 개월수',A.inv({rv:RV,inv:IV,mo:IM,a0:qi('2Q22'),name:'재고'})+'<div class="nt">3Q26 재고 YoY 79%, 매출 YoY 52%. 도매상 재고는 약 2주로 변화 없음(회사). 회사 창고 재고가 는 이유는 확인 못 함</div>'))
 +sec('적응증을 더한 캡리타도 함께 가속',box('우울증·초조 약 분기 매출, 미국','mil USD',riv+'<div class="nt">캡리타는 2025년 11월 우울증 추가 치료로 승인 확대. 1Q25는 인수 전이라 비움, 2024년은 인수 전 회사 전체 매출. 오벨리티 복제약은 테바와 합의한 2038년 9월 말부터 가능, 소아 독점권을 받으면 2039년 3월 말</div>')+who([['룬드벡·오츠카',OR,'렉설티, 초조의 유일한 경쟁 승인 약','덴마크·일본 회사. 항정신병약, 처방의 26%가 치매 초조','2026년 9개월 매출 5,071 mil DKK, 환율 빼고 13% 증가'],['존슨앤드존슨',GN,'캡리타, 우울증 약에 더해 먹는 약','미국 회사. 2025년 4월 인트라셀룰러 인수로 확보','3Q26 398 mil USD, 분기 증가액은 37 mil USD'],['존슨앤드존슨',BL,'스프라바토, 병원에서 쓰는 코 분무','약이 듣지 않는 우울증에 사용','3Q26 미국 559 mil USD, 오벨리티의 2.7배'],['제논',GR,'아제투칼너, 개발 중인 우울증 알약','캐나다 회사. 2026년 12월 16일 3상 성공, 주가 25% 상승','부작용 중단 19.8%로 가짜 약 1.7%보다 많음. FDA 논의는 1Q27']]))
 +sec('4Q26, 신규 처방은 최고 EPS 예상은 하향',A.old('now','분기 EPS'))
 +sec('6월 최고가 뒤 44% 하락, PSR은 절반 이하',A.old('price','주가·영업이익·PSR'))
 +A.why()};

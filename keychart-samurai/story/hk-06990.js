/* 켈룬바이오텍: 중국 제품 매출이 기술료의 빈자리를 메우고 넘어서나 */
PG['hk:06990']=A=>{const S=A.S,LN=' class="ln"',sec=(t,b)=>`<div class="sec">${t}</div>`+b,box=(h,u,b)=>`<section><h2>${h}${u?` <small>(${u})</small>`:''}</h2>${b}</section>`,who=L=>`<div class="who">${L.map(w=>`<div style="--c:${w[1]}"><b>${w[0]}</b><i>${w[2]}</i><p>${w[3]}</p><p>${w[4]}</p></div>`).join('')}</div>`;
 const pad=V=>{const r=V.slice();while(r.length<S.fxq.length)r.push(null);return r},prod=A.cv(S.prod),tech=A.cv(S.tech),svc=A.cv(S.svc),rev=A.cv(S.rev),cur=A.cur,mu='mil '+cur,mi=v=>N0(v)?null:v/1e6,sg=v=>{const r=Math.round(v);return(r>0?'+':r<0?'−':'')+Math.abs(r)},dash=(x,y,w,h,c,t='')=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${c}" fill-opacity=".16" stroke="${c}" stroke-width="2.5" stroke-dasharray="7 5"${t}/>`;
 const a0=qi('1H22'),P0=qi('2H24');
 /* 부문별 매출(위)과 YoY(아래), 같은 날짜 축 */
 const BK=[['중국 제품',YL,prod],['기술료·마일스톤',BL,tech],['연구 서비스',GR,svc]];
 const brk=A.put((W,off)=>{const m=W<500,h=m?355:390,n=9,rm=m?76:136,g=(W-rm-4)/n,x=i=>4+g*(i+.5),z=m?11:16,t=m?18:24,b1=m?172:192,xb=b1+(m?17:23),yt=xb+(m?34:40),yb=h-(m?20:28),y=sc(0,Math.max(...rev.slice(a0,a0+n).map(mi)),t,b1),ys=sc(-60,350,yt,yb);let s='';
  for(let i=0;i<n;i++){let u=b1;const k=a0+i,w=g*.82;BK.forEach(([nm,c,V])=>{const v=mi(V[k]);if(off.has(nm)||!v)return;const H=b1-y(v);u-=H;s+=R(x(i)-w/2,u,w,Math.max(1,H-1),c,dt(ql(k)+row(nm,pc(v)+' '+mu,c)));if(H>=(m?12:15))s+=T(x(i),u+H/2+(m?4:5.5),pc(v),z,INK)});if(!off.size)s+=T(x(i),u-(m?5:7),pc(mi(rev[k])),m?11.5:17,'#fff');s+=T(x(i),xb,ql(k),m?10.5:15,'#fff','middle',700)}
  s+=HL(4,b1,W-rm,b1,'#fff',1.5)+T(6,yt-(m?14:14),'YoY (%)',m?13:18,'#fff','start')+HL(4,ys(0),W-rm,ys(0),'#4a5b69',1.5,'4 5');
  const L=[['기술료',BL,S.techy],['전체','#fff',S.revy],['제품',YL,S.prody]],E=[];
  L.forEach(([nm,c,V])=>{const P=[];for(let i=2;i<n;i++)if(!N0(V[a0+i]))P.push([i,V[a0+i]]);s+=PT('M'+P.map(q=>x(q[0])+' '+ys(q[1])).join('L'),c,m?2.8:4);P.forEach(([i,v])=>{s+=`<circle cx="${x(i)}" cy="${ys(v)}" r="${m?3:5}" fill="${c}"${dt(ql(a0+i)+row(nm+' YoY',pc(v)+'%',c))}/>`;if(i<8&&!(c==BL&&i<5))s+=T(x(i)+(c==YL?-(m?8:12):0),ys(v)+(c==BL?(m?15:21):-(m?7:v<0?18:10)),pc(v),m?11.5:16,c,c==YL?'end':'middle',800,LN)});E.push([ys(P.at(-1)[1]),nm,pc(P.at(-1)[1])+'%',c])});
  E.forEach(q=>s+=m?T(x(8)+6,q[0]+(q[1]=='기술료'?9:q[1]=='전체'?1:4),q[1]+' '+q[2],11.5,q[3],'start'):T(x(8)+13,q[0]+(q[1]=='기술료'?10:5),q[1]+' '+q[2],17,q[3],'start'));
  return{s,h}},BK);
 /* 전체 YoY 를 제품과 기술료가 몇 %p 씩 만들었나, 뒤 두 칸은 시장 예상 */
 const Q=['1H24','2H24','1H25','2H25','1H26'].map(qi),pp=(V,i)=>((V[i]||0)-(V[i-2]||0))/S.rev[i-2]*100,FX=[['2H26','2H26 예상',(2553.2e6-S.rev[qi('1H26')])/S.rev[qi('2H25')]*100-100],['27','27년 예상',(4457.8/2553.2-1)*100]],PN=[['중국 제품',YL,S.prod],['기술료·마일스톤',BL,S.tech]];
 const dec=A.put((W,off)=>{const m=W<500,h=m?330:380,z=m?12.5:18,g=(W-6)/7,x=i=>4+g*(i+.5),t=m?30:38,b=h-(m?32:38),y=sc(-58,108,t,b);let s=HL(4,y(0),W-4,y(0),'#8A97A3',1.5);
  Q.forEach((i,k)=>{let up=0,dn=0;const w=g*.7;PN.forEach(([nm,c,V])=>{const v=pp(V,i);if(off.has(nm)||Math.abs(v)<.8)return;const q=v>0?up:dn,e=q+v;if(v>0)up=e;else dn=e;const y1=Math.min(y(q),y(e)),H=Math.abs(y(q)-y(e));s+=R(x(k)-w/2,y1,w,Math.max(1,H-1.5),c,dt(ql(i)+row(nm,sg(v)+'%p',c)));if(H>=z)s+=T(x(k),y1+H/2+z*.36,sg(v),z,INK);else s+=T(x(k),y1+(v>0?-5:H+z),sg(v),z-1,c,'middle',800,LN)});
   const v=S.revy[i];s+=T(x(k),y(up)-(m?8:11),(m?'':'전체 ')+sg(v)+'%',m?13:19,'#fff')+T(x(k),h-(m?10:12),ql(i),m?11.5:16,'#fff','middle',700)});
  FX.forEach(([q,nm,v],j)=>{const k=5+j,w=g*.7;s+=dash(x(k)-w/2,y(v),w,y(0)-y(v),OR,dt(nm+row('매출 YoY',pc(v)+'%',OR)))+T(x(k),y(v)-(m?8:11),(m?'':'전체 ')+sg(v)+'%',m?13:19,OR);s+=m?T(x(k),h-16,q=='27'?'27년':q,11.5,OR,'middle',700)+T(x(k),h-3,'예상',11.5,OR,'middle',700):T(x(k),h-12,nm,16,OR,'middle',700)});
  return{s,h}},PN);
 /* 키차트: 중국 제품 반기 매출, 아래는 승인된 적응증과 보험에 오른 적응증 */
 const PV=pad(S.prod);PV[qi('2H26')]=2*542.7e6-S.prod[qi('1H26')];const PC=A.cv(PV).map(mi),AP=[2,5,7,8,9,9],IN=[0,0,0,5,5,8];
 const key=A.put(W=>{const m=W<500,h=m?345:388,g=(W-8)/6,x=i=>4+g*(i+.5),z=m?13:20,t=m?46:58,b1=m?190:212,b=h-(m?24:30),y=sc(0,PC[P0+3],t,b1),y2=sc(0,9,b1+(m?64:78),b),w=g*.72;let s='';
  s+=T(6,m?15:20,'중국 제품 반기 매출 ('+mu+')',m?13.5:19,YL,'start');
  for(let i=0;i<5;i++){const v=PC[P0+i],f=i==4,yv=i>1?i==4?(PV[P0+4]/PV[P0+2]-1)*100:S.prody[P0+i]:null;s+=f?dash(x(i)-w/2,y(v),w,b1-y(v),YL,dt('2H26 회사 최소 목표<br>25년의 2배에서 1H26을 뺀 값')):R(x(i)-w/2,y(v),w,b1-y(v),YL,dt(ql(P0+i)+row('제품 매출',pc(v)+' '+mu,YL)));const H=b1-y(v),inn=H>(m?44:60);s+=T(x(i),y(v)-(m?6:9),pc(v)+(f?' 이상':''),f&&m?12.5:z,YL);if(!N0(yv)&&inn){s+=T(x(i),y(v)+(m?18:26),'+'+pc(yv)+'%',m?12.5:18,f?YL:INK);if(f)s+=T(x(i),y(v)+(m?34:50),m?'회사 목표':'회사 최소 목표',m?11:16,YL)}else if(!N0(yv))s+=T(x(i),b1-(m?8:12),'+'+pc(yv)+'%',m?12:17,INK)}
  s+=HL(4,b1,W-4,b1,'#fff',1.5)+T(6,b1+(m?22:28),m?'보험에 오른 적응증 (채움)':'보험에 오른 적응증 (채운 막대)',m?13.5:19,GN,'start')+T(m?6:310,b1+(m?40:28),m?'승인된 적응증 (테두리)':'승인된 적응증 (테두리)',m?13.5:19,'#fff','start');
  for(let i=0;i<6;i++){const v=IN[i],p=AP[i],q=['2H24','1H25','2H25','1H26','2H26','1H27'][i];s+=R(x(i)-w/2,y2(p),w,b-y2(p),'none',` stroke="#fff" stroke-width="2"`);if(v)s+=R(x(i)-w/2+2,y2(v)+(v==p?2:0),w-4,b-y2(v)-2,GN,dt(q+row('보험',v+'개',GN)+row('승인',p+'개','#fff')))+T(x(i),(y2(v)+b)/2+(m?5:7),v,m?15:21,INK);if(p!=v)s+=T(x(i),y2(p)-(m?5:7),p,m?13:18,'#fff');s+=T(x(i),h-6,q,m?11.5:16,i==5?GN:'#fff','middle',700)}
  s+=T(x(5),b1-(m?26:34),m?'1월 1일':'27년 1월 1일',m?12:18,GN)+T(x(5),b1-(m?10:10),m?'3개 추가':'보험 3개 추가',m?12:18,GN);
  return{s:s+HL(4,b,W-4,b,'#fff',1.5),h}});
 /* 앞으로 2년 일정: 중국 보험·허가, 머크 해외 */
 const D8=(a,mo=1,d=1)=>a+(mo-1)/12+(d-1)/365,now=D8(2026,12,27),e0=2029,TL=[['중국 보험',GN],['유방암·폐암 3차',GN,D8(2026,1,1),e0,'26년 1월 시행',1],['폐암 2차·유방암 확대',GN,D8(2027,1,1),e0,'27년 1월 시행',1],['중국 1차 치료 허가 심사',YL],['폐암 1차, 양성',YL,D8(2026,5,15),2028,'5월 신청',0],['유방암 1차, 삼중음성',YL,D8(2026,7,30),2028,'7월 신청',0],['폐암 1차, 음성',YL,D8(2026,10,27),2028,'10월 신청',0],['머크 해외 3상',OR],['자궁내막암',OR,D8(2026,5,20),D8(2027,6,15),'3상 성공',2],['폐암·유방암',OR,2027,2028,'27년 결과',0],['폐암 1차',OR,2028,2029,'28년 결과',0]];
 const tl=A.put(W=>{const m=W<500,h=m?366:392,l=m?132:206,a=2026,x=v=>l+(v-a)/(e0-a)*(W-l-6),t=m?6:6,b=h-(m?20:26),g=(b-t)/TL.length,z=m?11.5:16;let s='';
  for(let Y=2026;Y<2029;Y++)s+=HL(x(Y),t,x(Y),b,'#33414d',1)+T(x(Y+.5),h-4,Y+'년',m?12.5:17,'#fff','middle',700);
  const LB=[],NL=HL(x(now),t,x(now),b,'#fff',2,'5 4');
  TL.forEach(([nm,c,p,q,tx,k],i)=>{const y=t+g*i,H=g*.7,yc=y+g*.5;if(p==null){s+=T(4,yc+(m?5:6),nm,m?13:18,c,'start');return}s+=T(m?4:10,yc+(m?4:6),nm,m?11.5:16,'#fff','start',700);const X=x(p),w=x(q)-X;
   s+=k==1?R(X,yc-H/2,w,H,c,dt(nm+'<br>'+tx)):dash(X,yc-H/2,w,H,c,dt(nm+'<br>'+tx));if(i==TL.length-1)s+=NL;LB.push(T(X+7,yc+z*.36,tx,z,k==1?INK:c,'start',800,k==1?'':LN));
   if(k==2)s+=`<circle cx="${x(q)}" cy="${yc}" r="${m?5:8}" fill="${c}"/>`+T(x(q)+(m?8:14),yc+z*.36,m?'6월 15일 미국 결정':'27년 6월 15일 미국 허가 결정',z,c,'start');
   if(k==0&&c==YL)s+=T(x(2028)-7,yc+z*.36,m?'27년':'27년 승인 예상',z,c,'end')});
  s+=LB.join('');return{s,h}});
 /* 같은 계열 약: 분기 매출(위), 켈룬 제품 반기 매출(아래), 단위 USD */
 const TR=[222,260,283,299,309,320,332,355,293,364,357,384,402,457,506],DA=[9,36,70,103,102,123,188],KU=[7,43,33,97],qn=i=>(i%4+1)+'Q'+(23+(i>>2));
 const riv=A.put(W=>{const m=W<500,h=m?340:388,rm=m?74:138,n=15,g=(W-rm-6)/n,x=i=>6+g*(i+.5),b1=m?196:226,y=sc(0,506,m?24:30,b1),b=h-(m?22:28),y2=sc(0,97,b1+(m?54:66),b),z=m?11.5:16;let s=HL(4,b1,W-rm,b1,'#8A97A3',1.5);
  [['트로델비',BL,TR,0],['다트로웨이',OR,DA,8]].forEach(([nm,c,V,o])=>{s+=PT('M'+V.map((v,i)=>x(o+i)+' '+y(v)).join('L'),c,m?3:4.5);V.forEach((v,i)=>{s+=`<circle cx="${x(o+i)}" cy="${y(v)}" r="${m?3:5}" fill="${c}"${dt(qn(o+i)+row(nm,v+' mil USD',c))}/>`;if(i<V.length-1&&(!m||(V.length-1-i)%2==0))s+=T(x(o+i),y(v)-(m?8:11),v,z,c,'middle',800,LN)});const v=V.at(-1);s+=T(x(14)+(m?7:12),y(v)+(m?1:0),nm,m?12.5:18,c,'start')+T(x(14)+(m?7:12),y(v)+(m?16:22),v,m?14:21,c,'start')});
  s+=T(6,b1+(m?20:26),m?'켈룬 중국 제품 반기 매출':'켈룬 중국 제품 반기 매출',m?13:18,YL,'start');
  KU.forEach((v,j)=>{const X=x(6+j*2)-g*.5+2,w=g*2-4,q=['2H24','1H25','2H25','1H26'][j];s+=R(X,y2(v),w,b-y2(v),YL,dt(q+row('켈룬 제품',v+' mil USD',YL)))+T(X+w/2,y2(v)-(m?5:7),v,m?13:18,YL)});
  for(let i=0;i<n;i++)if(m?i%4==0:i%2==0)s+=T(x(i),h-5,qn(i),m?11.5:15,'#fff','middle',700);
  return{s:s+HL(4,b,W-rm,b,'#fff',1.5),h}});
 /* 기술료 연 매출과 계약에 남은 금액 */
 const yy=[2022,2023,2024,2025],TA=[785.9,1531.7,1863.1,1498].map((v,i)=>A.cy(yy[i],v)),RP=[892,2479,1744,1162].map((v,i)=>A.cy(yy[i],v)),bl=A.put(W=>{const m=W<500,h=m?270:300,rm=m?6:6,g=(W-12)/5,b=h-(m?24:30),MS=cur=='USD'?290:290*6.68,y=sc(0,Math.max(...RP),m?52:56,b),z=m?13:20;let s=T(6,m?16:20,'기술료 연 매출',m?13.5:19,BL,'start')+T(m?120:170,m?16:20,'계약에 남은 금액 (연말)',m?13.5:19,PU,'start');
  yy.forEach((Y,i)=>{const X=6+g*i,w=g*.4;[[TA[i],BL,'기술료 연 매출'],[RP[i],PU,'계약에 남은 금액']].forEach(([v,c,n],j)=>s+=R(X+g*.08+j*(w+2),y(v),w,b-y(v),c,dt(Y+'년'+row(n,pc(v)+' '+mu,c)))+T(X+g*.08+j*(w+2)+w/2,y(v)-(m?5:8),pc(v),m?11.5:z,c));s+=T(X+g*.5,h-6,Y+'년',m?12.5:17,'#fff','middle',700)});
  {const X=6+g*4,w=g*.62;s+=dash(X+g*.19,y(MS),w,b-y(MS),OR,dt('첫 상업 판매 마일스톤<br>최대 290 mil USD, 시점 미정'))+T(X+g*.5,y(MS)-(m?5:8),'최대 '+pc(MS),m?11.5:z,OR)+T(X+g*.5,y(MS)+(m?22:34),m?'첫 판매':'첫 상업 판매',m?11.5:17,OR)+T(X+g*.5,y(MS)+(m?37:56),'마일스톤',m?11.5:17,OR)+T(X+g*.5,h-6,m?'미국 허가 뒤':'미국 허가 뒤',m?11.5:17,OR,'middle',700)}
  return{s:s+HL(4,b,W-4,b,'#fff',1.5),h}});
 const mo=S.stock.map((v,i)=>v&&S.cg[i]?v/S.cg[i]*6:null),inv=A.inv({rv:S.rev,inv:S.stock,mo,a0:qi('2H22'),name:'재고'});
 return sec('TROP2 ADC 항암제, 중국은 직접 판매',A.old('biz','ADC 항암제 개발·판매'))
 +sec('1H26 전체 3% 증가, 제품 112%·기술료 −50%',box('부문별 반기 매출과 YoY',mu,brk)+`<section class="nw"><h2>반기 매출 YoY를 만든 것, 2H26은 계산 <small>(%p)</small></h2>${dec}<div class="ng"><p><i>회사 전망</i><b>2026년 제품 매출 1,086 mil CNY 이상(25년의 2배), 2H26 제품은 84% 이상 증가</b></p><p><i>시장 예상</i><b>2026년 매출 2,553 mil CNY로 24%, 2027년 4,458로 75% 증가</b></p><p><i>27년 1월</i><b>폐암 2차 등 적응증 3개 보험 추가 시행</b></p><p><i>EPS 예상</i><b>27년 석 달 새 3.50에서 3.11 HKD로 하향</b></p></div></section>`)
 +sec('보험 첫 반기에 2025년 전체보다 많이 팔림',A.key('중국 제품 반기 매출과 보험에 오른 적응증','',key,'27년 1월 보험 적응증 5개에서 8개로, 폐암 2차 포함'))
 +sec('1월 보험, 6월 미국 허가, 27년 1차 치료',box('보험·허가·임상 일정','',tl))
 +sec('해외는 트로델비가 앞서고, 중국 보험은 켈룬만',box('TROP2 항암제 매출, 위는 분기·아래는 반기','mil USD',riv)+who([['트로델비',BL,'미국 길리어드, 2020년 첫 출시','유방암 중심. 폐암 3상은 생존 기간 목표 실패','중국 승인 2022년, 보험 목록에는 없음'],['다트로웨이',OR,'아스트라제네카·다이이찌산쿄','미국에서 폐암·유방암 승인, 1년 새 매출 2.7배','1차 폐암 3상 결과 1H27 예정']]))
 +sec('남은 기술료는 줄고 재고는 6.8개월치',box('기술료 연 매출, 계약에 남은 금액, 다음 마일스톤',mu,bl)+box('반기 매출과 재고, 재고 개월수',A.u(rev)[1]+', 막대는 개월수',inv))
 +sec('승인·학회 발표에 상승, 실적 뒤 하락',A.old('price','주가·영업이익·PSR'))
 +A.why()};

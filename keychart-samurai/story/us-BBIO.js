/* 브리지바이오: 애트러비가 분기마다 얼마나 더 느나, 마일스톤을 빼면 가속인가 둔화인가 */
PG['us:BBIO']=A=>{const S=A.S,X=A.o.hx,LN=' class="ln"',sec=(t,b)=>`<div class="sec">${t}</div>`+b,box=(h,u,b)=>`<section><h2>${h}${u?` <small>(${u})</small>`:''}</h2>${b}</section>`,who=L=>`<div class="who">${L.map(w=>`<div style="--c:${w[1]}"><b>${w[0]}</b><i>${w[2]}</i><p>${w[3]}</p><p>${w[4]}</p></div>`).join('')}</div>`;
 const mi=v=>N0(v)?null:v/1e6,sg=v=>{const r=Math.round(v);return(r>0?'+':r<0?'−':'')+Math.abs(r)},dash=(x,y,w,h,c,t='')=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${c}" fill-opacity=".2" stroke="${c}" stroke-width="2.5" stroke-dasharray="7 5"${t}/>`;
 /* 매출 나눠 보기: 쌓은 막대와 YoY 선 */
 const b0=qi('1Q24'),BK=[['애트러비 미국',YL,'att'],['로열티',BL,'roy'],['계약금·마일스톤',GR,'lic']],yo=(V,i)=>{const a=mi(V[i]),c=mi(V[i-4]);return c>1?(a/c-1)*100:null};
 const bk=A.put((W,off)=>{const m=W<500,h=m?350:390,n=11,rm=m?66:132,g=(W-rm-4)/n,x=i=>4+g*(i+.5),z=m?11:16.5,t=m?18:26,b1=m?196:216,xb=b1+(m?20:28),y=sc(0,353,t,b1),yt=xb+(m?30:34),yb=h-(m?20:26),ys=sc(Math.sqrt(60),Math.sqrt(850),yt,yb),Y=v=>ys(Math.sqrt(v));let s='';
  for(let i=0;i<n;i++){let u=b1;const k=b0+i,w=g*.82;BK.forEach(([nm,c,V])=>{const v=mi(S[V][k]);if(off.has(nm)||!v)return;const H=b1-y(v);u-=H;s+=R(x(i)-w/2,u,w,Math.max(1,H-1),c,dt(ql(k)+row(nm,(v<10?f(v):pc(v))+' mil USD',c)));if(H>=(m?11:9))s+=T(x(i),u+H/2+(m?4:H<14?4.5:5.5),pc(v),Math.min(m?11:16,H+1.5),INK)});if(!off.size){const v=mi(S.rev[k]);s+=T(x(i),u-(m?5:7),v<10?f(v):pc(v),m?11.5:17,'#fff')}if(!m||i%2==0)s+=T(x(i),xb-(m?5:7),ql(k),m?10.5:15,'#fff','middle',700)}
  s+=HL(4,b1,W-rm,b1,'#fff',1.5)+T(6,yt+(m?2:6),'YoY (%)',m?13:18,'#fff','start')+T(6,yt+(m?20:32),m?'애트러비는 4Q24 출시':'애트러비는 4Q24 출시, 1년 전과 비교는 1Q26부터',m?12:16.5,'#fff','start');
  const L=[['로열티',BL,'roy'],['회사 매출','#fff','rev'],['애트러비',YL,'att']].map(([nm,c,V])=>[nm,c,[8,9,10].map(i=>[i,yo(S[V],b0+i)]).filter(q=>!N0(q[1])&&q[1]<900)]),E=[];
  L.forEach(([nm,c,P])=>{s+=PT('M'+P.map(q=>x(q[0])+' '+Y(q[1])).join('L'),c,m?2.8:4);P.forEach(([i,v])=>{s+=`<circle cx="${x(i)}" cy="${Y(v)}" r="${m?3:5}" fill="${c}"${dt(ql(b0+i)+row(nm+' YoY',pc(v)+'%',c))}/>`;if(i<10)s+=T(x(i),Y(v)+(c=='#fff'?(m?14:19):-(m?6:10)),pc(v)+'%',m?11:16,c,'middle',800,LN)});E.push([Y(P.at(-1)[1]),nm,pc(P.at(-1)[1])+'%',c])});
  E.sort((p,q)=>p[0]-q[0]);const G=m?25:23;for(let i=1;i<3;i++)E[i][0]=Math.max(E[i][0],E[i-1][0]+G);const ov=E[2][0]-(h-(m?14:8));if(ov>0){E[2][0]-=ov;for(let i=1;i>=0;i--)E[i][0]=Math.min(E[i][0],E[i+1][0]-G)}
  E.forEach(q=>s+=m?T(x(10)+7,q[0],q[1],11.5,q[3],'start')+T(x(10)+7,q[0]+12,q[2],12,q[3],'start'):T(x(10)+13,q[0]+5,q[1]+' '+q[2],16.5,q[3],'start'));
  return{s,h}},BK);
 /* 키차트: 위는 분기 매출 선, 아래는 전 분기보다 늘어난 금액 */
 const q0=qi('4Q24'),AT=[...Array(8)].map((_,i)=>mi(S.att[q0+i])),IN=AT.map((v,i)=>i?v-AT[i-1]:v);
 const key=A.put(W=>{const m=W<500,h=m?345:388,g=(W-8)/9,x=i=>4+g*(i+.5),z=m?12:18,t=m?28:34,m1=m?128:138,b=h-(m?24:30),y=sc(0,290,t,m1),y2=sc(0,44,m1+(m?46:56),b),lo=AT[7]+25,hi=AT[7]+30;let s='';
  s+=HL(4,m1+(m?14:16),W-4,m1+(m?14:16),'#33414d',1)+PT('M'+AT.map((v,i)=>x(i)+' '+y(v)).join('L'),BL,m?3:4.5)+HL(x(7),y(AT[7]),x(8),y((lo+hi)/2),BL,m?3:4,'6 5');
  AT.forEach((v,i)=>{s+=`<circle cx="${x(i)}" cy="${y(v)}" r="${m?3.5:5.5}" fill="${BL}"${dt(ql(q0+i)+row('애트러비 매출',pc(v)+' mil USD',BL))}/>`+T(x(i),y(v)-(m?8:12),pc(v),z,BL)});
  s+=`<circle cx="${x(8)}" cy="${y((lo+hi)/2)}" r="${m?3.5:5.5}" fill="#0f1419" stroke="${BL}" stroke-width="2.5"/>`+T(x(8),y((lo+hi)/2)-(m?8:12),m?'약 281':pc(lo)+'~'+pc(hi),z,BL);
  s+=T(x(0)-g*.4,t-(m?14:16),'분기 매출',m?13:18,BL,'start');
  IN.forEach((v,i)=>{const w=g*.8,c=i==7?OR:YL;s+=R(x(i)-w/2,y2(v),w,b-y2(v),c,dt(ql(q0+i)+row('전 분기보다','+'+pc(v)+' mil USD',c)))+T(x(i),y2(v)-(m?6:9),'+'+pc(v),i==7?z+(m?2:7):z+(m?0:3),c)+T(x(i),h-6,ql(q0+i),m?10.5:15,i==7?OR:'#fff','middle',700)});
  s+=dash(x(8)-g*.4,y2(30),g*.8,b-y2(30),YL,dt('4Q26 회사 전망<br>단기 증가액 25~30 mil USD'))+HL(x(8)-g*.4,y2(25),x(8)+g*.4,y2(25),YL,2,'4 4')+T(x(8),y2(30)-(m?6:9),'25~30',m?11.5:19,YL)+(m?T(x(8),y2(12),'회사',11.5,YL)+T(x(8),y2(12)+14,'전망',11.5,YL):T(x(8),y2(12),'회사 전망',17,YL))+T(x(8),h-6,'4Q26',m?10.5:15,YL,'middle',700);
  s+=T(x(0)-g*.4,m1+(m?32:40),'전 분기보다 늘어난 금액',m?13:18,YL,'start');
  return{s:s+HL(4,b,W-4,b,'#fff',1.5),h}});
 /* 매출 YoY 분해. 위: 전체와 마일스톤 뺀 YoY, 아래: 무엇이 몇 %p 를 만들었나 */
 const r0=qi('1Q26'),MS=q=>X.ms[q]||0,CN=[0,1,2].map(i=>{const k=r0+i,p=mi(S.rev[k-4]),r=mi(S.rev[k]),a=MS(ql(k)),c=MS(ql(k-4)),d=n=>(mi(S[n][k])-mi(S[n][k-4]))/p*100;return{y:(r/p-1)*100,e:((r-a)/(p-c)-1)*100,p:[d('att'),d('roy'),(a-c)/p*100,(mi(S.lic[k])-a-mi(S.lic[k-4])+c)/p*100]}}),PN=[['애트러비 미국',YL],['로열티',BL],['마일스톤',PU],['그 밖의 계약금',GR]];
 const dec=A.put((W,off)=>{const m=W<500,h=m?350:390,l=4,rm=m?70:176,g=(W-l-rm)/4,x=i=>l+g*(i+.5),z=m?12.5:18,ty=m?26:30,t1=m?112:120,y=sc(60,380,ty,t1),b=h-(m?24:30),z0=b-(m?52:58),k=(z0-t1-(m?34:36))/198;let s='';
  const Y=[...CN.map(c=>c.y),98],E=[...CN.map(c=>c.e),98],L=(V,c)=>PT('M'+V.slice(0,3).map((v,i)=>x(i)+' '+y(v)).join('L'),c,m?3:4.5)+HL(x(2),y(V[2]),x(3),y(V[3]),c,m?3:4,'6 5');
  s+=L(E,OR)+L(Y,'#fff');
  Y.forEach((v,i)=>{s+=`<circle cx="${x(i)}" cy="${y(v)}" r="${m?3.5:5.5}" fill="#fff"/>`+(i<3?`<circle cx="${x(i)}" cy="${y(E[i])}" r="${m?3.5:5.5}" fill="${OR}"/>`+T(x(i),y(E[i])+(i==2?(m?16:22):-(m?8:11)),pc(E[i])+'%',z,OR)+T(x(i),y(v)+(i==2?-(m?8:11):(m?16:22)),pc(v)+'%',z,'#fff'):'')});
  s+=T(x(3)+(m?8:14),y(98)-(m?16:12),'매출 YoY',m?12:17,'#fff','start')+T(x(3)+(m?8:14),y(98)+(m?0:10),'마일스톤 빼면',m?12:17,OR,'start')+T(x(3)+(m?8:14),y(98)+(m?16:32),'예상 98%',m?12:17,'#fff','start');
  s+=HL(l,z0,W-4,z0,'#8A97A3',1.5);
  CN.forEach((c,i)=>{let u=z0,d=z0;const w=g*.66;c.p.forEach((v,j)=>{if(off.has(PN[j][0]))return;const H=Math.abs(v)*k,yy=v>=0?(u-=H):(d+=H)-H,cl=PN[j][1];s+=R(x(i)-w/2,yy,w,Math.max(1,H-1),cl,dt(ql(r0+i)+row(PN[j][0],sg(v)+'%p',cl)));if(H>=(m?14:17))s+=T(x(i),yy+H/2+(m?4.5:6),sg(v),Math.min(z,H-1),INK);else if(Math.abs(v)>=1)s+=T(x(i)+w/2+4,yy+H/2+(m?4:5)+(j==3?(m?5:7):0),sg(v),m?11:15,cl,'start',800,LN)})
   ;s+=T(x(i),h-6,ql(r0+i),m?12.5:16,'#fff','middle',700)});
  s+=T(x(3),z0-(m?34:44),m?'항목별 예상은':'항목별 예상은 없음',m?11.5:17,'#fff')+(m?T(x(3),z0-18,'없음',11.5,'#fff'):'')+T(x(3),h-6,'4Q26 예상',m?11.5:16,'#fff','middle',700);
  return{s,h}},PN);
 /* 심근병증 약 셋, 미국 분기 매출 */
 const c0=qi('1Q24'),V3=[['빈다맥스',BL,X.vyn],['암부트라',GN,X.amv],['애트러비',YL,X.vyn.map((_,i)=>mi(S.att[c0+i])||null)]],mk=A.put((W,off)=>{const m=W<500,h=m?345:388,rm=m?72:122,n=11,g=(W-rm-6)/n,x=i=>6+g*(i+.5),b=h-(m?24:30),y=sc(0,1120,m?24:30,b),z=m?11.5:16.5;let s='';
  V3.forEach(([nm,c,V],j)=>{if(off.has(nm))return;const P=V.map((v,i)=>[i,v]).filter(p=>!N0(p[1]));s+=PT('M'+P.map(p=>x(p[0])+' '+y(p[1])).join('L'),c,j==2?(m?4:6):(m?2.8:4));
   P.forEach(([i,v])=>{s+=`<circle cx="${x(i)}" cy="${y(v)}" r="${m?3:5}" fill="${c}"${dt(ql(c0+i)+row(nm,pc(v)+' mil USD',c))}/>`;if(i<n-1&&(!m||i%2==0||j==2&&i==3)&&!(m&&j==2&&i==4))s+=T(x(i)-(j==1&&i>3?(m?9:16):0),y(v)-(m?8:12),pc(v),z,c,'middle',800,LN)});
   const v=V[n-1];s+=T(x(n-1)+(m?8:14),y(v)-(m?2:3),nm,m?13:18,c,'start')+T(x(n-1)+(m?8:14),y(v)+(m?14:19),pc(v),m?14:21,c,'start')});
  for(let i=0;i<n;i++)if(!m||i%2==0)s+=T(x(i),h-6,ql(c0+i),m?11:15,'#fff','middle',700);
  return{s:s+HL(4,b,W-rm,b,'#fff',1.5),h}});
 /* 약마다 날짜 줄 */
 const D8=(a,mo=1,d=1)=>a+(mo-1)/12+(d-1)/365,now=D8(2026,12,27),LA=[['애트러비','심장병','4 bil+',YL,D8(2024,11,22),[]],['웰젬다','근육 유전병','1 bil+',OR,D8(2026,11,23),[[D8(2028,3,30),'유럽 신청','28년 상반기']]],['인피그라티닙','연골무형성증','약 2 bil',PU,D8(2027,2,4),[]],['엔칼러렛','칼슘 부족 유전병','약 1 bil',GN,D8(2027,5,8),[[D8(2028,2,1),'환자 확대 3상','28년 초']]]],ST=['24.11.22 승인','26.11.23 승인','27.02.04 FDA 결정','27.05.08 FDA 결정'];
 const tl=A.put(W=>{const m=W<500,h=m?350:392,l=m?6:166,rm=m?6:128,a=2024.6,e=2032,x=v=>l+(v-a)/(e-a)*(W-l-rm),n=5,t=m?20:34,b=h-(m?24:32),g=(b-t)/n,z=m?12:16.5;let s='';
  for(let Y=2025;Y<2032;Y++)s+=HL(x(Y),t-4,x(Y),b,'#2c3843',1)+T(x(Y+.5),h-7,m?"'"+(Y%100):Y+'년',m?12:16,'#fff','middle',700);
  if(!m)s+=T(W-4,22,'최대 매출 목표',16,'#fff','end');
  LA.forEach(([nm,ds,pk,c,d,M],i)=>{const yb=t+g*i+(m?g*.55:g*.62),H=m?12:16;if(!m)s+=T(6,yb-6,nm,19,c,'start')+T(6,yb+15,ds,15.5,'#fff','start')+T(W-4,yb+9,pk,21,c,'end');else s+=T(l,yb-H,nm,13,c,'start',800,LN)+T(W-6,yb-H,'목표 '+pk,12.5,c,'end');
   if(d<now)s+=R(x(d),yb-H/2,x(now)-x(d),H,c);const f=Math.max(d,now);s+=dash(x(f),yb-H/2,x(e)-x(f),H,c);
   s+=`<circle cx="${x(d)}" cy="${yb}" r="${m?7:10}" fill="${d<now?c:'#0f1419'}" stroke="${c}" stroke-width="3"/>`;
   if(m)s+=T(i?Math.max(x(now)+6,x(d)-4):x(d)-4,yb+21,ST[i],11.5,'#fff','start',800,LN);else s+=T(i==1?x(now)+7:x(d)-4,yb-16,ST[i],z,'#fff','start');
   M.forEach(q=>{s+=`<circle cx="${x(q[0])}" cy="${yb}" r="${m?5:8}" fill="#0f1419" stroke="#fff" stroke-width="2.5"/>`+(m?T(x(q[0])+9,yb+4.5,q[2]+' '+q[1],11.5,'#fff','start',800,LN):T(x(q[0])+14,yb+30,q[2]+' '+q[1],15.5,'#fff','start'))})});
  const yb=t+g*4+(m?g*.55:g*.62),RD='#FF6B5B',j=D8(2031,6);s+=R(x(j),yb-(m?9:12),x(e)-x(j),m?18:24,RD);if(m)s+=T(l,yb-12,'빈다맥스 복제약',13,RD,'start',800,LN)+T(x(j)-6,yb+4.5,'31.06.01부터 판매 가능',12.5,'#fff','end');else s+=T(6,yb-6,'빈다맥스 복제약',19,RD,'start')+T(6,yb+15,'경쟁약과 같은 성분',15.5,'#fff','start')+T(x(j)-12,yb+7,'2031.06.01부터 판매 가능, 남은 재판에 따라 변동',17,'#fff','end')+T(W-4,yb+9,'위험',21,RD,'end');
  return{s:s+HL(x(now),t-6,x(now),b,'#fff',2,'3 4')+T(x(now),m?14:22,'26.12',m?12:16,'#fff'),h}});
 return sec('심장병 약 하나에서 네 약 회사로',A.old('biz','심장에 쌓이는 단백질을 막는 알약'))
 +sec('매출의 뼈대는 애트러비, 계약금은 들쭉날쭉',box('매출 종류별 금액과 YoY','mil USD',bk+'<div class="nt">계약금·마일스톤은 한 번뿐인 돈이라 YoY에서 제외. 1Q24 211은 바이엘 등에서 받은 계약금</div>'))
 +sec('가속은 마일스톤 때문, 애트러비는 일정한 증가',A.key('애트러비 분기 매출과 전 분기보다 늘어난 금액, 미국','mil USD',key+'<div class="nt">4Q26 매출은 3Q26에 회사가 말한 증가액 25~30을 더한 계산. 회사는 그 뒤 증가액이 다시 커진다고 봄</div>','3Q26 콜의 첫 질문도 이 증가액')
  +box('회사 매출 YoY, 마일스톤을 뺀 YoY, 항목별 기여','%, 막대는 %p',dec+'<div class="nt">계산. 마일스톤은 바이엘이 목표 달성 때 한 번 주는 돈, 1Q25 75, 2Q25 30, 3Q26 75 mil USD. 4Q26은 증권사 예상</div>'))
 +sec('늘어난 금액은 암부트라가 애트러비의 세 배',box('심근병증 약 분기 매출, 미국','mil USD',mk+'<div class="nt">암부트라는 신경병 환자 매출 포함, 심근병증 승인은 2025년 3월. 빈다맥스는 빈다켈과 합친 값</div>')+who([['화이자',BL,'빈다맥스, 2019년 나온 첫 번째 약','미국 대형 제약사. 같은 방식의 알약, 3Q26 미국 1,086 mil USD','유나이티드 보험은 2025년 중반부터 빈다맥스를 먼저 쓰게 함'],['앨나일람',GN,'암부트라, 석 달에 한 번 주사','미국 회사. 3Q26 미국 909 mil USD, 1년 새 71% 증가','전 분기보다 100 mil USD 늘어 애트러비 증가액의 세 배'],['아스트라제네카',GR,'웨이누아, 아이오니스와 함께 개발','2026년 심근병증 3상 실패','알약에 주사를 더해도 뚜렷한 이득을 못 보여 줌'],['바이엘',OR,'유럽 판매 상대, 비욘트라','독일 제약사. 3Q26 비욘트라 매출 60 mil EUR, 1년 전의 다섯 배','일본은 알렉시온이 판매, 브리지바이오는 로열티만 받음']]))
 +sec('2027년 5월까지 약 둘 더, 복제약은 2031년',box('약별 승인·FDA 결정일과 경쟁약 복제약 시점','회사 최대 매출 목표, USD',tl+'<div class="nt">점선은 앞으로의 일정. 목표는 회사가 말한 한 해 최대 매출로 증권사 예상이 아님</div>'))
 +sec('4Q26, 증가액 25~30을 넘는지',A.old('now','4Q26 회사 전망과 증권사 예상'))
 +sec('애트러비 승인 뒤 2년, 주가 네 배 가까이',A.old('price','주가·영업이익·PSR'))
 +A.why()};

/* 이튼: 사들인 헤만지올의 순가격 상승이 만든 가속, 기술료를 뺀 진짜 증가 */
PG['us:ETON']=A=>{const S=A.S,LN=' class="ln"',sec=(t,b)=>`<div class="sec">${t}</div>`+b,box=(h,u,b)=>`<section><h2>${h}${u?` <small>(${u})</small>`:''}</h2>${b}</section>`,who=L=>`<div class="who">${L.map(w=>`<div style="--c:${w[1]}"><b>${w[0]}</b><i>${w[2]}</i><p>${w[3]}</p><p>${w[4]}</p></div>`).join('')}</div>`,nt=t=>`<div class="nt">${t}</div>`;
 const mi=v=>N0(v)?null:v/1e6,sg=v=>{const r=Math.round(v);return(r>0?'+':r<0?'−':'')+Math.abs(r)},pr=i=>mi(S.pr[i]),li=i=>mi(S.lic[i]),rv=i=>mi(S.rev[i]);
 const dash=(x,y,w,h,c)=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${c}" fill-opacity=".15" stroke="${c}" stroke-width="2" stroke-dasharray="5 4"/>`;
 /* 분기 매출(제품+기술료)과 YoY 두 선 */
 const a0=qi('1Q23'),e0=qi('3Q26'),n0=e0-a0+1;
 const bd=A.put(W=>{const m=W<500,h=m?350:396,rm=m?58:104,g=(W-rm-4)/n0,x=i=>4+g*i,b=h-(m?42:28),mid=m?165:190,y=sc(0,60,mid+(m?26:32),b),yy=sc(-34,178,m?22:28,mid-8);let s='';
  s+=HL(4,yy(0),W-rm,yy(0),'#50606e',1.5,'4 5');
  const L=[[],[]];for(let i=0;i<n0;i++){const q=a0+i,p=pr(q),l=li(q),w=g*.8,X=x(i)+g*.1,tp=dt(ql(q)+row('제품',f(p)+' mil USD',YL)+row('기술료',f(l)+' mil USD',PU)+row('회사 매출 YoY',sg((rv(q)/rv(q-4)-1)*100)+'%'));
   s+=R(X,y(p),w,b-y(p),YL,tp)+(l>0?R(X,y(p+l),w,y(p)-y(p+l),PU,tp):'')+T(X+w/2,y(p+l)-(m?4:6),pc(p+l),m?11:16,'#fff');
   s+=m?`<text transform="translate(${X+w/2+4},${b+6}) rotate(-90)" font-size="12" font-weight="700" fill="#fff" text-anchor="end">${ql(q)}</text>`:T(X+w/2,h-6,ql(q),15,'#fff','middle',700);
   L[0].push([X+w/2,(rv(q)/rv(q-4)-1)*100]);L[1].push([X+w/2,(pr(q)/pr(q-4)-1)*100])}
  L.forEach((P,j)=>{const c=j?YL:'#fff';s+=PT('M'+P.map(p=>p[0]+' '+yy(p[1])).join('L'),c,j?3:2.5)+P.map(p=>`<circle cx="${p[0]}" cy="${yy(p[1])}" r="${m?2.5:3.5}" fill="${c}"/>`).join('')});
  L[0].forEach((p,i)=>{const o=L[1][i][1],v=p[1],same=Math.abs(v-o)<14,z=m?11:15.5;if(i==n0-1)return;if(m&&(same&&i%2||i==2))return;const up=v>=o;s+=T(p[0],yy(v)+(up?-8:z+6),pc(v)+'%',z,Math.abs(v-o)<1?YL:'#fff','middle',800,LN);if(!same&&(!m||i%2==0||Math.abs(v-o)>30))s+=T(p[0],yy(o)+(up?z+6:-8),pc(o)+'%',z,YL,'middle',800,LN)});
  const E=L[1][n0-1],z=m?12:17;s+=T(E[0]+(m?6:14),yy(158)+4,'YoY',z,YL,'start')+T(E[0]+(m?6:14),yy(158)+4+z*1.3,pc(E[1])+'%',z+4,YL,'start')+T(x(n0)+(m?0:8),y(28),'제품',z,YL,'start')+T(x(n0)+(m?0:8),y(28)+z*1.3,'58',z+4,YL,'start');
  return{s:s+HL(4,b,W-rm,b,'#fff',1.5),h}},[['회사 매출 YoY','#fff'],['제품 매출과 YoY',YL],['기술료 매출',PU]]);
 /* 키차트: 분기 제품 매출 = 전 분기 + 늘어난 몫, 위 띠는 약이 들어온 때 */
 const k0=qi('1Q24'),key=A.put(W=>{const m=W<500,h=m?348:372,n=12,g=(W-8)/n,x=i=>4+g*i,z=m?12:18,t=m?52:58,b=h-(m?24:30),y=sc(0,66,t+(m?46:54),b);let s='';
  [[0,4,m?'알킨디 등':'알킨디 등','#3b4a57','#fff'],[4,8,m?'인크렐렉스·갈진':'인크렐렉스·갈진 추가',BL,INK],[8,9,m?'':'데스모다',GN,INK],[9,12,m?'헤만지올':'헤만지올 추가',YL,INK]].forEach(([a,c,nm,cl,tc])=>{s+=R(x(a)+1,8,x(c)-x(a)-2,m?26:32,cl)+(nm?T((x(a)+x(c))/2,m?25:30,nm,m?12:(a==8?14.5:17),tc):'');if(a)s+=HL(x(a),44,x(a),b,cl,1.5,'4 5')});
  if(m)s+=T(x(8.5),48,'데스모다',11.5,GN);
  for(let i=0;i<11;i++){const q=k0+i,v=pr(q),p=pr(q-1),w=g*.8,X=x(i)+g*.1,lo=Math.min(v,p),e=i==10,tp=dt(ql(q)+row('제품 매출',f(v)+' mil USD',YL)+row('전 분기보다',(v>=p?'+':'−')+f(Math.abs(v-p))+' mil USD',YL));
   s+=R(X,y(lo),w,b-y(lo),i>8?'#c79a00':i>3?'#3f6f9f':'#4b5a67',tp)+(v>p?R(X,y(v),w,y(p)-y(v),YL,tp):'')+T(X+w/2,y(v)-(m?5:7),pc(v),e?z+4:z,'#fff')+T(X+w/2,y(v)-(m?(e?21:19):(e?30:27)),sg(v-p),e?z+4:z,v>=p?YL:OR)+T(X+w/2,h-6,ql(q),m?10.8:15.5,e?YL:'#fff','middle',700)}
  const X=x(11)+g*.1,w=g*.8;s+=dash(X,y(60),w,b-y(60),BL)+R(X,y(55),w,b-y(55),OR,` fill-opacity=".5"`+dt('4Q26 예상'+row('회사 전망 하한','55 mil USD(계산)',OR)+row('증권사 평균','60 mil USD',BL)))+T(X+w/2,y(60)-(m?5:7),'60',z+1,BL)+T(X+w/2,y(55)+(m?16:22),'55',z+1,'#fff')+T(X+w/2,y(60)-(m?21:28),'예상',m?11.5:16,BL)+T(X+w/2,h-6,'4Q26',m?10.8:15.5,BL,'middle',700);
  return{s:s+HL(4,b,W-4,b,'#fff',1.5),h}},[['전 분기보다 늘어난 매출',YL],['증권사 예상',BL],['회사 전망 하한',OR]]);
 /* YoY 를 만든 것 %p */
 const Q=[...Array(11)].map((_,i)=>k0+i),HM=[71,89],cn=Q.map(q=>{const p=rv(q-4),P=(pr(q)-pr(q-4))/p*100;return[(rv(q)/p-1)*100,P,(li(q)-li(q-4))/p*100]}),NM=[['회사 매출 YoY','#fff','%'],['제품 매출',YL,'%p'],['기술료',PU,'%p']];
 const dec=A.put(W=>{const m=W<500,h=m?350:392,l=m?4:130,g=(W-l-4)/11,z=m?12:17,lb=m?15:22,u=(h-(m?22:28)-lb*6-(m?26:6))/427;let s='';const z0=lb+(m?12:2)+158*u,z1=z0+24*u+lb*2+(m?14:0)+158*u,z2=z1+lb+4+41*u;
  s+=R(l+g*10,0,g,h,'#1f2a34');Q.forEach((q,i)=>s+=T(l+g*(i+.5),h-5,ql(q),m?10.8:15.5,i==10?YL:'#fff','middle',700));
  NM.forEach((r,j)=>{const zb=[z0,z1,z2][j];s+=T(4,m?[12,z0+24*u+lb+13,z2-8][j]:zb-6,r[0],m?13:17,r[1],'start')+HL(l,zb,W-4,zb,'#50606e',1);
   cn.forEach((c,i)=>{const v=c[j],b=Math.abs(v)*u,X=l+g*i+g*.14,w=g*.72;if(j==2&&Math.abs(v)<.5)return;s+=R(X,v>=0?zb-b:zb,w,Math.max(1,b),r[1],dt(ql(Q[i])+row(r[0],sg(v)+r[2],r[1])));
    if(j==1&&i==10){const M=80*u;s+=R(X,zb-M,w,M,OR,dt('3Q26 헤만지올(계산)<br>+71~89%p'))+T(X+w/2,zb-M/2+(m?4:6),m?'71~89':'71~89',m?10.5:16,INK)}
    s+=T(X+w/2,v>=0?zb-b-5:zb+b+z*.95,j?sg(v):pc(v)+'%',i==10?z+(m?1:4):z,r[1],'middle',800,LN)})});
  return{s,h}},[['제품 매출',YL],['그 가운데 헤만지올(계산)',OR],['기술료',PU]]);
 /* 약별 환자 수 */
 const pt=A.put(W=>{const m=W<500,h=m?356:392,l=m?6:176,r=m?66:118,x=sc(24.9,26.8,W-r,l),X=v=>l+(W-r-l)*(v-24.9)/(26.8-24.9),yr=(a,b)=>a+(b-.5)/12;const hh=(h-(m?22:28))/3;let s='';
  [['인크렐렉스',YL,[[24,12,67],[25,3,81],[25,8,100],[25,11,100],[26,6,102]],120,'26년 말 목표 120명'],['알킨디·킨디비',BL,[[25,8,500],[26,3,600],[26,8,600]],1000,'목표 1,000명'],['갈진',GN,[[25,11,200],[26,3,300]],600,'목표 600명']].forEach(([nm,c,P,G,gt],j)=>{const t=hh*j,zb=t+hh-8,y=sc(0,G*1.02,t+(m?40:26),zb);
   s+=HL(l,zb,W-4,zb,'#50606e',1)+HL(l,y(G),W-4,y(G),c,2,'6 5')+T(W-4,y(G)-6,gt,m?12:16,c,'end')+(m?T(6,t+15,nm,14,c,'start'):T(4,t+hh*.55,nm,19,c,'start'));
   const q=P.map(p=>[X(yr(p[0],p[1])),y(p[2]),p]);s+=PT('M'+q.map(p=>p[0]+' '+p[1]).join('L'),c,3.5)+q.map((p,i)=>`<circle cx="${p[0]}" cy="${p[1]}" r="5" fill="${c}"${dt(`20${p[2][0]}년 ${p[2][1]}월`+row(nm,p[2][2]+'명',c))}/>`+(i==q.length-1?T(p[0]+12,p[1]+(m?16:14),p[2][2]+'명',m?16:22,c,'start'):T(p[0],p[1]+(m?17:22),p[2][2],m?12.5:16,c,'middle',800,LN))).join('')});
  [[24,12],[25,3],[25,6],[25,9],[25,12],[26,3],[26,6],[26,9]].forEach(([a,b],i)=>{if(!m||i%2)s+=T(X(yr(a,b)),h-5,`${a}.${String(b).padStart(2,'0')}`,m?12:15.5,'#fff','middle',700)});return{s,h}});
 /* 재고 */
 const c0=qi('4Q19'),iv=[.380,1.726,1.709,1.699,1.242,1.348,1.242,.334,.550,.510,.531,.481,.557,.437,.816,1.051,.911,2.318,2.068,1.938,15.232,13.621,23.791,16.855,15.419,14.467,10.143,11.082],cg=[0,0,0,0,0,0,0,.654,0,.849,2.745,1.201,2.138,1.958,2.315,2.625,3.683,2.959,3.448,4.022,5.171,7.421,7.004,14.604,8.181,9.531,12.176,13.624],pad=[...Array(c0)].map(()=>null);
 const inv=A.inv({rv:S.rev,inv:[...pad,...iv.map(v=>v*1e6)],mo:[...pad,...iv.map((v,i)=>cg[i]?v/cg[i]*3:null)],a0:c0,name:'재고'});
 /* 2026년 전망 상향 */
 const gd=A.put(W=>{const m=W<500,h=m?330:372,D=['26.03','26.05','26.08','26.11'],V=[110,120,145,175],E=['30% 이상','30% 초과','35% 초과','40% 초과'],g=(W-8)/5,b=h-(m?64:76),y=sc(0,196,24,b);let s='';
  D.forEach((d,i)=>{const X=4+g*i+g*.12,w=g*.76,p=V[i-1];s+=R(X,y(V[i]),w,b-y(V[i]),i?'#c79a00':YL,dt('20'+d+row('2026년 매출 전망',V[i]+' mil USD 초과',YL)+row('조정 EBITDA 마진',E[i],GN)))+(p?R(X,y(V[i]),w,y(p)-y(V[i]),YL)+T(X+w/2,y(V[i])+(y(p)-y(V[i]))+(m?15:20),'+'+(V[i]-p),m?12:18,INK):'')+T(X+w/2,y(V[i])-7,V[i]+'+',m?17:24,'#fff')+T(X+w/2,b+(m?21:26),d,m?13:17,i==3?YL:'#fff','middle',700)+T(X+w/2,b+(m?44:54),E[i].replace(m?' ':'\u0000',''),m?12:18,GN)});
  const X=4+g*4+g*.12,w=g*.76;s+=dash(X,y(180),w,b-y(180),BL)+T(X+w/2,y(180)-7,'180',m?17:24,BL)+T(X+w/2,b+(m?21:26),'26.12',m?13:17,BL,'middle',700)+T(X+w/2,(y(180)+b)/2-(m?2:4),'증권사',m?13:18,BL)+T(X+w/2,(y(180)+b)/2+(m?15:20),'예상',m?13:18,BL);
  return{s:s+HL(4,b,W-4,b,'#fff',1.5),h}},[['2026년 매출 전망',YL],['조정 EBITDA 마진 전망',GN]]);
 return sec('작은 약을 사서 약국 한 곳으로 모으는 회사',A.old('biz','헤만지올 환자당 매출, 인수 전과 뒤'))
 +sec('1Q26 40%는 기술료가 빠진 값, 제품은 73%',box('분기 매출과 YoY','mil USD',bd+nt('제품 매출은 로열티 포함. 기술료는 약 권리를 넘기고 받은 한 번뿐인 매출, 2026년은 0')))
 +sec('헤만지올이 들어오자 두 분기 만에 두 배',A.key('분기 제품 매출과 약이 들어온 때','mil USD',key+nt('55는 계산. 2026년 전망 175 초과에서 9개월 매출 120을 뺀 값'),'분기마다 5 mil USD씩만 더 늘어도 2027년 예상 287 넘음(계산)')
  +box('회사 매출 YoY를 만든 몫, 제품과 기술료','%p',dec+nt('헤만지올은 계산. 연 환자 8,000명에 환자당 순가격 8,000~10,000 USD를 곱한 분기 값에서 1년 전 매출 0을 뺀 몫, 회사는 비공개')))
 +sec('환자 수보다 값이 끌어올린 성장',box('약별 치료 중인 환자 수와 회사 목표','명',pt+nt('회사가 콜에서 밝힌 대략의 숫자. 3Q26부터 환자 수 비공개'))+who([['프로프라놀롤 복제약',GR,'헤만지올의 싼 대체재','어른용 물약을 아기에게 처방, 알코올·당 포함 제품도 있음','헤만지올 특허는 2028년 10월 만료'],['뉴로크린',BL,'크레네시티, 부신 희귀병 새 약','3Q26 매출 211 mil USD','알킨디 환자와 겹침, 스테로이드 용량을 줄이는 약'],['뉴렐리스',OR,'발토코, 코에 뿌리는 발작약','2025년 매출 311 mil USD, 하모니가 인수 계약','2027년 4월 출시할 리버반트의 상대'],['일반 아연',GN,'갈진 대신 먹는 보충제','아연으로 치료하는 윌슨병 환자 약 800명','갈진은 그 가운데 약 300명']]))
 +sec('재고 2.4개월 치, 같은 분기 평균은 2.0',box('분기 매출과 재고, 재고 개월수',A.u(A.cv(S.rev))[1]+', 막대는 개월수',inv+nt('재고는 1년 새 34% 줄고 매출은 158% 늘어남. 4Q24부터는 인크렐렉스 인수로 받은 재고 포함. 개월수는 3Q21부터, 4Q21 제외. 그 전은 판매가 거의 없음')))
 +sec('여덟 달 동안 전망 세 번 상향',box('회사가 낸 2026년 매출과 조정 EBITDA 마진 전망','mil USD',gd))
 +sec('4Q26은 3Q26만큼만 팔아도 전망 초과',A.old('now','4Q26 회사 전망과 증권사 예상'))
 +sec('기술료가 끊긴 뒤 제품 매출 따라 상승',A.old('price','주가·영업이익·PSR'))
 +A.why()};

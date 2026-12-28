/* 클라우드플레어: 이미 쓰는 고객이 얼마나 더 쓰나, 12월 AI 계약 뒤에도 이어지나 */
PG['us:NET']=A=>{const{S}=A,PH=q=>innerWidth<600?qi('4Q22'):qi(q),LN=' class="ln"',sec=(t,b)=>`<div class="sec">${t}</div>`+b,box=(h,u,b)=>`<section><h2>${h}${u?` <small>(${u})</small>`:''}</h2>${b}</section>`,nt=t=>`<div class="nt">${t}</div>`,
 who=L=>`<div class="who" style="margin-top:4px">${L.map(w=>`<div style="--c:${w[1]}"><b>${w[0]}</b><i>${w[2]}</i><p>${w[3]}</p><p>${w[4]}</p></div>`).join('')}</div>`,N=S.rev.length,E=A.li(S.rev),yoy=V=>V.map((v,i)=>N0(v)||N0(V[i-4])?null:(v/V[i-4]-1)*100),RY=yoy(S.rev),at=(q,V)=>{const r=Array(N).fill(null),s=qi(q);V.forEach((v,i)=>r[s+i]=v);return r};
 /* 막대 하나짜리: 막대 위 값 */
 const bars=(V,q0,H,c,F,u,nm)=>A.qt({n:E+1,a0:PH(q0),draw:(a,b,W)=>{a=Math.max(a,qi(q0));const g=grd(W,a,b),h=g.m?H[1]:H[0],y=sc(0,Math.max(...cut(V,g).filter(v=>!N0(v))),g.m?26:34,h-8);let s='';const tx=[];for(let i=a;i<=b;i++)if(!N0(V[i]))tx.push(F(V[i]));const z=fit(g.m?14:18,g.sw*.76,tx);for(let i=a;i<=b;i++){const v=V[i];if(N0(v))continue;const k=c(i);s+=HB(i,g.x(i)-g.sw*.42,y(v),g.sw*.84,y(0)-y(v),k)+T(g.x(i),y(v)-7,F(v),z,k,'middle',800,LN)}
  return{s:s+HL(6,y(0),W-6,y(0),'#9fb0bd',1.2),h,tip:i=>N0(V[i])?ql(i):`${ql(i)}<br>${nm} ${F(V[i])}${u}`}}});
 const key=bars(S.net,'3Q19',[380,300],i=>i>=qi('3Q25')?YL:BL,v=>Math.round(v)+'','곳','1년 순증'),
 avg=bars(S.avg,'1Q22',[290,250],()=>GN,v=>Math.round(v/10)+'','만 USD','1곳당 연환산 매출');
 /* 매출 YoY = 기존 고객이 더 쓴 몫 + 새 고객 몫 */
 const L=[['기존 고객이 더 쓴 몫',YL,i=>S.nrr[i]-100],['새 고객·유료 전환 몫',BL,i=>Math.round(RY[i])-S.nrr[i]+100]],
 dec=A.qt({n:E+1,a0:PH('3Q19'),lg:L.map(l=>[l[0],l[1]]),draw:(a,b,W,off)=>{a=Math.max(a,qi('3Q19'));const g=grd(W,a,b),h=g.m?310:360,Q=L.filter(l=>!off.has(l[0]));let hi=1;for(let i=a;i<=b;i++)hi=Math.max(hi,Q.reduce((p,q)=>p+q[2](i),0));const y=sc(0,hi,34,h-8);let s='';for(let i=a;i<=b;i++){if(N0(S.nrr[i]))continue;let p=0;Q.forEach(q=>{const v=q[2](i),H=y(p)-y(p+v),t=pc(v),z=Math.min(g.m?13:18,Math.max(8,H-2));s+=HB(i,g.x(i)-g.sw*.43,y(p+v),g.sw*.86,H,q[1])+(g.sw<17&&(b-i)%2?'':T(g.x(i),y(p+v/2)+z*.36,t,z,INK));p+=v});const t=pc(p);if(!(g.sw<17&&(b-i)%2))s+=T(g.x(i),y(p)-8,t,fit(g.m?14:18,g.sw*.8,[t]),'#fff','middle',800,LN)}
  return{s:s+HL(6,y(0),W-6,y(0),'#9fb0bd',1.2),h,tip:i=>N0(S.nrr[i])||N0(RY[i])?ql(i):ql(i)+Q.map(q=>row(q[0],pc(q[2](i))+'%p',q[1])).join('')}}});
 /* 선 여러 개: 첫 값과 끝 이름·값 */
 const lines=(P,q0,H,o={})=>{const pad=innerWidth<600?1.6:o.pad??6;return A.qt({n:E+1+Math.ceil(pad),a0:PH(q0),lab:i=>i>E?'':ql(i),lg:P.map(p=>[p[0],p[2]]),draw:(a,b,W,off)=>{a=Math.max(a,qi(q0));const g=grd(W,a,b),m=g.m,h=m?H[1]:H[0],e=Math.min(b,E),Q=P.filter(p=>!off.has(p[0])),V=Q.flatMap(p=>p[1].slice(a,e+1)).filter(v=>!N0(v)),lo=Math.min(0,...V)*1.3,y=sc(lo,Math.max(1,...V),m?26:32,h-16),z=m?13:18,vz=m?12:15.5;let s='',D=[],B=[];
   s+=HL(6,y(0),W-6,y(0),'#6b7884',1.2,lo<0?'5 5':'');for(const p of Q){let d='',l=null;for(let i=a;i<=e;i++){const v=p[1][i];if(N0(v))continue;d+=(d?'L':'M')+g.x(i)+' '+y(v);l=i}if(l==null)continue;s+=PT(d,p[2],p[3]?(m?4:6):(m?2.6:3.8));for(let i=a;i<=l;i++)if(!N0(p[1][i]))s+=`<circle class="hl" data-k="${i}" data-f="${p[2]}" cx="${g.x(i)}" cy="${y(p[1][i])}" r="${p[3]?4:3}" fill="${p[2]}"/>`;D.push([y(p[1][l])+6,p,l])}
   /* 값 라벨: 해마다 3분기와 최근 4분기는 꼭, 나머지는 자리가 빌 때만. 선과 다른 숫자를 피해 위아래로 */
   const at2=(p,X)=>{const k=(X-g.x(a))/(g.x(a+1)-g.x(a))+a,i=Math.max(a,Math.min(e-1,Math.floor(k))),u=p[1][i],v=p[1][i+1];return N0(u)||N0(v)?null:y(u+(v-u)*Math.max(0,Math.min(1,k-i)))},
   hit=(X,Y,w)=>{let c=0;for(const q of B)if(Math.abs(q[0]-X)<(q[2]+w)/2+2&&Math.abs(q[1]-Y)<vz+1)c+=60;for(const p of Q)for(const dx of[-w/2,-w/4,0,w/4,w/2]){const u=at2(p,X+dx);if(u!=null&&u>Y-vz*.82-3&&u<Y+4)c+=6}return Y>h-1||Y<vz?c+99:c},J=[];
   Q.forEach(p=>{for(let i=a;i<e;i++)if(!N0(p[1][i]))J.push([i%4==2||i>e-4?0:1,-i,p,i])});J.sort((q,r)=>q[0]-r[0]||q[1]-r[1]);
   J.forEach(([k,_,p,i])=>{const t=pc(p[1][i]).replace('-','−'),w=t.length*vz*.6,X=g.x(i),Y=y(p[1][i]);let c=null;for(const dy of[-9,vz+7,-14,vz+12,-20,vz+18,-27,vz+25,-35,vz+33]){const n=hit(X,Y+dy,w)+Math.abs(dy)/12;if(!c||n<c[0])c=[n,Y+dy]}if(k&&c[0]>3)return;B.push([X,c[1],w]);s+=T(X,c[1],t,vz,p[2],'middle',800,LN)});
   D.sort((q,r)=>q[0]-r[0]);for(let i=1;i<D.length;i++)D[i][0]=Math.max(D[i][0],D[i-1][0]+z+5);const ov=D.length?D.at(-1)[0]-(h-4):0;if(ov>0)for(let i=D.length-1;i>=0;i--)D[i][0]=Math.min(D[i][0],i==D.length-1?h-4:D[i+1][0]-z-5);
   D.forEach(([Y,p,l])=>s+=T(g.x(l)+(m?8:13),Y,(m?'':(p[4]||p[0])+' ')+pc(p[1][l])+'%',z,p[2],'start',800,m?LN:''));return{s,h,tip:i=>i>E?'':ql(i)+Q.map(p=>N0(p[1][i])?'':row(p[0],pc(p[1][i])+'%',p[2])).join('')}}})};
 const mar=lines([['GPM',S.gmp,BL],['조정 OPM',S.aop,YL,1],['잉여현금흐름률',S.fcm,GN]],'3Q18',[390,340]);
 /* 남은 계약액: 12월 계약은 발표액 */
 const RP=at('3Q19',[.19,.22,.23,.27,.34,.38,.44,.48,.55,.62,.69,.76,.83,.91,.96,1.04,1.08,1.24,1.34,1.42,1.5,1.69,1.86,1.98,2.14,2.5,2.54,2.73,2.88]),R1=v=>f(v,1),
 rpo=A.qt({n:E+2,a0:PH('3Q19'),lab:i=>i>E?'26.12':ql(i),lg:[['분기 말 남은 계약',BL],['12월 AI 기업 계약',YL]],draw:(a,b,W,off)=>{a=Math.max(a,qi('3Q19'));const g=grd(W,a,b),h=g.m?300:340,y=sc(0,b>E&&!off.has('12월 AI 기업 계약')?11.6:3.2,g.m?20:26,h-8),z=fit(g.m?13:18,g.sw,['2.9']);let s='';
  for(let i=a;i<=Math.min(b,E);i++)s+=HB(i,g.x(i)-g.sw*.42,y(RP[i]),g.sw*.84,y(0)-y(RP[i]),BL)+T(g.x(i),y(RP[i])-6,RP[i].toFixed(1),z,BL,'middle',800,LN);
  if(b>E){const i=E+1,x=g.x(i),w=g.sw*.84;s+=HB(i,x-w/2,y(2.88),w,y(0)-y(2.88),BL)+T(x,y(1.44)+z*.3,'2.9',z*.8,INK);if(!off.has('12월 AI 기업 계약'))s+=HB(i,x-w/2,y(11.53),w,y(2.88)-y(11.53),YL)+T(x,y(7.2)+z*.3,'8.6',z*.8,INK)+T(x-w/2-10,y(10)+6,g.m?'AI 기업 1곳, 7년':'미국 AI 기업 한 곳과 7년 계약',g.m?14:20,YL,'end',800,LN)}
  return{s:s+HL(6,y(0),W-6,y(0),'#9fb0bd',1.2),h,tip:i=>i>E?'2026년 12월'+row('3Q26 말 남은 계약','2.9 bil USD',BL)+row('12월 AI 기업 계약','8.6 bil USD',YL):ql(i)+row('남은 계약',RP[i].toFixed(1)+' bil USD',BL)}}});
 /* 경쟁사 매출 YoY */
 const AK=yoy(at('3Q18',[669.6,713.4,706.5,705.1,709.9,772.1,764.3,794.7,792.8,846.3,842.7,852.8,860.3,905.4,903.6,903.3,881.9,927.8,915.7,935.7,965.5,995,987,979.6,1004.7,1019.9,1015.1,1043.5,1054.6,1094.9,1073.6,1099.7,1122])),
 FS=yoy(at('3Q18',[36.8,40.8,45.6,46.2,49.8,58.9,62.9,74.7,70.6,82.6,84.9,85,86.7,97.7,102.4,102.5,108.5,119.3,117.6,122.8,127.8,137.8,133.5,132.4,137.2,140.6,144.5,148.7,158.2,172.6,173,183.3,190.2])),
 ZS=yoy(at('3Q18',[63.3,74.3,79.1,86.1,93.6,101.3,110.5,125.9,142.6,157,176.4,197.1,230.5,255.6,286.8,318.1,355.5,387.6,418.8,455,496.7,525,553.2,592.9,628,647.9,678,719.2,788.1,815.8,850.5,898.2,949.3])),
 riv=lines([['클라우드플레어',RY,YL,1],['지스케일러',ZS,PU],['패스틀리',FS,GN],['아카마이',AK,OR]],'3Q19',[395,340]);
 return sec('웹사이트 앞에서 해커를 막고 빨리 전달',A.old('biz','웹사이트와 이용자 사이에 서서 지켜 주는 망'))
 +sec('3Q26 매출 증가분의 44%는 협력사 판매',A.old('brk'))
 +sec('3년간 600~740곳이던 순증이 997곳으로',A.key('연 10만 달러 이상 쓰는 고객, 1년 동안 늘어난 수','곳',key,'3Q26 말 이런 고객은 모두 5,006곳, 1년 전 4,009곳'))
 +sec('빨라진 12%p 중 11은 이미 쓰던 고객',box('매출 YoY를 만든 몫, 기존 고객과 새 고객','%p, 막대 위는 매출 YoY',dec+nt('순유지율(1년 전부터 쓰던 고객의 지출 변화)로 계산, 4Q24 27%와 3Q26 39% 비교. 인수 3건은 매출 영향이 작다고 공시, 1년 전도 31% 성장이라 낮은 기저 아님'))+box('연 10만 달러 이상 고객 1곳당 연매출','만 USD, 계산',avg)+box('새로 커지는 제품과 계약 네 가지','',who([['한도 약정',YL,'금액만 약속하고 제품은 골라 씀','새 연간 계약액 중 몫, 3Q24 10%에서 4Q25 20%','AI 회사 한 곳: 2024년 14(1년), 2025년 85 mil USD(2년)'],['개발자용 서버',BL,'프로그램을 망 위에서 바로 실행','2025년 연환산 매출 137% 증가','이용 개발자 1,000만 명, 3개월 전 740만 명'],['크롤당 과금',GN,'AI가 글을 읽을 때 사이트에 값을 냄','3Q26 첫 매출, 금액은 아직 소액','2027년 1월 고객 사이트 전체로 확대 예정'],['직원 보안망',PU,'회사 직원의 접속을 지켜 줌','2025년 연환산 매출 43% 증가','공식 요금 1인당 월 7달러. 지스케일러와 경쟁']])))
 +sec('12월 계약 하나가 남은 계약 전체의 3배',box('앞으로 매출이 될 남은 계약액','bil USD',rpo+nt('매출 인식은 3Q27부터. 2027년 예상 성장률 40% 중 9~14%p가 이 계약 몫으로 계산, 나머지는 26~31%p'))+box('GPM·조정 OPM·잉여현금흐름률','%',mar+nt('조정 OPM은 주식 보상·구조조정 비용 제외. GPM 하락은 무료 고객의 유료 전환과 개발자 제품 탓, AI 전용 설비에 2.3 bil USD 추가 투자')))
 +sec('아카마이가 6% 클 때 39% 성장',box('같은 고객을 다투는 네 회사의 분기 매출 YoY','%',riv)+box('경쟁사 규모와 겹치는 곳','',who([['아카마이',OR,'미국, 웹 전송망을 처음 만든 회사','3Q26 매출 1.1 bil USD, 전송은 3% 감소','영상·대기업에 강함. AI 회사용 설비 계약도 따내 정면 경쟁'],['지스케일러',PU,'미국, 직원 접속을 지키는 보안 회사','최근 분기 매출 949 mil USD','회사 직원용 보안망에서 경쟁. 웹사이트 전송은 안 함'],['패스틀리',GN,'미국, 개발자용 웹 전송망','3Q26 매출 190 mil USD','하는 일이 가장 비슷하지만 규모는 4분의 1'],['아마존 클라우드프런트',BL,'미국, 아마존 클라우드의 전송 서비스','매출은 따로 공개하지 않음','아마존 서버를 쓰는 회사에 묶어 팖. 서버 임대에서도 경쟁']])))
 +sec('4Q26 전망 42%, 새 AI 계약은 빠진 숫자',A.old('now','4Q26 매출 전망'))
 +sec('5월 하루 −24%, 12월엔 사상 최고가',A.old('price','주가·영업이익·PSR'))
 +A.why()};

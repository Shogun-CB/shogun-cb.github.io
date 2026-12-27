/* 아센디스: 요비패스 새 환자가 분기 1,000명 넘게 이어지나 */
PG['us:ASND']=A=>{const S=A.S,LN=' class="ln"',C=A.cur=='USD'?'USD':'EUR',sec=(t,b)=>`<div class="sec">${t}</div>`+b,box=(h,u,b)=>`<section><h2>${h}${u?` <small>(${u})</small>`:''}</h2>${b}</section>`,who=L=>`<div class="who">${L.map(w=>`<div style="--c:${w[1]}"><b>${w[0]}</b><i>${w[2]}</i><p>${w[3]}</p><p>${w[4]}</p></div>`).join('')}</div>`,
 M=k=>A.cv(S[k]).map(v=>N0(v)?null:v/1e6),nx=(x,y,L,z,c)=>L.map((t,i)=>T(x,y+i*z*1.25,t,z+(i==L.length-1?2:0),c,'start',800,LN)).join('');
 /* 키차트: 분기 매출 막대, 누적 처방 환자, 추정 환자 70,000명 = 칸 70개 */
 const yo=M('yo'),e=A.li(S.yo),q0=qi('1Q24'),PA={'1Q25':1750,'2Q25':3100,'3Q25':4250,'4Q25':5300,'1Q26':6300,'2Q26':7300,'3Q26':8300},EST=['2Q26','3Q26'],K=v=>String(v).replace(/(\d)(?=\d{3}$)/,'$1,');
 const key=A.put(W=>{const m=W<500,h=m?360:400,n=e-q0+1,z=m?11.5:17,g=(W-8)/n,by=m?204:250,mx=Math.max(...yo.slice(q0,e+1)),y=sc(0,mx,m?116:138,by),py=sc(1750,8300,m?30:40,m?94:112),x=i=>4+g*(i-q0+.5);let s='',P=[];
  for(let i=q0;i<=e;i++){const w=g*.8,cx=x(i),v=yo[i],l=ql(i),p=PA[l],H=by-y(v);if(p)P.push([cx,py(p),l,p]);
   s+=R(cx-w/2,y(v),w,H,YL,dt(l+row('요비패스 매출',f(v)+' mil '+C,YL)+(p?row('미국 누적 처방 환자',K(p)+(EST.includes(l)?'명 이상(계산)':'명'),BL):'')))+(H>z*1.4?T(cx,y(v)+z*1.15,f(v),z,INK):T(cx,y(v)-5,f(v),z,YL))+T(cx,by+(m?15:21),m&&i%4&&i!=e?l.slice(0,2):l,m?11:16,i==e?YL:'#fff','middle',700)}
  const ln=(a,d)=>`<path d="${a.map((p,i)=>(i?'L':'M')+p[0]+' '+p[1]).join('')}" fill="none" stroke="${BL}" stroke-width="${m?3:4}"${d?' stroke-dasharray="6 5"':''}/>`,ne=P.findIndex(p=>EST.includes(p[2]));s+=ln(P.slice(0,ne))+ln(P.slice(ne-1),1);
  P.forEach(p=>{const est=EST.includes(p[2]);s+=`<circle cx="${p[0]}" cy="${p[1]}" r="${m?3:5}" fill="${est?'#161d25':BL}" stroke="${BL}" stroke-width="2"/>`+T(p[0]-(m?3:6),p[1]-(m?7:11),(m?(p[3]/1000).toFixed(1)+'천':K(p[3]))+(est?'+':''),m?11.5:18,BL,'middle',800,LN)});
  s+=T(4,m?16:24,'미국 누적 처방 환자(명)',m?13:18,BL,'start')+T(4,y(0)-(m?62:84),'분기 매출(mil '+C+')',m?13:18,YL,'start');
  const c=m?14:35,rN=70/c,top=by+(m?42:58),cw=(W-8)/c,ch=m?15:24,done=8.3;s+=T(4,top-(m?7:9),'미국 추정 환자 70,000명',m?13:18,'#fff','start');
  for(let j=0;j<70;j++){const X=4+(j%c)*cw,Y=top+(j/c|0)*(ch+4),k=Math.max(0,Math.min(1,done-j));s+=R(X+1,Y,cw-3,ch,'#33424f',dt('한 칸 1,000명'))+(k?R(X+1,Y,(cw-3)*k,ch,BL,dt('처방받은 환자 8,300명 이상')):'')}
  const b=top+rN*(ch+4)+(m?13:17);s+=T(4,b,'처방 8,300명 이상',m?14:20,BL,'start')+T(W-4,b,'아직 처방 전 61,000명 안팎',m?14:20,'#fff','end');
  return{s:s+HL(4,by,W-4,by,'#fff',1.5),h:b+8}});
 /* 제품 매출 YoY 를 만든 몫 */
 const L3=[['yo','요비패스',YL],['sk','스카이트로파',BL],['yu','유비웰',GN]],dec=A.put((W,off)=>{const m=W<500,I=[];for(let i=q0;i<=e;i++)I.push(i);const h=m?320:380,z=m?11:16,g=(W-8)/I.length,b=h-(m?24:30),y=sc(-34,400,m?14:22,b);let s='';
  I.forEach((i,j)=>{const x=4+g*j+g*.08,w=g*.84,cx=x+w/2,p0=S.pr[i-4],V=L3.map(l=>((S[l[0]][i]||0)-(S[l[0]][i-4]||0))/p0*100),tot=(S.pr[i]/p0-1)*100,tp=dt(ql(i)+' 제품 매출 YoY '+pc(tot)+'%'+L3.map((l,k)=>Math.abs(V[k])<.05?'':row(l[1],(V[k]<0?'−':'+')+pc(Math.abs(V[k]))+'%p',l[2])).join(''));let u=0,dn=0;
   V.forEach((v,k)=>{if(Math.abs(v)<.4)return;const a=v>0?u:dn,Y=v>0?y(a+v):y(a),H=Math.abs(y(a+v)-y(a));s+=R(x,Y,w,H,L3[k][2],tp);if(H>8)s+=T(cx,Y+H/2+Math.min(z,H*.95)*.36,(v<0?'−':'')+pc(Math.abs(v)),Math.max(8,Math.min(z,H*.95)),INK);v>0?u+=v:dn+=v});
   s+=T(cx,y(Math.max(u,0))-(m?5:8),(tot<0?'−':'')+pc(Math.abs(tot))+'%',m?12:19,'#fff')+T(cx,h-(m?6:7),m&&i%4&&i!=e?ql(i).slice(0,2):ql(i),m?11:16,i==e?YL:'#fff','middle',700)});
  return{s:s+HL(4,y(0),W-4,y(0),'#fff',1.5),h}},[['요비패스',YL],['스카이트로파',BL],['유비웰',GN]]);
 /* 제품 매출과 연구·판매비, 한 번뿐인 수입 */
 const pr=M('pr'),ox=M('ox'),on=M('lc').map((v,i)=>N0(v)?null:v+(M('oi')[i]||0)),a1=qi('1Q22'),cst=A.put(W=>{const m=W<500,h=m?330:380,z=m?11.5:15.5,r=m?92:158,n=e-a1+1,g=(W-r-8)/n,b=h-(m?22:28),y=sc(0,Math.max(...pr.slice(a1,e+1))*1.04,16,b),x=i=>8+g*(i-a1+.5);let s='';const lp=V=>{let d='';for(let i=a1;i<=e;i++)d+=(i>a1?'L':'M')+x(i)+' '+y(V[i]);return d},B=[];
  for(let i=a1;i<=e;i++){s+=R(x(i)-g*.38,y(on[i]),g*.76,b-y(on[i]),PU,dt(ql(i)+row('기술료·허가권 매각',f(on[i]),PU)));if(on[i]>60&&!m)s+=T(x(i),b-6,f(on[i]),15,INK);if((e-i)%(m?4:2)==0)s+=T(x(i),h-5,ql(i),m?11:15,i==e?YL:'#fff','middle',700)}
  [[ox,OR,'연구·판매비'],[pr,YL,'제품 매출']].forEach(([V,c,nm],k)=>{s+=PT(lp(V),c,m?3:4.5);for(let i=a1;i<=e;i++){s+=`<circle cx="${x(i)}" cy="${y(V[i])}" r="${m?2.5:4.5}" fill="${c}"${dt(ql(i)+row(nm,f(V[i])+' mil '+C,c))}/>`;if(i<e&&(e-i)%(m?4:2)==0)B.push({x:x(i),y:y(V[i]),t:f(V[i]),c,dn:k?V[i]<ox[i]&&V[i]>60:V[i]<pr[i]})}s+=nx(x(e)+(m?8:14),y(V[e])+(k?0:-2),[nm,f(V[e])],m?13:18,c)});
  s+=(m?'':T(x(qi('4Q23')),y(on[qi('4Q23')])-6,'일본 계약금',14,PU))+T(x(qi('4Q24'))+(m?g*.4:0),y(on[qi('4Q24')])-6,m?'계약금 102':'노보 계약금',m?11:14,PU,m?'end':'middle')+nx(x(qi('2Q26'))+g*.46,y(130),m?['허가권','매각 182']:['허가권','매각'],m?11:15,PU);
  return{s:s+labs(B.sort((p,q)=>p.x-q.x),z,7)+HL(4,b,W-r,b,'#fff',1.5),h}},[['제품 매출',YL],['연구·판매비',OR],['한 번뿐인 수입(기술료·허가권)',PU]]);
 /* 왜소증 약: 복스조고와 유비웰, 달러 */
 const VX=[19.7,34.3,48.3,66.8,87.8,113.3,123.1,145.7,153,184,190,208,213.8,221.4,218.4,273.4,219.9,252.5,245],v0=qi('1Q22'),YU=[8.8,18],vox=A.put(W=>{const m=W<500,h=m?330:380,z=m?11.5:16,r=m?92:150,ex=1.7,n=VX.length+ex,g=(W-r-8)/n,b=h-(m?22:28),y=sc(0,290,16,b),x=j=>8+g*(j+.5),E=VX.length-1;let s='',B=[];
  s+=PT(VX.map((v,j)=>(j?'L':'M')+x(j)+' '+y(v)).join(''),OR,m?3:4.5);VX.forEach((v,j)=>{s+=`<circle cx="${x(j)}" cy="${y(v)}" r="${m?3:5}" fill="${OR}"${dt(ql(v0+j)+row('복스조고',pc(v)+' mil USD',OR))}/>`;if(j<E&&(!m||(E-j)%3==0||j==15))B.push({x:x(j),y:y(v),t:pc(v),c:OR,dn:j==16||j==14});if((E-j)%(m?4:2)==0)s+=T(x(j),h-5,ql(v0+j),m?11:15,j==E?YL:'#fff','middle',700)});
  s+=PT('M'+x(E-1)+' '+y(YU[0])+'L'+x(E)+' '+y(YU[1]),GN,m?3:4.5);YU.forEach((v,j)=>s+=`<circle cx="${x(E-1+j)}" cy="${y(v)}" r="${m?4:6}" fill="${GN}"${dt(ql(v0+E-1+j)+row('유비웰',v+' mil USD',GN))}/>`);B.push({x:x(E-1),y:y(YU[0]),t:'9',c:GN});
  const X=x(E)+g*1.35;s+=HL(X,y(200),X,b,PU,2.5,'6 5')+nx(X+(m?5:8),y(190),['27.2.4','먹는 약','FDA 결정'],m?12.5:17,PU)+nx(x(E)+(m?7:12),y(245)-6,['복스조고','245'],m?13:18,OR)+nx(X+(m?5:8),y(18)-(m?12:18),['유비웰','18'],m?13:18,GN);
  return{s:s+labs(B.sort((p,q)=>p.x-q.x),z,7)+HL(4,b,W-4,b,'#fff',1.5),h}});
 /* 2030년까지: 실제, 증권사 예상, 지금 속도, 회사 목표 */
 const cy=(Y,v)=>A.cur!='USD'?v:+Y>2026?v*A.cv(S.rev)[e]/S.rev[e]:A.cy(Y,v),sp=(2039-4*444.4)/6,l27=444.4+3*sp,pace=k=>{let t=0;for(let j=1;j<=4;j++)t+=l27+sp*(4*(k-1)+j);return t},
 YR0=[['2016',5,0],['2017',2,0],['2018',11,0],['2019',13,0],['2020',7,0],['2021',8,0],['2022',51,0],['2023',267,0],['2024',364,0],['2025',720,0],['2026',1380,1],['2027',2039,1],['2028',pace(1),2],['2029',pace(2),2],['2030',pace(3),2]].map(p=>[p[0],cy(p[0],p[1]),p[2]]),G30=cy('2030',5000),
 fut=A.put(W=>{const m=W<500,h=m?340:390,z=m?11:17,n=YR0.length,g=(W-8)/n,b=h-(m?24:30),y=sc(0,G30*1.12,m?14:18,b);let s='';const c=[YL,GN,BL],nm=['실제','증권사 예상','지금 속도(계산)'];
  YR0.forEach((p,j)=>{const x=4+g*j+g*.1,w=g*.8,k=p[2];s+=`<rect x="${x}" y="${y(p[1])}" width="${w}" height="${b-y(p[1])}" fill="${k?'#1b232c':c[0]}"${k?` stroke="${c[k]}" stroke-width="2.5" stroke-dasharray="7 5"`:''}${dt(p[0]+' '+nm[k]+'<br>'+f(p[1])+' mil '+C)}/>`+T(x+w/2,y(p[1])-(m?6:9),m&&p[1]>=1000?(p[1]/1000).toFixed(1)+'천':K(Math.round(p[1])),z,c[k])+T(x+w/2,h-(m?6:7),m?"'"+p[0].slice(2):p[0],m?12:17,'#fff','middle',700)});
  const X=4+g*(n-1);s+=HL(X-(m?4:10),y(G30),W-4,y(G30),OR,4)+T(W-4,y(G30)-(m?7:11),(m?'회사 목표 ':'2030년 회사 목표 ')+K(Math.round(G30)),m?13:19,OR,'end')+T(4,m?70:92,'실제',m?14:19,YL,'start')+T(4,m?90:120,'증권사 예상',m?14:19,GN,'start')+T(4,m?110:148,'분기마다 +'+pc(cy('2027',sp))+' 이어질 때(계산)',m?14:19,BL,'start');
  return{s:s+HL(4,b,W-4,b,'#fff',1.5),h}});
 return sec('사라진 호르몬을 채우는 희귀병 주사 세 가지',A.old('biz','희귀 호르몬병 주사를 파는 덴마크 제약사'))
 +sec('두 해 만에 매출의 79%가 요비패스',A.old('brk'))
 +sec('미국 추정 환자 중 처방은 아직 12%',A.key('요비패스 분기 매출과 미국 누적 처방 환자','',key+'<div class="nt">2·3Q26 환자는 회사가 밝힌 분기 1,000명 이상을 더한 최소치, 계산. 추정 환자는 회사 추정 7만~9만 명의 아래쪽</div>','새 환자가 분기 1,000명 아래로 줄면 2027년 48% 증가 예상도 흔들림'))
 +sec('가속은 진짜 판매, 증가율 정점은 2025년',box('제품 매출 YoY를 만든 몫, 기술료 제외','%p, 막대 위는 YoY',dec+'<div class="nt">3Q26 89%는 요비패스 76, 유비웰 8, 스카이트로파 5%p. 요비패스는 2026년 1월 가격 8% 인상 포함</div>')+box('제품 매출과 연구·판매비, 분기','mil '+C,cst+'<div class="nt">2Q26 영업이익 220 mil EUR 중 158은 심사 단축권을 판 돈. 빼면 62, 3Q26은 125</div>'))
 +sec('유비웰은 1위 복스조고의 14분의 1',box('왜소증 약 분기 매출, 두 회사','mil USD',vox)+who([['복스조고',OR,'미국 바이오마린, 매일 맞는 주사','2021년 11월 출시, 2025년 927 mil USD. 3Q26 YoY 12%','같은 아이가 대상. 유비웰은 주 한 번, 대신 2030년 5월까지 미국 매출 20%를 바이오마린에 지급'],['인피그라티닙',PU,'미국 브리지바이오, 매일 먹는 약','3상에서 위약보다 키가 연 1.7cm 더 자람','주사가 없는 첫 약이 될 수 있어 유비웰의 가장 큰 변수'],['에네보파라타이드',BL,'영국 아스트라제네카, 매일 맞는 주사','3상 24주 반응률 31%, 아직 미승인','요비패스와 같은 병. 요비패스는 26주 69%, 시험은 서로 다름'],['캔부파라타이드',GN,'미국 엠비엑스, 주 한 번 주사','2상 1년 연장 시험에 90% 잔류, 3상 단계','요비패스보다 덜 맞는 약. 출시까지 몇 년 남음']]))
 +sec('2027년 예상은 무난, 2030년 목표는 더 빨라야',box('연 매출, 실제·증권사 예상·회사 목표','mil '+C,fut+`<div class="nt">2027년 예상은 분기마다 ${pc(sp)} mil EUR씩 늘면 달성. 지난 네 분기 평균은 39. 회사 목표 5,000은 제품 매출, 2035년은 10,000</div>`))
 +sec('4Q26, 전 분기보다 46 늘어야 예상 충족',A.old('now','4Q26 매출 전망'))
 +sec('허가 지적에 한 주 −32%, 출시 뒤 두 배',A.old('price','주가·영업이익·PSR'))
 +A.why()};

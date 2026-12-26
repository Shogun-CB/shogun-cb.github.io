/* 글라우코스: 아이도즈가 멈춘 자리를 에피옥사가 얼마나 채우나 */
PG['us:GKOS']=A=>{const S=A.S,LN=' class="ln"',sec=(t,b)=>`<div class="sec">${t}</div>`+b,box=(h,u,b)=>`<section><h2>${h}${u?` <small>(${u})</small>`:''}</h2>${b}</section>`,who=L=>`<div class="who">${L.map(w=>`<div style="--c:${w[1]}"><b>${w[0]}</b><i>${w[2]}</i><p>${w[3]}</p><p>${w[4]}</p></div>`).join('')}</div>`;
 /* 선 차트: 점마다 값, 선 끝에 이름과 지금 값 */
 const LC=(W,lab,Q,o)=>{const m=W<500,h=m?(o.hm||270):(o.h||330),z=m?12:16,rm=m?(o.rm||84):(o.r||150),l=m?16:26,n=lab.length,x=i=>l+i*(W-l-rm)/(n-1),av=Q.flatMap(q=>q[2]).filter(v=>!N0(v)),hi=Math.max(...av,o.hi??-1e18),lo=Math.min(...av,o.lo??0),y=sc(lo,hi,30,h-32),F=o.f,B=[],E=[];let s=o.bg?o.bg(x,y,m):'';
  if(o.zero!=null)s+=HL(l-6,y(o.zero),W-rm+8,y(o.zero),'#8A97A3',1.5,'5 5');
  const st=Math.max(1,Math.ceil(n*(m?38:46)/(W-l-rm)));lab.forEach((t,i)=>{if((n-1-i)%st==0)s+=T(x(i),h-6,t,z-(m?1:0),i==n-1?YL:'#fff','middle',700)});
  Q.forEach(([nm,c,V,op={}])=>{const I=V.map((v,i)=>i).filter(i=>!N0(V[i])),e=I.at(-1);s+=PT(I.map((i,j)=>(j?'L':'M')+x(i)+' '+y(V[i])).join(''),c,m?3:4.5);
   I.forEach(i=>{const est=op.est===i;s+=`<circle cx="${x(i)}" cy="${y(V[i])}" r="${m?(n>12?2.5:4):(n>16?4:6)}" fill="${est?'#0f1419':c}" stroke="${c}" stroke-width="2"${dt(lab[i]+(est?' 전망':'')+row(nm,F(V[i])+(o.u||''),c))}/>`;if(i!=e&&!(op.s0&&i==I[0])&&(e-i)%(st>1&&m?st:Math.max(1,Math.ceil(n*30/(W-l-rm))))==0){const p=V[i-1],q=V[i+1];B.push({x:x(i),y:y(V[i]),t:F(V[i]),c,dn:op.dn||(!N0(p)&&!N0(q)&&V[i]<=q&&V[i]<=p)})}});if(op.left)s+=T(x(e)-10,y(V[e])-z*1.5,nm+' '+F(V[e]),z+1,c,'end');else E.push([x(e),y(V[e]),nm,F(V[e]),c,0,op.dy])});
  E.sort((a,b)=>a[1]-b[1]);const gp=z*2.7;E.forEach((p,i)=>{p[5]=Math.max(p[1]-z*.2,i?E[i-1][5]+gp:z+4)+(p[6]||0)});let ov=(E.at(-1)[5]+z*1.4)-(h-30);if(ov>0)for(let i=E.length-1;i>=0;i--){E[i][5]-=ov;ov=i?Math.max(0,E[i-1][5]+gp-E[i][5]):0}
  E.forEach(p=>s+=T(p[0]+(m?8:12),p[5],p[2],z,p[4],'start')+T(p[0]+(m?8:12),p[5]+z*1.2,p[3],z+3,p[4],'start'));
  return{s:s+labs(B.sort((a,b)=>a.x-b.x),m?11.5:14,7),h}};

 const mil=v=>pc(v/1e6),q0=qi('1Q25'),nw=qi('3Q26'),fin=qi('2Q27');
 /* 키차트: 새 제품 둘의 분기 매출, 오른쪽 빈 곳은 메디케어 제한이 걸린 뒤 */
 const key=A.put(W=>{const m=W<500,h=m?320:370,z=m?11.5:17,b=h-26,l=m?18:34,x=i=>l+(i-q0)/(fin-q0)*(W-l-(m?14:30)),y=sc(0,80e6,m?92:96,b);let s='';
  const X=x(qi('1Q27'))-(x(1)-x(0))*.72;s+=R(X,m?52:50,W-X,b-(m?52:50),'#1f2a35');
  [['1Q26','에피옥사','26.03 출시',OR,0],['3Q26','에피옥사','26.07 보험 코드',OR,0]].forEach(p=>{const c=x(qi(p[0]));s+=HL(c,m?44:50,c,b,p[3],2,'4 5')+T(c,z+2,p[1],z,p[3])+T(c,z*2.2+3,p[2],z,p[3])});
  s+=T((X+W)/2,z+2,'아이도즈',z,YL)+T((X+W)/2,z*2.2+3,m?'27.01 제한':'27.01 메디케어 제한',z,YL);
  const ln=(V,c,nm,a)=>{const I=[];for(let i=a;i<=nw;i++)if(!N0(V[i]))I.push(i);s+=PT(I.map((i,j)=>(j?'L':'M')+x(i)+' '+y(V[i])).join(''),c,m?3.5:5);I.forEach(i=>{s+=`<circle cx="${x(i)}" cy="${y(V[i])}" r="${m?4.5:7}" fill="${c}"${dt(ql(i)+row(nm,mil(V[i])+' mil USD',c))}/>`;if(i<nw)s+=T(x(i)-(m?9:16),y(V[i])-(m?8:11),mil(V[i]),z,c)});s+=T(x(nw)+(m?9:16),y(V[nw])+(m?2:0),nm,z,c,'start')+T(x(nw)+(m?9:16),y(V[nw])+z*1.3+(m?2:0),mil(V[nw]),z+4,c,'start')};
  ln(S.id,YL,'아이도즈',q0);ln(S.ep,OR,'에피옥사',q0);
  for(let i=q0;i<=fin;i++)if(!m||(i-q0)%2==0)s+=T(x(i),h-5,ql(i),z-(m?1:0),i==nw?YL:'#fff','middle',700);
  return{s:s+HL(l-14,b,W,b),h}});
 /* YoY 를 제품별 %p 로 쪼갬 */
 const c0=qi('1Q24'),P=[['미국 녹내장',YL,S.ug],['각막',OR,S.cn],['해외 녹내장',BL,S.og]],con=A.put(W=>{const m=W<500,h=m?320:370,z=m?11:16,n=nw-c0+1,g=(W-4)/n,b=h-(m?32:36),y=sc(0,64,24,b);let s='';
  for(let k=0;k<n;k++){const i=c0+k,X=2+g*k+g*.09,w=g*.82,R0=S.rev[i-4];let up=0,dn=0,tp=ql(i);const v=P.map(p=>(p[2][i]-p[2][i-4])/R0*100);tp+=row('매출 YoY',pct((S.rev[i]/R0-1)*100));P.forEach((p,j)=>tp+=row(p[0],f(v[j])+'%p',p[1]));
   P.forEach((p,j)=>{const t=v[j],r=Math.round(t);if(t>=0){const Y=y(up+t),H=y(up)-Y;s+=R(X,Y,w,H-1,p[1]);if(r>0)s+=T(X+w/2,Y+H/2+Math.min(z,H+1)*.34,r,Math.max(8,Math.min(z,H+1)),INK);up+=t}else{const Y=y(dn),H=y(dn+t)-Y;s+=R(X,Y+1,w,H,p[1]);dn+=t}});
   s+=T(X+w/2,y(up)-6,pct((S.rev[i]/R0-1)*100),z+(k==n-1?1:0))+(m&&(n-1-k)%2?'':T(X+w/2,h-5,ql(i),m?11:z-1,k==n-1?YL:'#fff','middle',700))+`<rect x="${X}" y="20" width="${w}" height="${b}" fill="transparent"${dt(tp)}/>`}
  return{s:s+HL(0,y(0),W,y(0)),h}},P.map(p=>[p[0],p[1]]));
 /* 미국 각막: 옛 약이 새 약으로 바뀜 */
 const PX=[15.1,16.7,17.9,18.8,15.4,17.9,20.3,21.4,17.7,17.2,3.2],EP=[0,0,0,0,0,0,0,0,0,11,53];
 const cor=A.put(W=>{const m=W<500,h=m?280:310,z=m?11:16,n=PX.length,g=(W-4)/n,b=h-26,y=sc(0,60,24,b);let s='';PX.forEach((p,k)=>{const i=c0+k,X=2+g*k+g*.09,w=g*.82,e=EP[k],d=dt(ql(i)+row('포트렉사',f(p)+' mil USD',PU)+(e?row('에피옥사','약 '+e+' mil USD',OR):'')),H=y(0)-y(p);s+=R(X,y(p),w,H,PU,d)+T(X+w/2,y(p/2)+Math.min(z,H)*.35,pc(p),Math.min(z,Math.max(8,H)),INK);if(e)s+=R(X,y(p+e),w,y(p)-y(p+e)-2,OR,d)+T(X+w/2,y(p+e/2)+z*.35,e,z,INK)+T(X+w/2,y(p+e)-6,pc(p+e),z);if(!m||(n-1-k)%2==0)s+=T(X+w/2,h-5,ql(i),m?11:z-1,k==n-1?YL:'#fff','middle',700)});return{s:s+HL(0,b,W,b),h}},[['에피옥사(2026년 출시)',OR],['포트렉사(판매 종료)',PU]]);
 /* 녹내장만 견줌 */
 const SG=[8.6,12.5,13.1,14.8,14.9,17.2,18.7,20.5,18.8,23.5,20,18.8,19.3,21.4,20.2,19,17.5,19.6,19.9,20.4,19.7,23.4,24.9],r0=qi('1Q21'),riv=A.put(W=>LC(W,SG.map((_,i)=>ql(r0+i)),[['글라우코스',YL,SG.map((_,i)=>(S.rev[r0+i]-S.cn[r0+i])/1e6)],['사이트',GN,SG]],{f:pc,u:' mil USD',h:310,hm:260}));
 /* 1년 전보다 늘어난 금액: 실적과 증권사 예상 */
 const d0=qi('1Q21'),DV=[];for(let i=d0;i<=nw;i++)DV.push([ql(i),(S.rev[i]-S.rev[i-4])/1e6,(S.rev[i]/S.rev[i-4]-1)*100]);DV.push(['4Q26',90,63,1],['1Q27',73,48,1],['2~4Q27',50,24,1]);
 const inc=A.put(W=>{const m=W<500,D=m?DV.slice(-14):DV,h=m?270:300,z=m?11:15,n=D.length,g=(W-(m?26:22))/n,b=h-30,y=sc(-3,96,m?40:44,b);let s='';D.forEach((d,k)=>{const X=2+g*k+g*.12,w=g*.76,e=d[3],Y=y(Math.max(0,d[1])),H=Math.abs(y(d[1])-y(0));s+=`<rect x="${X}" y="${Y}" width="${w}" height="${H}" fill="${e?'#0f1419':YL}" stroke="${YL}" stroke-width="${e?2:0}"${e?' stroke-dasharray="5 4"':''}${dt(d[0]+(e?' 증권사 예상':'')+row('늘어난 매출',pc(d[1])+' mil USD',YL)+row('YoY',pct(d[2])))}/>`+T(X+w/2,Y-6,pc(d[1]),z,YL);if(k>=n-(m?6:7))s+=T(X+w/2,Y-z*1.55-5,pct(d[2]),z,OR);if((n-1-k)%(m?3:4)==(m?0:0)||k==n-4)s+=(k==n-1?T(W-2,h-6,d[0],m?11:15,'#fff','end',700):(k==n-4&&m)||(n-1-k)%(m?3:4)==0?T(X+w/2,h-6,d[0],m?11:15,k==n-4?YL:'#fff','middle',700):'')});return{s:s+HL(0,y(0),W,y(0)),h}},[['1년 전보다 늘어난 분기 매출',YL],['YoY',OR]]);
 return sec('안약과 각막 벗기기를 대신하는 약 둘',A.old('biz','녹내장과 각막 병 환자의 눈에 약을 넣어 두는 미국 회사'))
 +sec('2년 새 두 배 된 녹내장, 1년 새 2.5배 된 각막',A.old('brk'))
 +sec('아이도즈가 멈춘 분기, 에피옥사가 이어받음',A.key('아이도즈와 에피옥사 분기 매출, 미국','mil USD',key,'에피옥사 53에서 정체 시 2027년 1 bil USD 목표 부담'))
 +sec('58% 성장, 아이도즈와 에피옥사가 반반',box('매출 YoY에 보탠 몫, 제품별','%p',con+'<div class="nt">2026년 미국 녹내장 증가분은 거의 전부 아이도즈. 늘어난 118 mil USD 중 스텐트는 5 mil USD</div>'))
 +sec('눈 하나 매출 17배, 환자는 아직 6분의 1',box('각막 약 분기 매출, 미국','mil USD',cor+'<div class="nt">눈 하나 매출은 포트렉사 약 4천, 에피옥사 6.5만~7만 USD. 3Q26 매출은 환산하면 눈 약 800개, 예전 분기 평균은 약 4,600개. 1Q26은 에피옥사 초기 매출 포함</div>'))
 +sec('수술 도구 맞수와 여섯 배로 벌어진 녹내장 매출',box('분기 매출, 글라우코스 녹내장과 사이트 사이언시스 전체','mil USD',riv)+who([['사이트 사이언시스',GN,'미국 회사, 막힌 길을 넓히는 수술 도구 옴니','3Q26 매출 25 mil USD','백내장 수술 때 스텐트 대신 쓰임'],['알콘',BL,'스위스 눈 전문 회사, 하이드러스 스텐트','2022년 이 스텐트를 만든 이반티스 인수','아이스텐트와 직접 경쟁, 녹내장 레이저도 판매'],['애브비 두리스타',PU,'미국 제약사의 녹내장 약 이식물','약 2천 USD, 약효 약 4개월, 눈마다 한 번','아이도즈보다 싸지만 다시 넣을 수 없음'],['에피온 에피스마트',OR,'미국 비상장 회사의 각막 약','약 800명 3상 시험을 2026년 6월 마침','에피옥사처럼 벗기지 않음, 승인 신청 준비 중']]))
 +sec('4Q26 뒤로는 감속, 2Q27부터 절반 속도 예상',A.old('now','매출 YoY, 4Q26과 1Q27은 증권사 예상')+box('늘어난 분기 매출과 YoY, 점선은 증권사 예상','mil USD',inc+'<div class="nt">2027년 예상이 낮은 이유: 새 약이 이미 들어간 비교 기준, 메디케어 아이도즈 제한, 회사 전망 1 bil USD에 맞춘 증권사. 2~4Q27은 분기 평균</div>'))
 +sec('최근 1년은 적자, 주가는 14개월 만에 3.7배',A.old('price','주가·영업이익·PSR'))
 +A.why()};

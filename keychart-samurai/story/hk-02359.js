/* 우시앱텍: 세 배로 늘린 비만약 재료 공장을 주문이 채우나 */
PG['hk:02359']=A=>{const S=A.S,LN=' class="ln"',sec=(t,b)=>`<div class="sec">${t}</div>`+b,box=(h,u,b)=>`<section><h2>${h}${u?` <small>(${u})</small>`:''}</h2>${b}</section>`,who=L=>`<div class="who">${L.map(w=>`<div style="--c:${w[1]}"><b>${w[0]}</b><i>${w[2]}</i><p>${w[3]}</p><p>${w[4]}</p></div>`).join('')}</div>`;
 /* 선 차트: 점마다 값, 선 끝에 이름과 지금 값 */
 const LC=(W,lab,Q,o)=>{const m=W<500,h=m?(o.hm||270):(o.h||330),z=m?12:16,rm=m?(o.rm||84):(o.r||150),l=m?16:26,n=lab.length,x=i=>l+i*(W-l-rm)/(n-1),av=Q.flatMap(q=>q[2]).filter(v=>!N0(v)),hi=Math.max(...av,o.hi??-1e18),lo=Math.min(...av,o.lo??0),y=sc(lo,hi,30,h-32),F=o.f,B=[],E=[];let s=o.bg?o.bg(x,y,m):'';
  if(o.zero!=null)s+=HL(l-6,y(o.zero),W-rm+8,y(o.zero),'#8A97A3',1.5,'5 5');
  const st=Math.max(1,Math.ceil(n*(m?38:46)/(W-l-rm)));lab.forEach((t,i)=>{if((n-1-i)%st==0)s+=T(x(i),h-6,t,z-(m?1:0),i==n-1?YL:'#fff','middle',700)});
  Q.forEach(([nm,c,V,op={}])=>{const I=V.map((v,i)=>i).filter(i=>!N0(V[i])),e=I.at(-1);s+=PT(I.map((i,j)=>(j?'L':'M')+x(i)+' '+y(V[i])).join(''),c,m?3:4.5);
   I.forEach(i=>{const est=op.est===i;s+=`<circle cx="${x(i)}" cy="${y(V[i])}" r="${m?(n>12?2.5:4):(n>16?4:6)}" fill="${est?'#0f1419':c}" stroke="${c}" stroke-width="2"${dt(lab[i]+(est?' 전망':'')+row(nm,F(V[i])+(o.u||''),c))}/>`;if(i!=e&&!(op.s0&&i==I[0])&&(e-i)%(st>1&&m?st:Math.max(1,Math.ceil(n*30/(W-l-rm))))==0){const p=V[i-1],q=V[i+1];B.push({x:x(i),y:y(V[i]),t:F(V[i]),c,dn:op.dn||(!N0(p)&&!N0(q)&&V[i]<=q&&V[i]<=p)})}});if(op.left)s+=T(x(e)-10,y(V[e])-z*1.5,nm+' '+F(V[e]),z+1,c,'end');else E.push([x(e),y(V[e]),nm,F(V[e]),c,0,op.dy])});
  E.sort((a,b)=>a[1]-b[1]);const gp=z*2.7;E.forEach((p,i)=>{p[5]=Math.max(p[1]-z*.2,i?E[i-1][5]+gp:z+4)+(p[6]||0)});let ov=(E.at(-1)[5]+z*1.4)-(h-30);if(ov>0)for(let i=E.length-1;i>=0;i--){E[i][5]-=ov;ov=i?Math.max(0,E[i-1][5]+gp-E[i][5]):0}
  E.forEach(p=>s+=T(p[0]+(m?8:12),p[5],p[2],z,p[4],'start')+T(p[0]+(m?8:12),p[5]+z*1.2,p[3],z+3,p[4],'start'));
  return{s:s+labs(B.sort((a,b)=>a.x-b.x),m?11.5:14,7),h}};
 const TT=t4(A.cv(S.tid)),U=A.u(TT),e=A.li(TT),q0=qi('2Q23'),q9=qi('4Q26'),CP=[['2Q23',1],['1Q24',3.2],['4Q24',4.1],['4Q25',10],['4Q26',13]],cap=i=>CP.filter(c=>qi(c[0])<=i).at(-1)[1];
 const key=A.put(W=>{const m=W<500,h=m?320:375,z=m?12:17,l=m?6:14,rm=m?86:150,n=q9-q0+1,g=(W-l-rm)/n,b=h-28,x=i=>l+(i-q0+.5)*g,yc=sc(0,14,m?34:36,b),mx=Math.max(...val(TT))/U[0],yt=sc(0,mx*14/10.8,m?34:36,b);let s='';
  for(let i=q0;i<=q9;i++){const c=cap(i),est=i==q9;s+=R(l+(i-q0)*g,yc(c),g+.6,b-yc(c),est?'none':'#3a4a57',(est?' stroke="#dfe5ea" stroke-width="2" stroke-dasharray="6 5"':'')+dt(ql(i)+(est?' 목표':'')+'<br>반응기 '+c+'만 L'))}
  CP.forEach(([q,c],j)=>{const i=qi(q);s+=j==4?T(W-rm+(m?6:12),yc(c)+z*.4,'반응기 목표',z,'#fff','start')+T(W-rm+(m?6:12),yc(c)+z*1.7,c+'만 L',z+2,'#fff','start'):T(x(i)-g*.4+(j?2:0),j?b-10:yc(c)-8,c+'만 L',z,'#fff','start',800,LN)});
  let d='';for(let i=q0;i<=e;i++)if(!N0(TT[i]))d+=(d?'L':'M')+x(i)+' '+yt(TT[i]/U[0]);s+=PT(d,YL,m?3.5:5);
  for(let i=q0;i<=e;i++)if(!N0(TT[i])){s+=`<circle cx="${x(i)}" cy="${yt(TT[i]/U[0])}" r="${m?4:7}" fill="${YL}"${dt(ql(i)+' 최근 1년<br>펩타이드 매출 '+f(TT[i]/U[0],1)+' '+U[1])}/>`;if(i!=e&&(e-i)%(m?3:1)==0)s+=T(x(i),yt(TT[i]/U[0])+(m?18:26),f(TT[i]/U[0],1),z,YL,'middle',800,LN)}
  s+=T(W-rm+(m?6:12),yt(TT[e]/U[0])+z*2.2,'펩타이드 매출',z,YL,'start')+T(W-rm+(m?6:12),yt(TT[e]/U[0])+z*3.5,f(TT[e]/U[0])+' '+U[1].split(' ')[0],z+4,YL,'start');
  for(let i=q0;i<=q9;i++)if((q9-i)%(m?4:2)==0)s+=T(x(i),h-5,ql(i),m?11:15,'#fff','middle',700);
  return{s,h}});
 const O=A.cv(S.ord),V=t4(A.cv(S.rev)),u2=A.u(O),a0=qi('4Q17'),oe=A.li(O),J=Array.from({length:oe-a0+1},(_,i)=>a0+i);
 const ordc=A.put(W=>LC(W,J.map(ql),[['수주잔고',YL,J.map(i=>N0(O[i])?null:O[i]/u2[0])],['최근 1년 매출',BL,J.map(i=>(J.length-1-(i-a0))%2?null:V[i]/u2[0]),{dn:1}]],{f:v=>f(v),u:' '+u2[1],h:330}));
 const Y=['2020','2021','2022','2023','2024','2025'],ix=L=>L.map(v=>v/L[0]*100),yr=y=>{const i=(y-2016)*4;return S.rev.slice(i,i+4).reduce((a,b)=>a+b)};
 const riv=A.put(W=>LC(W,Y,[['우시앱텍',YL,ix(Y.map(y=>yr(+y)))],['아심켐',BL,ix([3.15,4.64,10.26,7.83,5.805,6.67]),{s0:1}],['바켐',GN,ix([402,503,531.7,577.3,605.3,695.1]),{dn:1,s0:1}]],{f:pc,lo:60,h:310,rm:76}));
 return sec('약이 실패해도 받는 합성·생산비',A.old('biz','신약 물질을 만들고 공장 생산까지 대신하는 회사'))
 +sec('화학 부문이 매출의 8할 넘게 차지',A.old('brk'))
 +sec('반응기 10배로 늘리는 동안 재료 매출 급증',A.key('펩타이드 반응기 용량과 최근 1년 펩타이드 매출',U[1],key,'13만 L로 늘린 뒤 매출이 안 따라오면 OPM 44%도 하락'))
 +sec('1년 매출보다 1.3배 많은 주문',box('수주잔고와 최근 1년 매출',u2[1],ordc))
 +sec('아심켐은 반토막 뒤 회복, 우시앱텍은 새 최대',box('위탁생산 3사 연간 매출, 2020년=100','',riv)+who([['아심켐',BL,'중국 톈진의 신약 위탁생산 회사','2025년 매출 6.7 bil CNY, 반응기 4.5만 L','같은 비만약 재료, 26년 말 6.9만 L로 증설'],['바켐',GN,'스위스의 펩타이드 전문 회사','2025년 매출 695 mil CHF','미국 규제 걱정 없는 재료 공급처']]))
 +sec('4Q26, 두 번 올린 전망도 넘길 기세',A.old('now','4Q26 회사 전망과 증권사 예상'))
 +sec('이익은 최대, PER은 미국 명단마다 급락',A.old('price','주가·영업이익·PER'))
 +A.why()};

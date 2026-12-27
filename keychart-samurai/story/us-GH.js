/* 가던트헬스: 쉴드가 10년 전 콜로가드의 길을 따라가나 */
PG['us:GH']=A=>{const S=A.S,LN=' class="ln"',sec=(t,b)=>`<div class="sec">${t}</div>`+b,box=(h,u,b)=>`<section><h2>${h}${u?` <small>(${u})</small>`:''}</h2>${b}</section>`,who=L=>`<div class="who">${L.map(w=>`<div style="--c:${w[1]}"><b>${w[0]}</b><i>${w[2]}</i><p>${w[3]}</p><p>${w[4]}</p></div>`).join('')}</div>`;
 /* 선 차트: 점마다 값, 선 끝에 이름과 지금 값 */
 const LC=(W,lab,Q,o)=>{const m=W<500,h=m?(o.hm||270):(o.h||330),z=m?12:16,rm=m?(o.rm||84):(o.r||150),l=m?16:26,n=lab.length,x=i=>l+i*(W-l-rm)/(n-1),av=Q.flatMap(q=>q[2]).filter(v=>!N0(v)),hi=Math.max(...av,o.hi??-1e18),lo=Math.min(...av,o.lo??0),y=sc(lo,hi,30,h-32),F=o.f,B=[],E=[];let s=o.bg?o.bg(x,y,m):'';
  if(o.zero!=null)s+=HL(l-6,y(o.zero),W-rm+8,y(o.zero),'#8A97A3',1.5,'5 5');
  const st=Math.max(1,Math.ceil(n*(m?38:46)/(W-l-rm)));lab.forEach((t,i)=>{if((n-1-i)%st==0)s+=T(x(i),h-6,t,z-(m?1:0),i==n-1?YL:'#fff','middle',700)});
  Q.forEach(([nm,c,V,op={}])=>{const I=V.map((v,i)=>i).filter(i=>!N0(V[i])),e=I.at(-1);s+=PT(I.map((i,j)=>(j?'L':'M')+x(i)+' '+y(V[i])).join(''),c,m?3:4.5);
   I.forEach(i=>{const est=op.est===i;s+=`<circle cx="${x(i)}" cy="${y(V[i])}" r="${m?(n>12?2.5:4):(n>16?4:6)}" fill="${est?'#0f1419':c}" stroke="${c}" stroke-width="2"${dt(lab[i]+(est?' 전망':'')+row(nm,F(V[i])+(o.u||''),c))}/>`;const lb=op.lb&&op.lb.find(p=>p[0]==i);if(op.lb?lb:i!=e&&!(op.s0&&i==I[0])&&(e-i)%(st>1&&m?st:Math.max(1,Math.ceil(n*30/(W-l-rm))))==0){const p=V[i-1],q=V[i+1];B.push({x:x(i)+(op.dx||0)*(m?.6:1),y:y(V[i]),t:F(V[i]),c,dn:lb?lb[1]:op.dn||(!N0(p)&&!N0(q)&&V[i]<=q&&V[i]<=p)})}});if(op.left)s+=T(x(e)-10,y(V[e])-z*1.5,nm+' '+F(V[e]),z+1,c,'end');else E.push([x(e),y(V[e]),nm,F(V[e]),c,0,op.dy])});
  E.sort((a,b)=>a[1]-b[1]);const gp=z*2.7;E.forEach((p,i)=>{p[5]=Math.max(p[1]-z*.2,i?E[i-1][5]+gp:z+4)+(p[6]||0)});let ov=(E.at(-1)[5]+z*1.4)-(h-30);if(ov>0)for(let i=E.length-1;i>=0;i--){E[i][5]-=ov;ov=i?Math.max(0,E[i-1][5]+gp-E[i][5]):0}
  E.forEach(p=>s+=T(p[0]+(m?8:12),p[5],p[2],z,p[4],'start')+T(p[0]+(m?8:12),p[5]+z*1.2,p[3],z+3,p[4],'start'));
  return{s:s+labs(B.sort((a,b)=>a.x-b.x),m?11.5:15,7),h}};
 const SH=[9,16,24,38,44,66,83,94],CG=[11,21,34,38,40,54,68,82,100,135,161,176];const L15=Array.from({length:48},(_,i)=>(i%4+1)+'Q'+(15+(i>>2))),at=(V,k)=>L15.map((_,i)=>V[i-k]??null);
 const key=A.put(W=>LC(W,L15,[['콜로가드',GR,at(CG,0),{dx:-17,lb:[1,3,5,7,8,9,10].map(i=>[i,0])}],['쉴드 전망',YL,at(SH,40),{est:47,dx:-15,lb:[41,43,45,46].map(i=>[i,0])}]],{f:pc,u:'천 건',h:370,hm:320}));
 const D=A.o.hx.sh,Q=Object.keys(D).sort((a,b)=>qi(a)-qi(b)),PR=Q.map(q=>D[q][1]/D[q][0]*1e3),CO=Q.map(q=>D[q][2]);
 const unit=A.put(W=>{const m=W<500,h=m?270:320,z=m?12:17,g=W/Q.length,b=h-28,y=sc(0,960,20,b);let s='';Q.forEach((q,i)=>{const x=g*i+g*.12,w=g*.76,p=PR[i],c=CO[i],gm=pct((1-c/p)*100);s+=R(x,y(c),w,b-y(c),'#8A97A3',dt(q+row('원가',pc(c)+'달러')))+T(x+w/2,(y(c)+b)/2+z*.35,pc(c),z,INK)+R(x,y(p),w,y(c)-y(p)-2,YL,dt(q+row('남는 돈',pc(p-c)+'달러',YL)))+(i?T(x+w/2,(y(p)+y(c))/2-(m?1:2),pc(p-c),z,INK)+T(x+w/2,(y(p)+y(c))/2+z*1.05,gm,m?11:15,INK):T(x+w/2,(y(p)+y(c))/2+z*.36,pc(p-c),z,INK))+T(x+w/2,y(p)-6,pc(p),z)+T(x+w/2,h-6,q,m?11.5:z,i==Q.length-1?YL:'#fff','middle',700)});return{s,h}},[['남는 돈과 GPM',YL],['검사 원가','#8A97A3']]);
 const n0=qi('1Q24'),L=Array.from({length:11},(_,i)=>n0+i),riv=A.put(W=>LC(W,L.map(ql),[['나테라',BL,[115,125,137,151,168,189,211,233,259,297,340]],['가던트',YL,L.map(i=>S.tst[i]/1e3),{dn:1}]],{f:pc,u:'천 건',h:310}));
 return sec('내시경을 미룬 사람에게 피 한 튜브',A.old('biz','피 한 튜브로 암을 찾고 맞는 약을 고르는 검사 회사'))
 +sec('암 환자 검사가 큰 매출, 새로 붙은 쉴드',A.old('brk'))
 +sec('쉴드, 10년 전 콜로가드와 같은 속도',A.key('분기 검사 건수, 콜로가드 2015~2017년과 쉴드 2025~2026년','천 건',key,'쉴드 증가가 2년 차 콜로가드보다 느려지면 2028년 100만 건 목표가 멀어짐'))
 +sec('가격은 내려도 원가가 더 빨리 하락',box('쉴드 한 건 가격, 원가와 남는 돈','달러',unit))
 +sec('암 환자 검사는 나테라가 세 배 앞섬',box('암 환자 분기 검사 건수, 가던트와 나테라','천 건',riv)+who([['나테라',BL,'미국의 피검사 회사','3Q26 매출 794 mil USD, YoY 34%','암 재발 검사 시그나테라가 리빌보다 먼저 자리 잡음'],['애벗',GR,'미국 의료기기 회사, 26년 3월 콜로가드 인수','2Q26 암 진단 매출 919 mil USD','대변검사에 이어 대장암 피검사도 승인']]))
 +sec('4Q26, 건수는 늘고 증가 폭은 축소',A.old('now','4Q26 회사 전망과 증권사 예상'))
 +sec('쉴드 소식이 적자 회사의 주가를 결정',A.old('price','주가·영업이익·PSR'))
 +A.why()};

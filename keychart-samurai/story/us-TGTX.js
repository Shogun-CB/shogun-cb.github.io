/* TG테라퓨틱스: 해마다 벌어지던 매출 간격이 계속 벌어지나 */
PG['us:TGTX']=A=>{const S=A.S,LN=' class="ln"',sec=(t,b)=>`<div class="sec">${t}</div>`+b,box=(h,u,b)=>`<section><h2>${h}${u?` <small>(${u})</small>`:''}</h2>${b}</section>`,who=L=>`<div class="who">${L.map(w=>`<div style="--c:${w[1]}"><b>${w[0]}</b><i>${w[2]}</i><p>${w[3]}</p><p>${w[4]}</p></div>`).join('')}</div>`;
 /* 선 차트: 점마다 값, 선 끝에 이름과 지금 값 */
 const LC=(W,lab,Q,o)=>{const m=W<500,h=m?(o.hm||270):(o.h||330),z=m?12:16,rm=m?(o.rm||84):(o.r||150),l=m?16:26,n=lab.length,x=i=>l+i*(W-l-rm)/(n-1),av=Q.flatMap(q=>q[2]).filter(v=>!N0(v)),hi=Math.max(...av,o.hi??-1e18),lo=Math.min(...av,o.lo??0),y=sc(lo,hi,30,h-32),F=o.f,B=[],E=[];let s=o.bg?o.bg(x,y,m):'';
  if(o.zero!=null)s+=HL(l-6,y(o.zero),W-rm+8,y(o.zero),'#8A97A3',1.5,'5 5');
  const st=Math.max(1,Math.ceil(n*(m?38:46)/(W-l-rm)));lab.forEach((t,i)=>{if((n-1-i)%st==0)s+=T(x(i),h-6,t,z-(m?1:0),i==n-1?YL:'#fff','middle',700)});
  Q.forEach(([nm,c,V,op={}])=>{const I=V.map((v,i)=>i).filter(i=>!N0(V[i])),e=I.at(-1);s+=PT(I.map((i,j)=>(j?'L':'M')+x(i)+' '+y(V[i])).join(''),c,m?3:4.5);
   I.forEach(i=>{const est=op.est===i;s+=`<circle cx="${x(i)}" cy="${y(V[i])}" r="${m?(n>12?2.5:4):(n>16?4:6)}" fill="${est?'#0f1419':c}" stroke="${c}" stroke-width="2"${dt(lab[i]+(est?' 전망':'')+row(nm,F(V[i])+(o.u||''),c))}/>`;if(i!=e&&!(op.s0&&i==I[0])&&(e-i)%(st>1&&m?st:Math.max(1,Math.ceil(n*30/(W-l-rm))))==0){const p=V[i-1],q=V[i+1];B.push({x:x(i),y:y(V[i]),t:F(V[i]),c,dn:op.dn||(!N0(p)&&!N0(q)&&V[i]<=q&&V[i]<=p)})}});if(op.left)s+=T(x(e)-10,y(V[e])-z*1.5,nm+' '+F(V[e]),z+1,c,'end');else E.push([x(e),y(V[e]),nm,F(V[e]),c,0,op.dy])});
  E.sort((a,b)=>a[1]-b[1]);const gp=z*2.7;E.forEach((p,i)=>{p[5]=Math.max(p[1]-z*.2,i?E[i-1][5]+gp:z+4)+(p[6]||0)});let ov=(E.at(-1)[5]+z*1.4)-(h-30);if(ov>0)for(let i=E.length-1;i>=0;i--){E[i][5]-=ov;ov=i?Math.max(0,E[i-1][5]+gp-E[i][5]):0}
  E.forEach(p=>s+=T(p[0]+(m?8:12),p[5],p[2],z,p[4],'start')+T(p[0]+(m?8:12),p[5]+z*1.2,p[3],z+3,p[4],'start'));
  return{s:s+labs(B.sort((a,b)=>a.x-b.x),m?11.5:14,7),h}};
 const U=S.us.map(v=>N0(v)?null:v/1e6),Y=[2023,2024,2025,2026],V=Y.map(y=>[0,1,2,3].map(q=>U[(y-2016)*4+q]??null)),EST=262,C=['#9fb0be',BL,GN,YL];
 /* 계절 겹침: 가로 = 분기, 선 하나 = 한 해, 사이의 세로 막대 = 1년 새 늘어난 금액 */
 const key=A.put(W=>{const m=W<500,h=m?355:392,z=m?12.5:17,l=m?34:70,x=q=>l+q*(W-l-(m?84:120))/3,y=sc(0,272,18,h-30);let s='';
  for(let q=0;q<4;q++)s+=HL(x(q),14,x(q),h-34,'#2a3641',1.5)+T(x(q),h-8,(q+1)+'분기',z,'#fff','middle',700);
  V.forEach((L,j)=>{const P=L.map((v,q)=>v==null?null:[x(q),y(v)]).filter(p=>p);if(j)L.forEach((v,q)=>{const p=V[j-1][q],w=v??EST;if(p==null)return;const mid=(y(w)+y(p))/2;s+=HL(x(q),y(w)+(m?7:10),x(q),y(p)-(m?7:10),C[j],m?9:14)+T(x(q)+(m?9:14),mid+z*.35,'+'+pc(w-p),z+(j==3?2:0),C[j],'start',800,LN)});
   s+=PT(P.map((p,i)=>(i?'L':'M')+p[0]+' '+p[1]).join(''),C[j],m?3:4.5);if(j==3)s+=`<path d="M${x(2)} ${y(L[2])}L${x(3)} ${y(EST)}" stroke="${YL}" stroke-width="3" stroke-dasharray="7 6"/>`;
   L.forEach((v,q)=>{const w=v??EST,o=v==null;s+=`<circle cx="${x(q)}" cy="${y(w)}" r="${m?6:8}" fill="${o?'#0f1419':C[j]}" stroke="${C[j]}" stroke-width="3"${dt(Y[j]+'년 '+(q+1)+'분기'+(o?' 회사 전망':'')+row('미국 매출',f(w)+' mil USD',C[j])+(j?row('1년 새 증가액',f(w-V[j-1][q])+' mil USD'):''))}/>`+T(x(q)-(m?9:13),y(w)-(j?6:-14)+(j?0:0),f(w),z-1,C[j],'end',800,LN)});
   s+=T(x(3)+(m?38:58),y(L[3]??EST)+(j==0?z:z*.35)-(j==3?z*.6:0),Y[j]+(m?'':'년'),z+1,C[j],'start')+(j==3?T(x(3)+(m?38:58),y(EST)+z*.8,'전망',z-1,C[j],'start'):'')});
  return{s,h}});
 /* 출시 n년째 */
 const yr=A.put(W=>LC(W,['1년째','2년째','3년째','4년째','5년째'],[['오크레부스',OR,[null,2.4,null,4.6]],['케심프타',PU,[.372,1.092,2.171,3.224,4.426]],['브리움비',YL,V.slice(0,3).map(L=>L.reduce((a,b)=>a+b)/1e3).concat(.918),{dn:1,est:3}]],{f:v=>v.toFixed(1),u:' bil USD',h:300,hm:260,lo:-.35}));
 /* 회사 전망이 한 해 동안 올라간 계단과 실제 */
 const G=A.o.hx.g,gs=A.put(W=>{const m=W<500,h=m?250:300,z=m?12:17,g=W/3,y=sc(0,960,26,h-30);let s='';['2024','2025','2026'].forEach((Y0,j)=>{const L=G[Y0],w=g*.76/5,X=k=>j*g+g*.1+k*w,act=V[j+1].every(v=>v!=null)?V[j+1].reduce((a,b)=>a+b):null;L.forEach(([mo,v],k)=>{s+=R(X(k),y(v),w-2,h-30-y(v),['#3f6f9f',BL,'#86b4df','#b3cfe9'][k],dt(Y0+'년 '+mo+'에 낸 전망<br>'+f(v)+' mil USD'))+T(X(k)+w/2-1,y(v)-6,pc(v),m?10:15)+T(X(k)+w/2-1,h-37,m?mo.replace('월',''):mo,m?10.5:14,INK)});if(act)s+=R(X(4),y(act),w-2,h-30-y(act),YL,dt(Y0+'년 실제<br>'+f(act)+' mil USD'))+T(X(4)+w/2-1,y(act)-6,pc(act),m?11.5:17,YL)+T(X(4)+w/2-1,h-37,'실제',m?10:14,INK);s+=T(j*g+g*.5-w*.25,h-8,Y0+'년',z,'#fff')});return{s,h}});
 return sec('반년에 한 번, 한 시간 맞는 주사 하나',A.old('biz','한 시간에 끝나는 다발성경화증 주사 회사'))
 +sec('미국이 9할, 해외는 이제 시작',A.old('brk'))
 +sec('1년 새 늘어난 금액, 분기 80에서 정체',A.key('브리움비 분기 매출, 연도별 겹침, 미국','mil USD',key+'<div class="nt">+숫자는 1년 전 같은 분기보다 늘어난 금액</div>','2027년 34% 성장에는 분기마다 +78 필요, 못 미치면 하향'))
 +sec('4년째 1 bil 문턱, 케심프타의 3분의 1 속도',box('출시 뒤 연간 매출','bil USD',yr+'<div class="nt">브리움비는 미국, 나머지는 세계 매출. 브리움비 4년째는 회사 전망</div>')+who([['오크레부스',OR,'스위스 로슈의 병원 주사','2025년 세계 매출 7.0 bil CHF','같은 병원 주사 자리, 10분 주사도 판매'],['케심프타',PU,'스위스 노바티스의 집 주사','2025년 매출 4.4 bil USD','집에서 맞고 싶은 새 환자를 먼저 가져감']]))
 +sec('1월 전망을 2년 내리 넘고 올해도 상향',box('브리움비 연간 매출, 분기마다 낸 회사 전망과 실제, 미국','mil USD',gs))
 +sec('4Q26, 증가율은 40%대로',A.old('now','4Q26 회사 전망과 증권사 예상'))
 +sec('임상 주식에서 매출 전망 주식으로',A.old('price','주가·영업이익·PSR'))
 +A.why()};

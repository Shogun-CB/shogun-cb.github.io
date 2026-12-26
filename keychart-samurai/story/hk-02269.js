/* 우시 바이오로직스: 맡은 약이 판매용 생산으로 넘어가나 */
PG['hk:02269']=A=>{const S=A.S,LN=' class="ln"',sec=(t,b)=>`<div class="sec">${t}</div>`+b,box=(h,u,b)=>`<section><h2>${h}${u?` <small>(${u})</small>`:''}</h2>${b}</section>`,who=L=>`<div class="who">${L.map(w=>`<div style="--c:${w[1]}"><b>${w[0]}</b><i>${w[2]}</i><p>${w[3]}</p><p>${w[4]}</p></div>`).join('')}</div>`;
 /* 선 차트: 점마다 값, 선 끝에 이름과 지금 값 */
 const LC=(W,lab,Q,o)=>{const m=W<500,h=m?(o.hm||270):(o.h||330),z=m?12:16,rm=m?(o.rm||84):(o.r||150),l=m?16:26,n=lab.length,x=i=>l+i*(W-l-rm)/(n-1),av=Q.flatMap(q=>q[2]).filter(v=>!N0(v)),hi=Math.max(...av,o.hi??-1e18),lo=Math.min(...av,o.lo??0),y=sc(lo,hi,30,h-32),F=o.f,B=[],E=[];let s=o.bg?o.bg(x,y,m):'';
  if(o.zero!=null)s+=HL(l-6,y(o.zero),W-rm+8,y(o.zero),'#8A97A3',1.5,'5 5');
  const st=Math.max(1,Math.ceil(n*(m?38:46)/(W-l-rm)));lab.forEach((t,i)=>{if((n-1-i)%st==0)s+=T(x(i),h-6,t,z-(m?1:0),i==n-1?YL:'#fff','middle',700)});
  Q.forEach(([nm,c,V,op={}])=>{const I=V.map((v,i)=>i).filter(i=>!N0(V[i])),e=I.at(-1);s+=PT(I.map((i,j)=>(j?'L':'M')+x(i)+' '+y(V[i])).join(''),c,m?3:4.5);
   I.forEach(i=>{const est=op.est===i;s+=`<circle cx="${x(i)}" cy="${y(V[i])}" r="${m?(n>12?2.5:4):(n>16?4:6)}" fill="${est?'#0f1419':c}" stroke="${c}" stroke-width="2"${dt(lab[i]+(est?' 전망':'')+row(nm,F(V[i])+(o.u||''),c))}/>`;if(i!=e&&!(op.s0&&i==I[0])&&(e-i)%(st>1&&m?st:Math.max(1,Math.ceil(n*30/(W-l-rm))))==0){const p=V[i-1],q=V[i+1];B.push({x:x(i),y:y(V[i]),t:F(V[i]),c,dn:op.dn||(!N0(p)&&!N0(q)&&V[i]<=q&&V[i]<=p)})}});if(op.left)s+=T(x(e)-10,y(V[e])-z*1.5,nm+' '+F(V[e]),z+1,c,'end');else E.push([x(e),y(V[e]),nm,F(V[e]),c,0,op.dy])});
  E.sort((a,b)=>a[1]-b[1]);const gp=z*2.7;E.forEach((p,i)=>{p[5]=Math.max(p[1]-z*.2,i?E[i-1][5]+gp:z+4)+(p[6]||0)});let ov=(E.at(-1)[5]+z*1.4)-(h-30);if(ov>0)for(let i=E.length-1;i>=0;i--){E[i][5]-=ov;ov=i?Math.max(0,E[i-1][5]+gp-E[i][5]):0}
  E.forEach(p=>s+=T(p[0]+(m?8:12),p[5],p[2],z,p[4],'start')+T(p[0]+(m?8:12),p[5]+z*1.2,p[3],z+3,p[4],'start'));
  return{s:s+labs(B.sort((a,b)=>a.x-b.x),m?11.5:14,7),h}};
 const e=A.li(S.com),a0=S.com.findIndex(v=>!N0(v)),I=Array.from({length:e-a0+1},(_,i)=>a0+i);
 const key=A.put(W=>{const m=W<500,h=m?330:375,z=m?12:17,l=m?4:6,rm=m?80:140,g=(W-l-rm)/I.length,mid=m?205:235,up=(mid-24)/78,dn=(h-30-mid-16)/36;let s='';
  I.forEach((i,j)=>{const x=l+j*g,p=S.ph3[i],c=S.com[i];s+=R(x+1,mid-p*up,g-3,p*up,OR,dt(ql(i)+row('임상 3상',pc(p)+'건',OR)+row('판매용 생산',pc(c)+'건',YL)))+R(x+1,mid+3,g-3,Math.max(2,c*dn*1.25),YL);
   s+=T(x+g/2,mid-p*up-5,pc(p),m?9.5:15,OR)+T(x+g/2,mid+3+c*dn*1.25+(m?12:17),pc(c),m?9.5:15,YL);if((I.length-1-j)%(m?4:2)==0)s+=T(x+g/2,h-4,ql(i),m?11:14,j==I.length-1?YL:'#fff','middle',700)});
  const X=W-rm+(m?6:12);s+=T(X,mid-60*up,'임상 3상',z,OR,'start')+T(X,mid-60*up+z*1.35,pc(S.ph3[e])+'건',z+4,OR,'start')+T(X,mid-60*up+z*2.7,'허가 대기',z-1,'#fff','start')+T(X,mid+z*1.5,'판매용 생산',z,YL,'start')+T(X,mid+z*2.8,pc(S.com[e])+'건',z+4,YL,'start');
  return{s,h}});
 /* 프로젝트 하나에서 나오는 매출 */
 const R4=t4(A.cv(S.rev)),PP=R4.map((v,i)=>N0(v)||N0(S.prj[i])?null:v/S.prj[i]),U=A.u(PP),k=PP.findIndex(v=>!N0(v)),pe=A.li(PP),J=Array.from({length:pe-k+1},(_,i)=>k+i);
 const per=A.put(W=>LC(W,J.map(ql),[['프로젝트당',GN,J.map(i=>PP[i]/U[0])]],{f:v=>f(v,1),u:' '+U[1],h:290,bg:(x,y,m)=>`<path d="${J.map((i,j)=>(j?'L':'M')+x(j)+' '+y(PP[i]/U[0])).join('')}L${x(J.length-1)} ${y(0)}L${x(0)} ${y(0)}Z" fill="${GN}" opacity=".2"/>`}));
 const Y=[2018,2019,2020,2021,2022,2023,2024,2025],SB=[.487,.602,.987,1.371,1.886,2.252,2.564,3.205],WX=Y.map(y=>{const i=(y-2016)*2;return(S.rev[i]/S.fxq[i]+S.rev[i+1]/S.fxq[i+1])/1e9});
 const riv=A.put(W=>LC(W,Y.map(String),[['삼성바이오',BL,SB],['우시바이오',YL,WX,{dn:1}]],{f:v=>v.toFixed(1),u:' bil USD',h:310}));
 return sec('세포로 만드는 약, 설계부터 생산까지 대행',A.old('biz','제약사의 항체 약을 대신 개발하고 만드는 공장'))
 +sec('북미가 절반 넘고 중국은 다시 증가',A.old('brk'))
 +sec('3상 78건이 대기, 판매용은 3년째 20건 안팎',A.key('임상 3상과 판매용 생산 프로젝트 수, 반기 말','건',key,'판매용 생산이 30건을 넘어야 한 건당 매출이 커짐'))
 +sec('일감은 늘어도 한 건당 매출은 4년째 제자리',box('프로젝트 1건당 최근 1년 매출',U[1],per))
 +sec('2025년에 삼성바이오가 다시 앞섬',box('우시바이오와 삼성바이오 연간 매출','bil USD',riv)+who([['삼성바이오로직스',BL,'한국의 항체 약 위탁생산 회사','2025년 매출 4.6조 원, 공장 84.5만 L','큰 공장으로 판매용 대량 생산을 가져감'],['론자',PU,'스위스의 의약품 위탁생산 회사','2025년 바이오 매출 3.6 bil CHF','미국·유럽 공장, 중국 규제를 피하는 고객 확보']]))
 +sec('3Q26 발표는 없고 공장 인수로 60만 L',A.old('now','2H26 증권사 예상과 최근 소식'))
 +sec('이익은 늘어도 주가는 미국 규제에 출렁',A.old('price','주가·영업이익·PER'))
 +A.why()};

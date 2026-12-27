/* 가던트헬스: 쉴드 분기 건수와 건당 매출 */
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
 /* 키차트: 같은 분기 축에 칸을 위아래로. %는 선, 금액·개수는 막대(bar). pan=[{h,hm,cap,zero,s:[{n,nm,c,V,F,u,bar,est,d}]}], bd=[[시작,끝,글자,폰 글자,칸]] */
 const KP=q=>A.qt({n:q.n,a0:q.a0||0,draw:(a,b,W)=>{const m=W<500,R0=m?6:q.r||150,g=grd(W-R0,a,b),dn=b-a>28,z=m?(dn?10.5:12):dn?13.5:16,Z=m?13:17,tw=(t,k)=>[...t].reduce((u,v)=>u+(/[가-힣]/.test(v)?.92:v=='%'?.62:/[., ]/.test(v)?.28:.58),0)*k;let s='',y0=0;
  q.pan.forEach((p,pi)=>{const hd=m?Z*1.5*p.s.length:0,H=m?p.hm:p.h,cl=v=>p.cap?Math.max(p.cap[0],Math.min(p.cap[1],v)):v,C=p.s.flatMap(l=>l.V.slice(a,b+1).filter(v=>!N0(v)).map(cl)),br=p.s[0].bar,lo=Math.min(...C,br||p.zero?0:1e18),hi=Math.max(...C,br||p.zero?0:-1e18),lp=br?(dn?2.6:1.8):p.s.length>1?3:2.2,y=sc(lo,hi,y0+hd+z*lp,y0+hd+H-(br?lo<0?z*1.5:0:z*lp)),B=[],O=[];let t='';
   if(m)p.s.forEach((l,j)=>{const k=l.V.findLastIndex((v,i)=>i<=b&&!N0(v));s+=T(6,y0+Z*(1+1.5*j),l.n+' '+(l.F||pc)(l.V[k])+(l.u||'')+(l.d?' ('+(l.d.includes('Q')?'':ql(k)+' ')+l.d+')':''),Z,l.c,'start')});
   y0+=hd;(q.bd||[]).forEach(([i,j,tx,tm,on])=>{if(j<a||i>b||on!=null&&on!=pi)return;const x1=g.x(i)-g.sw/2,x2=g.x(j)+g.sw/2,w=m?tm||tx:tx,Y=y0+H-5;s+=R(x1,y0+2,x2-x1,H-2,'#202a34');const zz=Math.min(m?11:15,(x2-x1)/tw(w,1));B.push([(x1+x2)/2-tw(w,zz)/2,Y-zz,(x1+x2)/2+tw(w,zz)/2,Y+3]);t+=T((x1+x2)/2,Y,w,zz,'#fff','middle',700)});
   if(lo<=0)s+=HL(4,y(0),W-R0,y(0),'#8A97A3',1.5);
   const J=[],E=[];p.s.forEach((l,li)=>{let d='',pv=0,ld='';const P=[];for(let i=a;i<=b;i++){const v=l.V[i];if(N0(v)){pv=0;continue}const x=g.x(i),Y=y(cl(v)),es=l.est!=null&&i>=l.est,x1=x-g.sw*.42,Yt=Math.min(Y,y(0)),bh=Math.max(1.5,Math.abs(Y-y(0)));P.push([i,v,x,Y,es]);
     if(l.bar){O.push([x1,Yt,x1+g.sw*.84,Yt+bh]);s+=es?`<rect class="hl" data-k="${i}" data-f="none" x="${x1+1}" y="${Yt+1}" width="${g.sw*.84-2}" height="${Math.max(1,bh-1)}" fill="none" stroke="${l.c}" stroke-width="2" stroke-dasharray="5 4"/>`:HB(i,x1,Yt,g.sw*.84,bh,l.c)}
     else{O.push([x-4,Y-4,x+4,Y+4]);if(pv){const N=Math.ceil(Math.hypot(x-pv[0],Y-pv[1])/4);for(let k=1;k<N;k++){const X=pv[0]+(x-pv[0])*k/N,V=pv[1]+(Y-pv[1])*k/N;O.push([X-1.5,V-1.5,X+1.5,V+1.5])}}if(es&&pv)ld+='M'+pv.join(' ')+'L'+x+' '+Y;else d+=(pv?'L':'M')+x+' '+Y}pv=[x,Y]}
    if(d)s+=PT(d,l.c,m?2.4:3.5)+(ld?`<path d="${ld}" fill="none" stroke="${l.c}" stroke-width="${m?2.4:3.5}" stroke-dasharray="4 4"/>`:'');if(!l.bar)P.forEach(k=>s+=`<circle cx="${k[2]}" cy="${k[3]}" r="${k==P.at(-1)?(m?4:6):m?2.2:3.6}" fill="${k[4]?'#0f1419':l.c}" stroke="${l.c}" stroke-width="2"/>`);
    P.forEach((k,j)=>{const pr=P[j-1]?.[3]??k[3],nx=P[j+1]?.[3]??k[3],o=p.s.filter(o=>o!=l&&!N0(o.V[k[0]])).map(o=>o.V[k[0]]),tx=(l.F||pc)(k[1]).replace(m||dn?'%':'',''),w=tw(tx,z)+(m?1:2),X=Math.min(Math.max(w/2+1,k[2]),W-(m?0:R0-16)-w/2-1),up=l.bar?k[1]>=0:o.length?o.every(v=>v<k[1]||v==k[1]&&!li):(pr+nx)/2>=k[3],K=[];
      for(let u=0;u<(l.bar?26:18);u++)for(const sd of l.bar?[up?1:-1]:[1,-1]){const of=u*z*.25,Y=sd>0?k[3]-(l.bar?4:m?5:8)-of:k[3]+z*.8+(l.bar?4:m?5:8)+of,bx=[X-w/2,Y-z*.76,X+w/2,Y+1.5];if(bx[1]<y0+(m?0:pi?-6:z*.35)||bx[3]>y0+H+(m?9:10))continue;const hit=O.filter(r=>bx[0]<r[2]&&r[0]<bx[2]&&bx[1]<r[3]&&r[1]<bx[3]).length;K.push([bx,Y,(l.bar?hit*60:hit*7)+u*(l.bar?1:3)+(sd>0==up||l.bar?0:o.length?22:4)])}
      J.push({X,tx,c:l.c,K,b:null})});if(P.length){const k=P.at(-1);E.push([k[3]+4,l,k])}});
   const ov=(u,v)=>u[0]<v[2]&&v[0]<u[2]&&u[1]<v[3]&&v[1]<u[3];
   for(let r=0;r<14;r++)for(const j of r%2?J:[...J].reverse()){let be=1e9;for(const k of j.K){let c=k[2];for(const u of B)if(ov(k[0],u))c+=400;for(const o of J)if(o!=j&&o.b&&ov(k[0],o.b[0]))c+=90+r*25;if(c<be){be=c;j.b=k}}}
   const D=[];J.reverse().forEach(j=>{if(j.b&&![...B,...D].some(u=>ov(u,j.b[0]))){D.push(j.b[0]);t+=T(j.X,j.b[1],j.tx,z,j.c,'middle',800,' class="ln"')}});
   if(!m){E.sort((u,v)=>u[0]-v[0]);const eh=l=>Z*2.45+(l.d?Z*1.05:0);for(let i=0;i<E.length;i++)E[i][0]=Math.max(E[i][0],y0+Z*1.1,i?E[i-1][0]+eh(E[i-1][1]):0);let ob=y0+H+14;for(let i=E.length-1;i>=0;i--){E[i][0]=Math.min(E[i][0],ob-eh(E[i][1])+Z);ob=E[i][0]-Z}
   E.forEach(([Y,l,k])=>{const X=W-R0+16;s+=T(X,Y,l.n,Z,l.c,'start')+T(X,Y+Z*1.3,(l.F||pc)(k[1])+(l.u||''),Z+4,l.c,'start')+(l.d?T(X,Y+Z*2.3,l.d,14,l.c,'start',700):'')})}s+=t;y0+=H+(m?16:20)});
  return{s,h:y0-(m?10:14),R:R0,tip:i=>ql(i)+q.pan.flatMap(p=>p.s).filter(l=>!N0(l.V[i])).map(l=>row(l.n+(l.est!=null&&i>=l.est?' 전망':''),(l.F||pc)(l.V[i])+(l.u||''),l.c)).join('')}}});
 const PF=v=>(+v.toFixed(1)<0?'−':'')+Math.abs(v).toFixed(1)+'%',PI=v=>(Math.round(v)<0?'−':'')+Math.round(Math.abs(v))+'%';
 /* 쉴드 건수·건당 매출: 분기 발표와 콜. 단위 만 건. 4Q24 = 6,400건, 4.1 mil USD. 4Q26 = 연간 전망 가운데에서 9개월 실적을 뺀 값 */
 const D=A.o.hx.sh,q0=qi('4Q24'),qe=qi('4Q26'),at=(f,z,e)=>Array.from({length:qe+1},(_,i)=>i<q0?null:i==q0?z:i==qe?e:f(D[ql(i)])),TS=at(d=>d[0]/10,.64,9.4),PR=at(d=>d[1]/d[0]*1e3,641,777),CO=at(d=>d[2],null,null),
 key=KP({n:qe+1,a0:q0,r:205,pan:[{h:190,hm:160,s:[{n:'검사 건수',c:YL,V:TS,F:v=>v.toFixed(1),u:'만 건',bar:1,est:qe,d:'회사 연간 전망에서 계산'}]},{h:150,hm:130,s:[{n:'한 건당 매출',c:GN,V:PR,F:pc,u:'달러',est:qe,d:'회사 연간 전망에서 계산'}]}]}),
 unit=KP({n:qe,a0:qi('1Q25'),r:170,rm:88,pan:[{h:210,hm:160,s:[{n:'한 건당 원가',nm:'건당 원가',c:OR,V:CO,F:pc,u:'달러',bar:1}]},{h:160,hm:130,s:[{n:'쉴드 GPM',c:BL,V:CO.map((v,i)=>N0(v)?null:(1-v/PR[i])*100),F:PI}]}]});
 const n0=qi('1Q24'),L=Array.from({length:11},(_,i)=>n0+i),riv=A.put(W=>LC(W,L.map(ql),[['나테라',BL,[11.5,12.5,13.7,15.1,16.8,18.9,21.1,23.3,25.9,29.7,34]],['가던트',YL,L.map(i=>S.tst[i]/1e4),{dn:1}]],{f:v=>v<9.95?v.toFixed(1):pc(v),u:'만 건',h:310}));
 return sec('내시경을 미룬 사람에게 피 한 튜브',A.old('biz','피 한 튜브로 암을 찾고 맞는 약을 고르는 검사 회사'))
 +sec('암 환자 검사가 큰 매출, 새로 붙은 쉴드',A.old('brk'))
 +sec('1년 새 3.5배로 늘어난 쉴드 검사',A.key('쉴드 분기 검사 건수와 한 건당 매출','만 건, 달러',key,'회사 장기 목표는 한 건당 700달러 이상, 지금은 그보다 위'))
 +sec('가격은 내려도 원가가 더 빨리 하락',box('쉴드 한 건당 원가와 GPM','달러, %',unit))
 +sec('암 환자 검사는 나테라가 세 배 앞섬',box('암 환자 분기 검사 건수, 가던트와 나테라','만 건',riv)+who([['나테라',BL,'미국의 피검사 회사','3Q26 매출 794 mil USD, YoY 34%','암 재발 검사 시그나테라가 리빌보다 먼저 자리 잡음'],['애벗',GR,'미국 의료기기 회사, 26년 3월 콜로가드 인수','2Q26 암 진단 매출 919 mil USD','대변검사에 이어 대장암 피검사도 승인']]))
 +sec('4Q26, 건수는 늘고 증가 폭은 축소',A.old('now','4Q26 회사 전망과 증권사 예상'))
 +sec('쉴드 소식이 적자 회사의 주가를 결정',A.old('price','주가·영업이익·PSR'))
 +A.why()};

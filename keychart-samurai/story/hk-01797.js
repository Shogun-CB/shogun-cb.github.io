/* 둥팡전쉬안: 유명 진행자가 떠난 뒤 자체상품이 빈자리를 채우나 */
PG['hk:01797']=A=>{const S=A.S,LN=' class="ln"',sec=(t,b)=>`<div class="sec">${t}</div>`+b,box=(h,u,b,n)=>`<section><h2>${h}${u?` <small>(${u})</small>`:''}</h2>${b}${n?`<div class="nt">${n}</div>`:''}</section>`,who=L=>`<div class="who">${L.map(w=>`<div style="--c:${w[1]}"><b>${w[0]}</b><i>${w[2]}</i><p>${w[3]}</p><p>${w[4]}</p></div>`).join('')}</div>`;
 const a0=qi('2H23'),own=A.cv(S.own),ex=A.cv(S.ex),hui=A.cv(S.hui),rev=A.cv(S.rev),e=A.li(own),U=A.u(rev),F=v=>f(v/U[0],1),half={0:['12~5월'],1:['6~11월']};
 const mon=i=>{const y=16+(i>>1);return i%2?y+'.11월':y+'.5월'};
 /* 부문별 매출(위)과 YoY(아래). 100% 넘는 두 반기는 칸 맨 위에 숫자로 */
 const bn=e+1,phone=typeof innerWidth!='undefined'&&innerWidth<600,brk=A.qt({n:bn,a0:qi(phone?'1H21':'1H18'),lg:[['자체상품',YL],['남의 상품 수수료',OR],['옛 구분','#7E8D99'],['전체 YoY','#fff']],draw:(a,b,W,off)=>{const m=W<500,R0=m?62:104,sw=(W-20-R0)/(b-a+1),x=i=>10+(i-a+.5)*sw,z=m?12:16,h1=m?150:190,h=m?370:450,cap=100,y=sc(0,Math.max(...rev.slice(a,b+1))/U[0],24,h1),yy=sc(-62,cap,h1+(m?56:62),h-(m?44:58)),own2=A.cv(S.own),fee2=A.cv(S.fee),on=k=>!off.has(k);let s='';
  for(let i=a;i<=b;i++){const bw=sw*.84,X=x(i)-bw/2,P=N0(own2[i])?[[rev[i],'#7E8D99','옛 구분']]:[[own2[i],YL,'자체상품'],[fee2[i],OR,'남의 상품 수수료']];let c=0;for(const[v,q,n]of P){if(!on(n))continue;const y1=y((c+v)/U[0]),y0=y(c/U[0]);s+=`<rect class="hl" data-k="${i}" data-f="${q}" x="${X}" y="${y1}" width="${bw}" height="${Math.max(1,y0-y1)}" fill="${q}" stroke="#0f1419"/>`;if(P.length>1){const q=Math.min(m?11.5:15,(y0-y1)*(m?1.05:.95));s+=T(x(i),(y0+y1)/2+q*.35,F(v),q,INK)};c+=v}if(c)s+=T(x(i),y(c/U[0])-6,F(c),m?12:16)}
  s+=HL(6,h1,W-R0,h1,'#33424f',1.5)+T(6,h1+(m?20:24),'YoY (%)',m?13:17,'#fff','start')+HL(6,yy(0),W-R0,yy(0),'#4a5b69',1.5,'4 5');
  const f0=qi('2H24'),yo=(V,i)=>i<f0?null:(V[i]/V[i-2]-1)*100,L=[['전체','#fff',i=>S.revy[i],'전체 YoY'],['자체상품',YL,i=>yo(S.own,i),'자체상품'],['수수료',OR,i=>yo(S.fee,i),'남의 상품 수수료']].filter(l=>on(l[3])),pos=v=>yy(Math.min(v,cap));
  for(const[n,c,V]of[...L].reverse()){let d='';for(let i=a;i<=b;i++){const v=V(i);if(N0(v))continue;d+=(d?'L':'M')+x(i)+' '+pos(v)}s+=PT(d,c,m?2.6:3.6);for(let i=a;i<=b;i++){const v=V(i);if(!N0(v))s+=`<circle class="hl" data-k="${i}" data-f="${c}" cx="${x(i)}" cy="${pos(v)}" r="${m?3.2:4.8}" fill="${c}"/>`}}
  if(on('전체 YoY'))for(let i=a;i<b;i++){const p=S.revy[i],q=S.revy[i+1];if(!N0(p)&&!N0(q)&&(p>cap)!=(q>cap)){const k=p>cap?.22:.78,X=x(i)+sw*k,Y=pos(p)+(pos(q)-pos(p))*k,d=m?4:6;s+=HL(X-d,Y-1,X+d,Y-1,'#161d25',m?4:6)+HL(X-d,Y+(m?2:3),X+d,Y+(m?1:1),'#fff',1.5)+HL(X-d,Y-(m?3:4),X+d,Y-(m?4:6),'#fff',1.5)}}
  const lh=z*1.08;for(let i=a;i<=b;i++){const V=L.map(l=>[l[2](i),l[1],l[0]]).filter(v=>!N0(v[0])).sort((p,q)=>q[0]-p[0]);if(!V.length||i==b)continue;const q=ql(i),up=v=>{const l=S.revy[i-1],r=S.revy[i+1];return N0(l)||N0(r)?v>=0:v>(l+r)/2};
   if(V.length==1){const v=V[0][0],u=up(v)||v>cap;s+=T(x(i),pos(v)+(u?-(m?8:11):z+6),pc(v),z,V[0][1],'middle',800,LN)}
   else{const A1=q=='2H25'?V.filter(v=>v[0]>0):[],B1=V.filter(v=>!A1.includes(v)),dx=q=='2H24'?sw*.28:q=='2H25'?sw*.2:0;A1.forEach((v,j)=>s+=T(x(i)-dx,pos(A1[0][0])-9-(A1.length-1-j)*lh,pc(v[0]),z,v[1],'middle',800,LN));const bt=Math.max(...B1.map(v=>pos(v[0])));B1.forEach((v,j)=>s+=T(x(i)-(q=='2H25'?0:dx),bt+z+5+j*lh,pc(v[0]),z,v[1],'middle',800,LN))}}
  const E=L.map(l=>[pos(l[2](b)),l]).filter(q=>!N0(q[1][2](b))).sort((p,q)=>p[0]-q[0]),mid=E.reduce((t,q)=>t+q[0],0)/(E.length||1);E.forEach(([q,l],j)=>s+=T(x(b)+(m?8:12),mid+(j-(E.length-1)/2)*(z+5)+z*.35,l[0]+' '+pc(l[2](b)),m?12:17,l[1],'start'));
  const tip=i=>ql(i)+row('매출',F(rev[i])+' '+U[1],'#fff')+(N0(own2[i])?'':row('자체상품',F(own2[i]),YL)+row('남의 상품 수수료',F(fee2[i]),OR))+(N0(S.revy[i])?'':row('매출 YoY',pc(S.revy[i])+'%','#fff'));
  return{s,h,tip,R:R0}}});
 /* 키차트: 위 = 자체상품 반기 매출, 아래 = 진열대에 쌓이는 품목(한 칸 20개, 밝은 칸이 새로 나온 것) */
 const key=A.put(W=>{const m=W<500,h=m?350:392,z=m?12:17,n=e-a0+1,l=m?48:92,g=(W-l)/n,x=i=>l+(i-a0+.5)*g,tp=m?128:166,b=h-(m?26:32),cols=m?4:6,ut=20,mxR=Math.ceil(S.spu[e]/ut/cols),cz=Math.min((b-tp-34)/mxR,g*.86/cols),y=sc(0,Math.max(...own.slice(a0,e+1))/U[0],m?34:40,tp-8);let s=T(0,m?44:56,'반기',z,YL,'start')+T(0,(m?44:56)+z*1.25,'매출',z,YL,'start')+T(0,b-z*1.5,'품목',z,GN,'start')+T(0,b-z*.25,'수',z,GN,'start');
  let d='';for(let i=a0;i<=e;i++)d+=(d?'L':'M')+x(i)+' '+y(own[i]/U[0]);s+=PT(d,YL,m?3.5:5);
  for(let i=a0;i<=e;i++){const c=Math.round(S.spu[i]/ut),p=Math.round((S.spu[i-1]||0)/ut),x0=x(i)-cols*cz/2;s+=`<circle cx="${x(i)}" cy="${y(own[i]/U[0])}" r="${m?4.5:7}" fill="${YL}"${dt(ql(i)+row('자체상품 매출',F(own[i])+' '+U[1],YL)+row('품목 수',pc(S.spu[i])+'개',GN))}/>`+T(x(i),y(own[i]/U[0])-(m?9:14),F(own[i]),i==e?z+4:z+1,YL,'middle',800,LN);
   for(let k=0;k<c;k++)s+=R(x0+k%cols*cz+1,b-(Math.floor(k/cols)+1)*cz+1,cz-2,cz-2,k<p?'#3f6b58':GN);
   s+=T(x(i),b-Math.ceil(c/cols)*cz-(m?6:9),pc(S.spu[i])+(m?'':'개'),i==e?z+4:z+1,GN,'middle')+T(x(i),h-5,ql(i),m?12:16,i==e?YL:'#fff','middle',700)}
  return{s,h}});
 /* 같은 계절끼리: 둥위후이 방송을 떼어 낸 반기 매출 */
 const pair=A.put(W=>{const m=W<500,h=m?310:350,z=m?12:17,G=[[qi('1H23'),qi('1H24'),qi('1H25'),qi('1H26')],[qi('2H23'),qi('2H24'),qi('2H25'),qi('2H26')]],gp=m?14:44,w=(W-gp)/8,b=h-(m?48:58),y=sc(0,Math.max(...rev.slice(a0,e+1))/U[0],m?34:40,b);let s='',X=0;
  G.forEach((L,j)=>{const x0=X;L.forEach(i=>{const old=i<a0,es=i>e,V=es?3.8e9*rev[e]/S.rev[e]:old?A.cv(S.old)[i]:ex[i],H=N0(hui[i])?0:hui[i],c=i==e?YL:'#7E8D99',yv=y(V/U[0]),bw=w*.8,xx=X+w*.1;s+=R(xx,yv,bw,b-yv,es?'none':c,(es?` stroke="${YL}" stroke-width="2.5" stroke-dasharray="7 5"`:'')+dt(ql(i)+row('둥위후이 방송 뺀 매출',F(V)+' '+U[1],c)+(H?row('둥위후이 방송',f(H/U[0],1)+' '+U[1],OR):'')))+T(X+w/2,yv+z*1.35,F(V),z+1,es?YL:INK);if(H>0){const yh=y((V+H)/U[0]);s+=R(xx,yh,bw,yv-yh-1.5,OR)+T(X+w/2,yh-7,'+'+f(H/U[0],1),z,OR,'middle',800,LN)}
    s+=T(X+w/2,b+z*1.25,ql(i)+(es&&!m?' 예상':''),m?12:16,i>=e?YL:'#fff','middle',700);X+=w});s+=T((x0+X)/2,h-5,half[j][0],z,'#fff','middle',800);X+=gp});
  return{s,h}});
 /* YoY 를 무엇이 만들었나 */
 const Q=['1H24','2H24','1H25','2H25','1H26'].map(qi),bs=i=>S.rev[i-2],ED=Q.map(i=>i<qi('2H24')?(S.old[i-2]-S.rev[i-2])/S.rev[i-2]*100:0),PH=Q.map(i=>(S.hui[i]-(S.hui[i-2]||0))/bs(i)*100),PO=Q.map((i,j)=>j?(S.own[i]-S.own[i-2])/bs(i)*100:null),PF=Q.map((i,j)=>j?(S.fee[i]-S.fee[i-2])/bs(i)*100:null);
 const EX=Q.map(i=>(S.ex[i]-(i<qi('2H24')?S.old[i-2]:S.ex[i-2]))/bs(i)*100);
 const dec=A.put(W=>{const m=W<500,h=m?310:350,z=m?12.5:18,r=m?0:150,g=(W-r)/5,b=h-28,T0=EX.map((v,i)=>v+PH[i]+ED[i]),hi=Math.max(...EX.map((v,i)=>Math.max(v,0)+Math.max(PH[i],0))),lo=Math.min(...EX.map((v,i)=>Math.min(v,0)+Math.min(PH[i],0)+ED[i])),y=sc(lo,hi,m?52:36,b-34),sg=v=>(v>0?'+':'')+pc(v);let s=HL(0,y(0),W-r,y(0),'#8A97A3',1.5);
  Q.forEach((i,k)=>{let up=0,dn=0;const X=g*k+g*.17,w=g*.66;[[EX[k],YL,'본업'],[PH[k],OR,'둥위후이 방송'],[ED[k],'#8A97A3','교육 종료']].forEach(([v,c,n])=>{if(Math.abs(v)<.5)return;const a=v>0?up:dn,t=a+v;if(v>0)up=t;else dn=t;const y1=Math.min(y(a),y(t)),H=Math.abs(y(a)-y(t));s+=R(X,y1,w,H-1.5,c,dt(ql(i)+row(n,sg(v)+'%p',c)));if(H>z+2)s+=T(X+w/2,y1+H/2+z*.36,sg(v),z,INK);else s+=T(X+w+3,y1+H/2+z*.36,sg(v),z-2,c,'start')});
   const tt=T0[k];s+=T(X+w/2,tt>0&&dn>-.5?y(up)-9:y(dn)+z+7,'합계 '+sg(tt),z+(k==4?2:0),'#fff','middle',800,LN)+T(X+w/2,h-5,ql(i),m?12:16,k==4?YL:'#fff','middle',700)});
  if(m)s+=T(g+6,16,'둥위후이 방송',z+.5,OR,'start')+T(g+6,35,'본업(자체상품+수수료)',z+.5,YL,'start')+T(g+6,54,'교육 종료',z+.5,'#8A97A3','start');else{const X=W-r+10;s+=T(X,y(EX[4]/2)-6,'본업',z+2,YL,'start')+T(X,y(EX[4]/2)+18,'자체상품 +'+pc(PO[4]),z,YL,'start')+T(X,y(EX[4]/2)+40,'수수료 +'+pc(PF[4]),z,YL,'start')+T(X,y(-10),'둥위후이 방송',z+1,OR,'start')+T(X,y(-10)+26,'교육 종료',z+1,'#8A97A3','start')}
  return{s,h}});
 /* 선 차트: 날짜가 다른 회사들을 결산 달에 맞춰 놓음 */
 const LC=(L,o)=>A.put(W=>{const m=W<500,h=m?o.hm||290:o.h||340,z=m?12:17,r=m?o.rm||92:o.r||170,x=v=>(m?20:28)+(v-o.x0)/(o.x1-o.x0)*(W-r-(m?22:32)),V=L.flatMap(l=>l[2].map(p=>p[1])),y=sc(o.lo,Math.max(...V),m?26:32,h-36);let s='';const B=[];
  for(const t of o.t)s+=HL(x(t[0]),12,x(t[0]),h-30,'#24303b')+T(x(t[0]),h-6,t[1],m?12:16,'#fff','middle',700);
  if(o.z)s+=HL(0,y(0),W-r,y(0),'#4a5b69',1.5,'4 5');
  for(const[n,c,P]of[...L].reverse()){s+=PT(P.map((p,i)=>(i?'L':'M')+x(p[0])+' '+y(p[1])).join(''),c,c==YL?(m?4:5.5):(m?3:4));P.forEach((p,i)=>{s+=`<circle cx="${x(p[0])}" cy="${y(p[1])}" r="${m?4:6}" fill="${c}"${dt(n+'<br>'+p[2]+' '+o.f(p[1])+o.u)}/>`;if(i<P.length-1&&!(o.s0&&!i))B.push({x:x(p[0]),y:y(p[1]),t:o.f(p[1]),c,dn:p[3]})})}
  const E=L.map(l=>[y(l[2].at(-1)[1]),l]).sort((a,b)=>a[0]-b[0]);for(let i=1;i<E.length;i++)E[i][0]=Math.max(E[i][0],E[i-1][0]+z*2.6);
  for(const[q,[n,c,P]]of E){const X=(o.col?x(o.x1):x(P.at(-1)[0]))+(m?9:13);s+=T(X,q,n,z,c,'start')+T(X,q+z*1.25,o.f(P.at(-1)[1])+(o.v||''),z+3,c,'start')}
  return{s:s+labs(B,m?12:16,m?8:11),h}});
 const cur=A.cur,yy=[2023,2024,2025,2026],OW=[3,5.7,3.8,5.4],AL=[10,14.3,8.7,10.2],cvY=(v,i)=>A.cy(yy[i],v);
 const cross=LC([['자체상품',YL,OW.map((v,i)=>[yy[i],cvY(v,i),(yy[i]-2000)+'.5월까지 1년',i==2])],['남의 상품',BL,AL.map((v,i)=>[yy[i],cvY(+(v-OW[i]).toFixed(1),i),(yy[i]-2000)+'.5월까지 1년'])]],{x0:2023,x1:2026,t:yy.map(v=>[v,(v-2000)+'.5월']),lo:0,f:v=>f(v,1),u:' bil '+cur,h:310,hm:270,r:130});
 /* 앱: 회원은 막대, 매출 비중은 해마다 한 줄 */
 const app=A.put(W=>{const m=W<500,h=m?270:310,z=m?12:18,l=m?0:0,n=e-a0+1,g=W/n,b=h-(m?74:88),y=sc(0,Math.max(...S.mem.slice(a0,e+1)),28,b),P={'1H24':14,'1H25':25,'1H26':23};let s='';
  for(let i=a0;i<=e;i++){const X=g*(i-a0);s+=R(X+g*.14,y(S.mem[i]),g*.72,b-y(S.mem[i]),i==e?GN:'#3f6b58',dt(ql(i)+row('앱 유료 회원',pc(S.mem[i])+'만 명',GN)))+T(X+g/2,y(S.mem[i])-8,pc(S.mem[i])+'만',z+(i==e?3:0),GN,'middle',800,LN)+T(X+g/2,b+z*1.25,mon(i),m?11.5:16,i==e?YL:'#fff','middle',700);const p=P[ql(i)];if(p){const x0=X-g+g*.14,w=g*1.72,yy=h-(m?34:40),H=m?28:34;s+=R(x0,yy,w,H,'#24303b')+R(x0,yy,w*p/100,H,OR)+T(x0+w*p/100+7,yy+H/2+z*.36,m?`매출의 ${p}%`:`앱이 회사 매출의 ${p}%`,z-1,OR,'start')}}
  return{s,h}});
 const riv=LC([['둥팡전쉬안(5월)',YL,[[24.4,43,'24.5월까지 1년'],[25.4,-39,'25.5월까지 1년',1],[26.4,18,'26.5월까지 1년']]],['월마트 중국(1월)',BL,[[23.08,6,'23.1월까지 1년'],[24.08,16,'24.1월까지 1년'],[25.08,17,'25.1월까지 1년',1],[26.08,23,'26.1월까지 1년']]],['허마(3월)',GN,[[24.25,7,'24.3월까지 1년',1],[25.25,27,'25.3월까지 1년'],[26.25,43,'26.3월까지 1년']]],['교개우선(12월)',PU,[[25,20,'24.12월까지 1년'],[26,6,'25.12월까지 1년']]]],{x0:23.08,x1:26.4,t:[[24,'24년 1월'],[25,'25년 1월'],[26,'26년 1월']],lo:-44,z:1,col:1,f:pc,u:'%',h:350,hm:320,rm:112,r:180});
 return sec('방송으로 알리고 자체상품으로 버는 회사',A.old('biz','먹거리·생활용품을 직접 기획해 방송·앱·매장에서 파는 회사'))
 +sec('교육을 팔고 상품 판매만 남음',box('부문별 매출과 YoY',U[1],brk))
 +sec('품목은 두 배로, 자체상품 매출은 정점의 88%',A.key('자체상품 수와 자체상품 반기 매출',U[1],key,'품목만 늘고 매출이 3 bil CNY에서 멈추면 회복에 그침'))
 +sec('1H26 54% 증가, 비교한 1H25는 46% 감소',box('반기 매출 YoY를 만든 것','%p',dec,'계산. 둥위후이 방송은 2024년 7월 매각')+box('같은 계절끼리 본 반기 매출, 둥위후이 방송 따로',U[1],pair,'계산. 1H26은 둥위후이 방송 뺀 1H24보다 7% 적음. 1H23은 교육 제외, 2H26은 씨티 예상'))
 +sec('진행자가 떠난 자리에 자체상품이 추월, 앱은 아직',box('연간 판매액, 자체상품과 남의 상품','bil '+cur,cross)+box('앱 유료 회원과 앱 매출 비중','만 명',app))
 +sec('매장과 자체상품을 가진 쪽이 더 빨리 큼',box('회사별 연간 판매 YoY, 괄호는 결산 달','%',riv)+who([['샘스클럽 중국',BL,'미국 월마트의 회원제 창고형 매장','2025년 말 매장 63곳, 유료 회원 1,070만 명','2025년 판매액 140 bil CNY 넘음(보도)'],['허마',GN,'알리바바의 신선식품 매장·배송','26년 3월까지 1년 판매액 107 bil CNY','1년 전 75, 2년 전 59 bil CNY'],['교개우선',PU,'유명인 방송으로 남의 상품을 파는 회사','2025년 판매액 16 bil CNY, 1H26은 7% 감소','더우인에서 같은 시청자를 두고 경쟁']]))
 +sec('방송 계정 18개에서 30개로, 광군제 판매 70% 증가',A.old('now','2H26'))
 +sec('진행자 퇴사로 하락, 자체상품 기대로 반등',A.old('price','주가·영업이익·PSR'))
 +A.why()};

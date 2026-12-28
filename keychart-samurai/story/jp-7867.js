PG['jp:7867']=A=>{/* 사업별 OPM 옛 분기: hist 의 smx */for(const l of A.c.sm.L)Object.entries(A.o.hx.smx[l[0]]||{}).forEach(([q,v])=>{const i=(+q.slice(2)-16)*4+ +q[0]-1;if(N0(l[1][i]))l[1][i]=v});if(A.c.sm.a)A.c.sm.a=0;const{S,o,c,N,X}=A,sec=(t,b)=>`<div class="sec">${t}</div>`+b,box=(h,u,b)=>`<section><h2>${h}${u?` <small>(${u})</small>`:''}</h2>${b}</section>`,who=L=>`</section><section><h2>경쟁사 소개</h2><div class="who">${L.map(w=>`<div style="--c:${w[1]}"><b>${w[0]}</b><i>${w[2]}</i><p>${w[3]}</p><p>${w[4]}</p></div>`).join('')}</div>`,nt=t=>`<div class="nt">${t}</div>`;
 /* 분기 날짜 축을 나눠 쓰는 칸: [이름,색,값,글자,'bar'|'line'] 모두 위로 자람 */
 const qp=(n,a0,P,o={})=>A.qt({n,a0,draw:(a,b,W)=>{const g=grd(W,a,b),m=g.m,z=m?14:19,lz=m?12:15;let s='',y0=0;const YE={},mk=(o.mk||[]).filter(q=>q[0]>=a&&q[0]<=b);
  if(mk.length)y0=m?20:28;
  P.forEach(([nm,c,V,F,ty],k)=>{const ph=m?(o.hm||[120])[k]||120:(o.h||[150])[k]||150;let tp=y0+lz*1.8;if(nm){s+=T(2,y0+z,nm,z,c,'start');tp=y0+z+lz*2}const bt=tp+ph,v=cut(V,g),mx=Math.max(...v),mn=Math.min(...v),neg=mn<0,y=ty=='bar'?sc(Math.min(0,mn),Math.max(0,mx),tp,bt-(neg?lz+4:0)):sc(mn,mx,tp,bt-lz-6);
   if(ty=='bar'){const tw=Math.max(...v.map(u=>tw0(F(u),1))),ev=m?Math.max(1,Math.ceil(tw*10.5/g.sw)):1,top=i=>{let q=y(V[i]);if(ev>1&&V[i]>=0)for(const j of[i-1,i+1])if(j>=a&&j<=b&&!N0(V[j]))q=Math.min(q,y(V[j]));return q};for(let i=a;i<=b;i++){const u=V[i];if(N0(u))continue;const t=F(u),H=Math.abs(y(u)-y(0));if(!k)YE[i]=top(i)-lz-10;s+=HB(i,g.x(i)-g.sw*.42,Math.min(y(u),y(0)),g.sw*.84,Math.max(1,H),i==b?YL:c)+((b-i)%ev?'':T(g.x(i),u<0?y(u)+lz+3:(i==b?y(u):top(i))-6,t,i==b?lz:m?Math.min(lz,g.sw*ev*.98/tw0(t,1)):szq(g,i,t,g.sw*.98,lz),i==b?YL:c))}s+=HL(8,y(0),W-8,y(0),'#4a5b69')}
   else{if(neg&&mx>0)s+=HL(8,y(0),W-8,y(0),'#5b6b78',1.5,'5 6');s+=all(ln(V,y,c,g,F,{sz:lz,w:m?3.5:4.5}))}
   y0=bt+(m?14:18)});
  let pre='';for(const q of mk)pre+=HL(g.x(q[0]),m?20:28,g.x(q[0]),YE[q[0]]||y0-(m?14:18),q[2]||'#5b6b78',2,'4 5');for(const q of mk){const w=tw0(q[1],m?12:17)/2;s+=T(Math.max(w+2,Math.min(W-w-2,g.x(q[0]))),m?14:20,q[1],m?12:17,q[2]||'#fff','middle',800,' class="ln"')}
  return{s:pre+s,h:y0-(m?8:10),tip:i=>ql(i)+P.map(p=>N0(p[2][i])?'':row(p[5]||p[0],p[3](p[2][i]),p[1])).join('')}}});
 /* 연도 축을 나눠 쓰는 칸: [이름,색,값,글자,'bar'|'line'] 모두 위로 자람 */
 const yp=(K,P,o={})=>A.put(W=>{const m=W<500,n=K.length,z=m?14:19,lz=m?13:18,st=(W-12)/n,x=i=>6+st*(i+.5);let s='',y0=0;P.forEach(([nm,c,V,F,ty],k)=>{const ph=m?(o.hm||[])[k]||95:(o.h||[])[k]||120,tp=y0+z+lz*2,bt=tp+ph,mx=Math.max(...V),mn=Math.min(...V),y=ty=='bar'?sc(0,mx,tp,bt):sc(mn-(mx-mn)*.12,mx,tp,bt-6);s+=T(2,y0+z,nm,z,c,'start');
   if(ty!='bar')s+=PT(V.map((v,i)=>(i?'L':'M')+x(i)+' '+y(v)).join(''),c,m?3.5:4.5);
   V.forEach((v,i)=>{const e=i==n-1,t=F(v),d=dt(K[i]+'<br>'+(o.tip?o.tip[k]:nm)+' '+t),w=tw0(t,1);s+=ty=='bar'?R(x(i)-st*.36,y(v),st*.72,bt-y(v),e?YL:c,d):`<circle cx="${x(i)}" cy="${y(v)}" r="${m?4:6}" fill="${e?YL:c}"${d}/>`;s+=T(x(i),y(v)-(ty=='bar'?6:m?9:12),t,Math.min(lz+(e?2:0),st*.98/w),e?YL:c,'middle',800,' class="ln"')});y0=bt+(m?10:14)});
  K.forEach((k,i)=>{const t=m?(o.K||K)[i].replace(/^20(\d\d)$/,"’$1"):K[i];s+=T(x(i),y0+(m?9:12),t,Math.min(m?13:17,st*.98/tw0(t,1)),'#fff','middle',700)});return{s,h:y0+(m?16:20)}});
 /* 연도 선: 값은 겹치면 빼고, 선 끝에 이름 */
 const lines=(L,q)=>A.put(W=>{const m=W<500,z=m?12:16,h=m?q.hm||330:q.h||370,r=m?q.rm||116:q.r||200,tf=q.sq?Math.sqrt:v=>v,x=v=>(m?12:24)+(v-q.x0)/(q.x1-q.x0)*(W-r-(m?24:48)),V=L.flatMap(l=>l[1].map(p=>p[1])),ax=q.ax?(m?18:24):0,y0=sc(tf(q.lo??0),tf(Math.max(...V)),28,h-32-ax),Y=v=>y0(tf(v)),F=q.f||(v=>f(v)),B=[];let s='';for(const t of q.t)s+=HL(x(t[0]),8,x(t[0]),h-28-ax,'#24303b')+(m&&t[2]?'':T(Math.max(tw0(t[1],m?12:16)/2+1,x(t[0])),h-8-ax,t[1],m?12:16,'#fff','middle',700));if(ax)s+=T((W-r)/2,h-5,q.ax,m?12:16,'#fff','middle',700);
  const bt=h-46-ax,E=L.map(l=>[Y(l[1].at(-1)[1])-2,l]).sort((a,b)=>a[0]-b[0]),gp=z*2+(m?9:11);const ex=l=>x(l[1].at(-1)[0]);for(let i=1;i<E.length;i++)for(let j=0;j<i;j++)if(!q.nl||Math.abs(ex(E[i][1])-ex(E[j][1]))<(m?88:150))E[i][0]=Math.max(E[i][0],E[j][0]+gp);if(!q.nl&&E.at(-1)[0]>bt)for(let i=E.length-1;i>=0;i--)E[i][0]=Math.min(E[i][0],i==E.length-1?bt:E[i+1][0]-gp);
  for(const[ey,l]of E){const w=tw0(l[0],z+1),a=x(l[1].at(-1)[0])+8;B.push([a,ey-z-1,a+w+4,ey+z+9])}
  for(const l of [...L].reverse())s+=PT(l[1].map((p,i)=>(i?'L':'M')+x(p[0])+' '+Y(p[1])).join(''),l[2],l[2]==YL?(m?4:5):3)+l[1].map(p=>`<circle cx="${x(p[0])}" cy="${Y(p[1])}" r="${m?3:4.5}" fill="${l[2]}"${dt(l[0]+'<br>'+(q.lab?q.lab(p[0]):p[0])+' '+F(p[1])+' '+(q.u||''))}/>`).join('');
  for(const l of q.nl?[]:L)l[1].slice(0,-1).forEach(p=>{const t=F(p[1]),w=tw0(t,z)/2,cx=Math.max(w+2,x(p[0]));for(const cy of [Y(p[1])-(m?7:9),Y(p[1])+z+(m?4:6)]){const b=[cx-w-2,cy-z,cx+w+2,cy+3];if(B.some(e=>b[0]<e[2]&&e[0]<b[2]&&b[1]<e[3]&&e[1]<b[3])||cy>h-30-ax)continue;if(L.some(k=>k!=l&&k[1].some(e=>Math.abs(x(e[0])-cx)<w+3&&Y(e[1])>cy-z-2&&Y(e[1])<cy+3)))continue;B.push(b);s+=T(cx,cy,t,z,l[2],'middle',800,' class="ln"');break}});
  for(const[ey,l]of E){const x0=x(l[1].at(-1)[0])+(m?8:12),zz=Math.min(z+1,(W-x0-2)/tw0(l[0],1));s+=T(x0,ey,l[0],zz,l[2],'start',800,' class="ln"')+T(x0,ey+z+(m?5:6),F(l[1].at(-1)[1]),z+(m?3:5),l[2],'start',800,' class="ln"')}
  return{s,h}});
 const T4=A.cv(S.opt),e=A.li(T4),U=A.u(T4),F=v=>f(v/U[0],U[2]);
 /* 최근 1년 영업이익과 팽이 유행 시점 */
 const wave=qp(e+1,T4.findIndex(v=>!N0(v)),[['',BL,T4,F,'bar','최근 1년 영업이익']],{h:[310],hm:[250],mk:[[11,'지난 팽이 정점','#dfe5ea'],[30,'새 팽이 출시',YL]]});
 /* 일본 매출과 일본 아이 수, 같은 연도 축 두 칸 */
 const kid=o.hx.kid,jp=o.hx.jp,ys=Object.keys(kid),JV=ys.map(y=>A.cy(y,jp[y])),J=A.u(JV);
 const path=yp(ys,[['일본 매출 ('+J[1]+')',GN,JV,v=>f(v/J[0],J[2]),'bar'],['15살 미만 아이 수 (만 명)',BL,ys.map(y=>kid[y]),v=>v.toLocaleString(),'line']],{h:[150,100],hm:[120,85]});
 /* 핫휠 한 브랜드와 다카라토미 전체 */
 const tt=[2019,2020,2021,2022,2023,2024,2025].map(y=>[y,[0,1,2,3].reduce((t,q)=>t+S.rev[(y-2016)*4+q]/S.fxq[(y-2016)*4+q],0)/1e9]),HW=[.926,.954,1.068,1.251,1.432,1.575,1.75];
 const car=A.put(W=>{const m=W<500,h=m?290:330,n=7,st=(W-16)/n,Y=v=>(h-66)*v/2.05,b=h-34;let s='';for(let i=0;i<n;i++){const x=8+i*st,w=st*.44,z=m?13:19;[[tt[i][1],YL,INK,0],[HW[i],OR,INK,1]].forEach(([v,c,t,k])=>{const X=x+st*.05+k*w,H=Y(v);s+=`<rect x="${X}" y="${b-H}" width="${w-2}" height="${H}" rx="${k?w*.3:2}" fill="${c}"${dt(`${2019+i} ${k?'핫휠':'다카라토미 전체'} ${f(v)} bil USD`)}/>`+T(X+w/2-1,b-H-7,f(v),z,c)});s+=T(x+st/2-1,h-8,2019+i,m?12:17,'#fff','middle',700)}return{s,h}},[['다카라토미 전체 매출',YL],['핫휠 매출',OR]]);
 return sec('부모가 놀던 것을 아이와 다시 구매',A.old('biz','미니카·팽이·뽑기를 만들어 파는 장난감 회사'))
 +sec('일본 다음 성장처, 미주 아닌 아시아',A.old('brk'))
 +sec('새 팽이 유행 13분기째, 지난 유행은 14분기째 정점',A.key('최근 1년 영업이익과 팽이 유행 시점',U[1],wave,'4Q26 이후에도 이익이 늘면 지난 유행과 다른 길'))
 +sec('아이는 259만 명 감소, 일본 매출은 1.8배',box('일본 매출과 일본 아이 수, 3월 결산','',path+nt('어른이 사는 토미카·뽑기가 아이 감소분을 메움')))
 +sec('핫휠 하나가 다카라토미 전체만 한 크기',box('핫휠 매출과 다카라토미 전체 매출, 연간','bil USD',car+who([['핫휠',OR,'미국 마텔의 1:64 미니카','2025년 매출 1.8 bil USD, 6년 새 1.9배','토미카가 미국·유럽에서 넘어야 할 상대'],['반다이',BL,'일본, 건담·원피스 장난감','2025년 장난감 매출 4.1 bil USD','캡슐토이와 카드에서 다카라토미와 직접 경쟁'],['포켓몬 회사',GN,'일본, 닌텐도 계열 비상장사','26년 2월 결산 매출 3.5 bil USD, 5년 새 3배','듀얼 마스터즈 카드와 같은 손님을 다툼']])))
 +sec('연말 관심은 작년과 비슷한 수준',A.old('now'))
 +sec('유행 상품이 뜨고 질 때마다 주가 출렁',A.old('price','주가·영업이익·PER'))
 +A.why()};

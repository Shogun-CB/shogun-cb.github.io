PG['us:HAS']=A=>{const{S,o,c,N,X}=A,sec=(t,b)=>`<div class="sec">${t}</div>`+b,box=(h,u,b)=>`<section><h2>${h}${u?` <small>(${u})</small>`:''}</h2>${b}</section>`,who=L=>`</section><section><h2>경쟁사 소개</h2><div class="who">${L.map(w=>`<div style="--c:${w[1]}"><b>${w[0]}</b><i>${w[2]}</i><p>${w[3]}</p><p>${w[4]}</p></div>`).join('')}</div>`,nt=t=>`<div class="nt">${t}</div>`;
 /* 연도 선: 값은 겹치면 빼고, 선 끝에 이름 */
 const lines=(L,q)=>A.put(W=>{const m=W<500,z=m?12:16,h=m?q.hm||330:q.h||370,r=m?q.rm||116:q.r||200,tf=q.sq?Math.sqrt:v=>v,x=v=>(m?12:24)+(v-q.x0)/(q.x1-q.x0)*(W-r-(m?24:48)),V=L.flatMap(l=>l[1].map(p=>p[1])),ax=q.ax?(m?18:24):0,y0=sc(tf(q.lo??0),tf(Math.max(...V)),28,h-32-ax),Y=v=>y0(tf(v)),F=q.f||(v=>f(v)),B=[];let s='';for(const t of q.t)s+=HL(x(t[0]),8,x(t[0]),h-28-ax,'#24303b')+(m&&t[2]?'':T(Math.max(tw0(t[1],m?12:16)/2+1,x(t[0])),h-8-ax,t[1],m?12:16,'#fff','middle',700));if(ax)s+=T((W-r)/2,h-5,q.ax,m?12:16,'#fff','middle',700);
  const bt=h-46-ax,E=L.map(l=>[Y(l[1].at(-1)[1])-2,l]).sort((a,b)=>a[0]-b[0]),gp=z*2+(m?9:11);const ex=l=>x(l[1].at(-1)[0]);for(let i=1;i<E.length;i++)for(let j=0;j<i;j++)if(!q.nl||Math.abs(ex(E[i][1])-ex(E[j][1]))<(m?88:150))E[i][0]=Math.max(E[i][0],E[j][0]+gp);if(!q.nl&&E.at(-1)[0]>bt)for(let i=E.length-1;i>=0;i--)E[i][0]=Math.min(E[i][0],i==E.length-1?bt:E[i+1][0]-gp);
  for(const[ey,l]of E){const w=tw0(l[0],z+1),a=x(l[1].at(-1)[0])+8;B.push([a,ey-z-1,a+w+4,ey+z+9])}
  for(const l of [...L].reverse())s+=PT(l[1].map((p,i)=>(i?'L':'M')+x(p[0])+' '+Y(p[1])).join(''),l[2],l[2]==YL?(m?4:5):3)+l[1].map(p=>`<circle cx="${x(p[0])}" cy="${Y(p[1])}" r="${m?3:4.5}" fill="${l[2]}"${dt(l[0]+'<br>'+(q.lab?q.lab(p[0]):p[0])+' '+F(p[1])+' '+(q.u||''))}/>`).join('');
  for(const l of q.nl?[]:L)l[1].slice(0,-1).forEach(p=>{const t=F(p[1]),w=tw0(t,z)/2,cx=Math.max(w+2,x(p[0]));for(const cy of [Y(p[1])-(m?7:9),Y(p[1])+z+(m?4:6)]){const b=[cx-w-2,cy-z,cx+w+2,cy+3];if(B.some(e=>b[0]<e[2]&&e[0]<b[2]&&b[1]<e[3]&&e[1]<b[3])||cy>h-30-ax)continue;if(L.some(k=>k!=l&&k[1].some(e=>Math.abs(x(e[0])-cx)<w+3&&Y(e[1])>cy-z-2&&Y(e[1])<cy+3)))continue;B.push(b);s+=T(cx,cy,t,z,l[2],'middle',800,' class="ln"');break}});
  for(const[ey,l]of E){const x0=x(l[1].at(-1)[0])+(m?8:12),zz=Math.min(z+1,(W-x0-2)/tw0(l[0],1));s+=T(x0,ey,l[0],zz,l[2],'start',800,' class="ln"')+T(x0,ey+z+(m?5:6),F(l[1].at(-1)[1]),z+(m?3:5),l[2],'start',800,' class="ln"')}
  return{s,h}});
 const M=t4(S.mg),V=t4(S.rev),e=A.li(M),a0=M.findIndex(v=>!N0(v)),sh=i=>M[i]/V[i]*100;
 /* 회사 매출 안에 매직을 겹침 */
 const nest=A.qt({n:e+1,a0,draw:(a,b,W)=>{const g=grd(W,a,b),m=g.m,h=m?340:390,Y=sc(0,Math.max(...cut(V,g)),30,h-6),z=m?12.5:18,ar=U=>{let d=`M${g.x(a)} ${h-6}`;for(let i=a;i<=b;i++)d+=`L${g.x(i)} ${Y(U[i])}`;return d+`L${g.x(b)} ${h-6}Z`};let s=PT(ar(V),'none',0,'#3f6f9f',.75)+PT(ar(M),'none',0,YL,.95);
  for(let i=a;i<=b;i++){const l=i==b,k=(b-i)%(m?3:2)==0;s+=`<rect class="hl" data-st="1" data-k="${i}" x="${g.x(i)-g.sw/2}" y="${Y(V[i])}" width="${g.sw}" height="${h-6-Y(V[i])}" fill="transparent"/>`;if(!k)continue;const an=l?'end':i==a?'start':'middle',x=g.x(i)+(l?-4:i==a?5:0);s+=T(l?x+4:x,Y(V[i])-(m?8:11),f(V[i]/1e9),z+(l?4:0),'#fff',an)+T(x,Y(M[i])-(m?7:10),pct(sh(i)),z+(l?(m?8:12):2),'#fff',an)+T(x,Y(M[i])+z+(m?6:9),f(M[i]/1e9),z+(l?3:0),INK,an)}
  s+=T(g.x(a)+(m?10:18),Y(V[a]*.72),'해즈브로 전체 매출',m?15:24,'#cfe0f1','start')+T(g.x(a)+(m?10:18),h-(m?18:24),'매직 매출',m?15:24,INK,'start');return{s,h,tip:i=>ql(i)+' 최근 1년'+row('전체 매출',f(V[i]/1e9)+' bil USD')+row('매직 매출',f(M[i]/1e9)+' bil USD',YL)+row('매직 비중',pct(sh(i)))}}});
 const Z=(a,...v)=>v.map((q,i)=>[a+i,q]),mg=[2022,2023,2024,2025].map(y=>[y,[0,1,2,3].reduce((t,q)=>t+S.mg[(y-2016)*4+q],0)/1e9]);
 const riv=lines([['매직',mg,YL],['포켓몬 회사',Z(2020,1.13,1.82,1.77,2.06,2.7,3.54),OR],['원피스 전체',Z(2020,.36,.4,.64,.78,.91,.93),BL]],{x0:2020,x1:2025,u:'bil USD',t:Z(2020,0,0,0,0,0,0).map(q=>[q[0],q[0]]),r:140,rm:84});
 return sec('5~7년씩 즐기고 두 달마다 새 카드를 구매',A.old('biz','매직 카드 게임과 장난감을 만들어 파는 회사'))
 +sec('카드·게임이 장난감 매출을 추월',A.old('brk'))
 +sec(`매직 비중 ${pct(sh(a0))} → ${pct(sh(e))}, 성장도 매직에 집중`,A.key('해즈브로 전체 매출과 매직 매출, 최근 1년 합계','bil USD, %는 매직 비중',nest,'27년 매직 매출이 줄면 나머지 사업으로는 못 메움'))
 +sec('이익 차이는 매출 차이보다 훨씬 큼',A.old('key','사업별 매출·영업이익, 위저즈(카드·게임)와 장난감'))
 +sec('매직 59% 성장한 해, 포켓몬도 31% 성장',box('매직·포켓몬 회사·원피스 연 매출','bil USD',riv+who([['포켓몬 회사',OR,'일본, 닌텐도 계열 비상장사','26년 2월 결산 매출 3.5 bil USD, 5년 새 3배','미국 카드 장터에서 매직 다음 2위'],['원피스 카드',BL,'일본 반다이남코의 만화 카드','원피스 상품 전체 26년 3월 결산 0.9 bil USD','장터 순위 네 분기 연속 3위, 만화 팬을 흡수'],['리프트바운드',PU,'미국 라이엇의 게임 롤 카드, 25년 출시','장터 순위 5위','온라인 게임 이용자를 카드 가게로 유입'],['마텔',GN,'미국, 바비 인형과 핫휠 미니카','2025년 매출 5.4 bil USD, 10년째 제자리','월마트·타깃의 장난감 진열대에서 경쟁']])))
 +sec('4Q26, 매직이 2년 만에 감소 전망',A.old('now'))
 +sec('영업이익은 10년 1.7배, PER은 하락',A.old('price','주가·영업이익·PER'))
 +A.why()};

PG['hk:09992']=A=>{const{S,o,c,N,X}=A,sec=(t,b)=>`<div class="sec">${t}</div>`+b,box=(h,u,b)=>`<section><h2>${h}${u?` <small>(${u})</small>`:''}</h2>${b}</section>`,who=L=>`</section><section><h2>경쟁사 소개</h2><div class="who">${L.map(w=>`<div style="--c:${w[1]}"><b>${w[0]}</b><i>${w[2]}</i><p>${w[3]}</p><p>${w[4]}</p></div>`).join('')}</div>`,nt=t=>`<div class="nt">${t}</div>`;
 /* 연도 선: 값은 겹치면 빼고, 선 끝에 이름 */
 const lines=(L,q)=>A.put(W=>{const m=W<500,z=m?12:16,h=m?q.hm||330:q.h||370,r=m?q.rm||116:q.r||200,tf=q.sq?Math.sqrt:v=>v,x=v=>(m?12:24)+(v-q.x0)/(q.x1-q.x0)*(W-r-(m?24:48)),V=L.flatMap(l=>l[1].map(p=>p[1])),ax=q.ax?(m?18:24):0,y0=sc(tf(q.lo??0),tf(Math.max(...V)),28,h-32-ax),Y=v=>y0(tf(v)),F=q.f||(v=>f(v)),B=[];let s='';for(const t of q.t)s+=HL(x(t[0]),8,x(t[0]),h-28-ax,'#24303b')+(m&&t[2]?'':T(Math.max(tw0(t[1],m?12:16)/2+1,x(t[0])),h-8-ax,t[1],m?12:16,'#fff','middle',700));if(ax)s+=T((W-r)/2,h-5,q.ax,m?12:16,'#fff','middle',700);
  const bt=h-46-ax,E=L.map(l=>[Y(l[1].at(-1)[1])-2,l]).sort((a,b)=>a[0]-b[0]),gp=z*2+(m?9:11);const ex=l=>x(l[1].at(-1)[0]);for(let i=1;i<E.length;i++)for(let j=0;j<i;j++)if(!q.nl||Math.abs(ex(E[i][1])-ex(E[j][1]))<(m?88:150))E[i][0]=Math.max(E[i][0],E[j][0]+gp);if(!q.nl&&E.at(-1)[0]>bt)for(let i=E.length-1;i>=0;i--)E[i][0]=Math.min(E[i][0],i==E.length-1?bt:E[i+1][0]-gp);
  for(const[ey,l]of E){const w=tw0(l[0],z+1),a=x(l[1].at(-1)[0])+8;B.push([a,ey-z-1,a+w+4,ey+z+9])}
  for(const l of [...L].reverse())s+=PT(l[1].map((p,i)=>(i?'L':'M')+x(p[0])+' '+Y(p[1])).join(''),l[2],l[2]==YL?(m?4:5):3)+l[1].map(p=>`<circle cx="${x(p[0])}" cy="${Y(p[1])}" r="${m?3:4.5}" fill="${l[2]}"${dt(l[0]+'<br>'+(q.lab?q.lab(p[0]):p[0])+' '+F(p[1])+' '+(q.u||''))}/>`).join('');
  for(const l of q.nl?[]:L)l[1].slice(0,-1).forEach(p=>{const t=F(p[1]),w=tw0(t,z)/2,cx=Math.max(w+2,x(p[0]));for(const cy of [Y(p[1])-(m?7:9),Y(p[1])+z+(m?4:6)]){const b=[cx-w-2,cy-z,cx+w+2,cy+3];if(B.some(e=>b[0]<e[2]&&e[0]<b[2]&&b[1]<e[3]&&e[1]<b[3])||cy>h-30-ax)continue;if(L.some(k=>k!=l&&k[1].some(e=>Math.abs(x(e[0])-cx)<w+3&&Y(e[1])>cy-z-2&&Y(e[1])<cy+3)))continue;B.push(b);s+=T(cx,cy,t,z,l[2],'middle',800,' class="ln"');break}});
  for(const[ey,l]of E){const x0=x(l[1].at(-1)[0])+(m?8:12),zz=Math.min(z+1,(W-x0-2)/tw0(l[0],1));s+=T(x0,ey,l[0],zz,l[2],'start',800,' class="ln"')+T(x0,ey+z+(m?5:6),F(l[1].at(-1)[1]),z+(m?3:5),l[2],'start',800,' class="ln"')}
  return{s,h}});
 const tot=A.cv(S.rev),lab=A.cv(S.lab),rest=tot.map((v,i)=>N0(v)||N0(lab[i])?null:v-lab[i]),e=A.li(lab),U=A.u(rest),F=v=>f(v/U[0],U[2]),y1=V=>pc(Math.abs(V[e]/V[e-1]-1)*100);
 /* 위 = 나머지 전부, 아래 = 라부부 */
 const mir=A.qt({n:e+1,a0:8,draw:(a,b,W,off=new Set())=>{const g=grd(W,a,b),h=g.m?300:370,mp=off.has('라부부 뺀 나머지')?0:Math.max(...cut(rest,g)),mq=off.has('라부부')?0:Math.max(...cut(lab,g)),k=(h-70)/(mp+mq||1),o0=34+mp*k,z=g.m?12:18;let s='';
  for(let i=a;i<=b;i++){const w=g.sw*.96,x=g.x(i)-w/2;for(const[V,c,up,nm]of[[rest,GN,1,'라부부 뺀 나머지'],[lab,YL,0,'라부부']]){if(off.has(nm)||N0(V[i]))continue;const H=V[i]*k,t=F(V[i]),zz=fit(z,g.sw,[t]);s+=HB(i,x,up?o0-H-1:o0+1,w,H,c)+T(g.x(i),up?o0-H-7:o0+H+zz+4,t,zz,c)}}
  s+=T(14,o0-(g.m?64:88),'라부부 뺀 나머지',g.m?16:25,GN,'start')+T(14,o0+(g.m?46:66),'라부부',g.m?16:25,YL,'start');return{s,h,tip:i=>ql(i)+row('라부부 뺀 나머지',F(rest[i]),GN)+row('라부부',F(lab[i]),YL)+`<br>라부부 비중 ${pct(lab[i]/tot[i]*100)}`}}});
 /* 캐릭터마다 반기 매출이 0.1 bil 을 넘은 때를 맞춰 겹침 */
 const CH=[['라부부','lab',YL],['트윙클트윙클','twi',GN],['크라이베이비','cry',OR],['스컬판다','sku',BL],['히로노','hir',PU]].map(q=>{const i=S[q[1]].findIndex(v=>v>1e8),V=A.cv(S[q[1]]);return[q[0],V.slice(i,e+1).map((v,k)=>[k+1,v/U[0]]),q[2]]}),mx=Math.max(...CH.map(q=>q[1].length));
 const coh=lines(CH,{x0:1,x1:mx,sq:1,u:U[1],ax:'반기 매출 0.1 bil CNY를 넘은 뒤 지난 반기 수',t:[...Array(mx)].map((_,i)=>[i+1,i+1]),lab:k=>k+'번째 반기',h:400,hm:360,r:130,rm:80});
 const pm=[2021,2022,2023,2024,2025].map(y=>{const i=(y-2016)*2;return[y,(S.rev[i]/S.fxq[i]+S.rev[i+1]/S.fxq[i+1])/1e9]});
 const riv=lines([['팝마트',pm,YL],['펀코',[[2016,.427],[2017,.516],[2018,.686],[2019,.795],[2020,.653],[2021,1.029],[2022,1.323],[2023,1.096],[2024,1.05],[2025,.908]],OR],['젤리캣',[[2022,.18],[2023,.249],[2024,.426],[2025,.593]],BL],['탑토이',[[2023,.206],[2024,.265],[2025,.499]],PU]],{x0:2016,x1:2025,sq:1,u:'bil USD',t:[...Array(10)].map((_,i)=>[2016+i,2016+i,i%3]),r:110,rm:66});
 return sec('원하는 인형이 나올 때까지 또 구매',A.old('biz','작가 캐릭터를 속이 안 보이는 상자에 담아 직영점에서 파는 회사'))
 +sec('해외가 먼저 꺾이고 중국이 받침',A.old('brk'))
 +sec('트윙클트윙클, 라부부보다 2년 반 먼저 2.4 bil',A.key('캐릭터별 반기 매출, 유행 시작 뒤',U[1],coh,'트윙클트윙클이 5 bil을 못 넘으면 라부부 빈자리가 남음'))
 +sec(`라부부 반년 새 ${y1(lab)}% 감소, 나머지는 ${y1(rest)}% 감소`,box('반기 매출, 라부부와 나머지',U[1],mir))
 +sec('유행이 식은 펀코, 3년째 매출 감소',box('캐릭터 인형 회사 연 매출','bil USD',riv+who([['펀코',OR,'미국, 영화·만화 주인공 플라스틱 피규어','2025년 매출 0.9 bil USD, 영업적자','남의 캐릭터로 수집 유행을 탔고 2022년이 정점'],['젤리캣',BL,'영국, 봉제 인형. 비상장','2025년 매출 0.6 bil USD, 3년 새 약 3배','어른이 모으고 가방에 다는 인형으로 경쟁'],['탑토이',PU,'중국, 잡화점 미니소의 장난감 가게','2025년 매출 0.5 bil USD, 88% 증가. 매장 307곳','중국 쇼핑몰에서 같은 뽑기 상자를 판매']])))
 +sec('3Q26 45~50% 감소 뒤, 바닥 확인 분기',A.old('now'))
 +sec('영업이익이 뛴 2024년 급등, 꺾이자 급락',A.old('price','주가·영업이익·PSR'))
 +A.why()};

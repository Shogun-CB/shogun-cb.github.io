PG['jp:7832']=A=>{const{S,o,c,N,X}=A,sec=(t,b)=>`<div class="sec">${t}</div>`+b,box=(h,u,b)=>`<section><h2>${h}${u?` <small>(${u})</small>`:''}</h2>${b}</section>`,who=L=>`</section><section><h2>경쟁사 소개</h2><div class="who">${L.map(w=>`<div style="--c:${w[1]}"><b>${w[0]}</b><i>${w[2]}</i><p>${w[3]}</p><p>${w[4]}</p></div>`).join('')}</div>`,nt=t=>`<div class="nt">${t}</div>`;
 /* 연도 선: 값은 겹치면 빼고, 선 끝에 이름 */
 const lines=(L,q)=>A.put(W=>{const m=W<500,z=m?12:16,h=m?q.hm||330:q.h||370,r=m?q.rm||116:q.r||200,tf=q.sq?Math.sqrt:v=>v,x=v=>(m?12:24)+(v-q.x0)/(q.x1-q.x0)*(W-r-(m?24:48)),V=L.flatMap(l=>l[1].map(p=>p[1])),ax=q.ax?(m?18:24):0,y0=sc(tf(q.lo??0),tf(Math.max(...V)),28,h-32-ax),Y=v=>y0(tf(v)),F=q.f||(v=>f(v)),B=[];let s='';for(const t of q.t)s+=HL(x(t[0]),8,x(t[0]),h-28-ax,'#24303b')+(m&&t[2]?'':T(Math.max(tw0(t[1],m?12:16)/2+1,x(t[0])),h-8-ax,t[1],m?12:16,'#fff','middle',700));if(ax)s+=T((W-r)/2,h-5,q.ax,m?12:16,'#fff','middle',700);
  const bt=h-46-ax,E=L.map(l=>[Y(l[1].at(-1)[1])-2,l]).sort((a,b)=>a[0]-b[0]),gp=z*2+(m?9:11);const ex=l=>x(l[1].at(-1)[0]);for(let i=1;i<E.length;i++)for(let j=0;j<i;j++)if(!q.nl||Math.abs(ex(E[i][1])-ex(E[j][1]))<(m?88:150))E[i][0]=Math.max(E[i][0],E[j][0]+gp);if(!q.nl&&E.at(-1)[0]>bt)for(let i=E.length-1;i>=0;i--)E[i][0]=Math.min(E[i][0],i==E.length-1?bt:E[i+1][0]-gp);
  for(const[ey,l]of E){const w=tw0(l[0],z+1),a=x(l[1].at(-1)[0])+8;B.push([a,ey-z-1,a+w+4,ey+z+9])}
  for(const l of [...L].reverse())s+=PT(l[1].map((p,i)=>(i?'L':'M')+x(p[0])+' '+Y(p[1])).join(''),l[2],l[2]==YL?(m?4:5):3)+l[1].map(p=>`<circle cx="${x(p[0])}" cy="${Y(p[1])}" r="${m?3:4.5}" fill="${l[2]}"${dt(l[0]+'<br>'+(q.lab?q.lab(p[0]):p[0])+' '+F(p[1])+' '+(q.u||''))}/>`).join('');
  for(const l of q.nl?[]:L)l[1].slice(0,-1).forEach(p=>{const t=F(p[1]),w=tw0(t,z)/2,cx=Math.max(w+2,x(p[0]));for(const cy of [Y(p[1])-(m?7:9),Y(p[1])+z+(m?4:6)]){const b=[cx-w-2,cy-z,cx+w+2,cy+3];if(B.some(e=>b[0]<e[2]&&e[0]<b[2]&&b[1]<e[3]&&e[1]<b[3])||cy>h-30-ax)continue;if(L.some(k=>k!=l&&k[1].some(e=>Math.abs(x(e[0])-cx)<w+3&&Y(e[1])>cy-z-2&&Y(e[1])<cy+3)))continue;B.push(b);s+=T(cx,cy,t,z,l[2],'middle',800,' class="ln"');break}});
  for(const[ey,l]of E){const x0=x(l[1].at(-1)[0])+(m?8:12),zz=Math.min(z+1,(W-x0-2)/tw0(l[0],1));s+=T(x0,ey,l[0],zz,l[2],'start',800,' class="ln"')+T(x0,ey+z+(m?5:6),F(l[1].at(-1)[1]),z+(m?3:5),l[2],'start',800,' class="ln"')}
  return{s,h}});
 /* 캐릭터 순위가 바뀌는 띠 */
 const IP=o.hx.ip,Yr=['2020','2021','2022','2023','2024','2025','2026','최근 1년'],K=[['건담',BL],['드래곤볼',OR],['원피스',YL]],IV0=K.map(k=>Yr.map(y=>A.cy(y=='최근 1년'?2026:y,IP[k[0]][y]))),U=A.u(IV0.flat()),F=v=>f(v/U[0],U[2]);
 const flow=A.put((W,off)=>{const m=W<500,h=m?350:400,n=Yr.length,rr=4,IV=IV0.map((v,i)=>off.has(K[i][0])?v.map(()=>0):v),st=(W-rr)/n,bw=st*(m?.72:.6),sum=Yr.map((_,j)=>IV.reduce((t,v)=>t+v[j],0)),k=(h-72)/Math.max(1,...sum),bot=h-34,P=Yr.map((_,j)=>{let y=bot;const r={};K.map((_,i)=>i).sort((a,b)=>IV[a][j]-IV[b][j]).forEach(i=>{const H=IV[i][j]*k;y-=H;r[i]=[y,H]});r.t=y;return r});let s='';
  for(let i=0;i<3;i++)for(let j=0;j<n-1;j++){const[a,ah]=P[j][i],[b,bh]=P[j+1][i],x0=j*st+st/2+bw/2,x1=(j+1)*st+st/2-bw/2,c=(x0+x1)/2;s+=`<path d="M${x0} ${a}C${c} ${a} ${c} ${b} ${x1} ${b}V${b+bh}C${c} ${b+bh} ${c} ${a+ah} ${x0} ${a+ah}Z" fill="${K[i][1]}" opacity=".4"/>`}
  for(let j=0;j<n;j++){const cx=j*st+st/2;for(let i=0;i<3;i++){const[y,H]=P[j][i],z=m?13:19;s+=R(cx-bw/2,y,bw,H,K[i][1],dt(`${Yr[j]}${j<n-1?'년 3월 결산':''}<br>${K[i][0]} ${F(IV[i][j])} ${U[1]}`))+(H>z?T(cx,y+H/2+z*.36,F(IV[i][j]),z,INK):'')}s+=T(cx,P[j].t-8,F(sum[j]),m?14:21)+T(cx,h-9,j==n-1&&m?'1년':Yr[j],m?12:16,'#fff','middle',700)}
  return{s,h}},K);
 /* 장난감 이익과 게임 이익 */
 const tp=A.cv(t4(S.toy.map((v,i)=>N0(S.tom[i])?null:v*S.tom[i]/100))),gp=A.cv(t4(S.dgo)),V=A.u(tp),e=A.li(tp),G=v=>f(v/V[0],V[2]);
 const pr=A.qt({n:e+1,a0:tp.findIndex(v=>!N0(v)),draw:(a,b,W,off=new Set())=>{const g=grd(W,a,b),h=g.m?290:350,L=[[tp,YL,'장난감'],[gp,BL,'게임']].filter(l=>!off.has(l[2])),v=[0,...L.flatMap(l=>cut(l[0],g))],Y=sc(Math.min(...v),Math.max(...v),30,h-26);let s=HL(10,Y(0),W-10,Y(0),'#6b7a88');
  for(const l of L){let d=`M${g.x(a)} ${Y(0)}`;for(let i=a;i<=b;i++)d+=`L${g.x(i)} ${Y(l[0][i])}`;s+=PT(d+`L${g.x(b)} ${Y(0)}Z`,'none',0,l[1],.28)}
  s+=T(W-(g.m?50:64),Y(tp[b])-(g.m?4:6),'장난감',g.m?16:24,YL,'end',800,' class="ln"')+T(W-10,Y(gp[b])+(g.m?22:32),'게임',g.m?16:24,BL,'end',800,' class="ln"');return{s:s+(L.length?all(...L.map(l=>ln(l[0],Y,l[1],g,G,{w:4,sz:g.m?12:17}))):''),h,tip:i=>ql(i)+' 최근 1년'+L.map(l=>row(l[2],G(l[0][i])+' '+V[1],l[1])).join('')}}});
 const bt=[2018,2019,2020,2021,2022,2023,2024,2025].map(y=>[y,[0,1,2,3].reduce((t,q)=>t+S.toy[(y-2016)*4+q]/S.fxq[(y-2016)*4+q],0)/1e9]);
 const Z=(a,...v)=>v.map((q,i)=>[a+i,q]),riv=lines([['반다이 장난감',bt,YL],['레고',Z(2016,37.9/6.73,35/6.6,36.4/6.31,38.5/6.67,43.7/6.54,55.3/6.29,64.6/7.07,65.9/6.89,74.3/6.89,83.5/6.6),GN],['마텔',Z(2016,5.45,4.88,4.51,4.5,4.59,5.46,5.43,5.44,5.38,5.351),BL],['포켓몬 회사',Z(2020,1.13,1.82,1.77,2.06,2.7,3.54),OR]],{x0:2016,x1:2025,sq:1,lo:.6,u:'bil USD',t:Z(2016,...Array(10).fill(0)).map((q,i)=>[q[0],q[0],i%3]),h:390,hm:350,r:130,rm:80});
 return sec('방송 한 편이 카드·모형·게임으로',A.old('biz','만화 주인공을 카드·프라모델·게임으로 만들어 파는 회사'))
 +sec('매출 절반이 장난감, 성장도 장난감',A.old('brk'))
 +sec('드래곤볼이 빠진 자리를 건담이 메움',A.key('건담·드래곤볼·원피스 연 매출, 3월 결산',U[1],flow,'세 캐릭터 합이 줄면 남은 후보는 27년 나루토 카드뿐'))
 +sec(`장난감 이익, 게임의 ${f(tp[e]/gp[e])}배`,box('최근 1년 영업이익, 장난감과 게임',V[1],pr))
 +sec('포켓몬 회사가 5년 새 3배로 추격',box('장난감·카드 회사 연 매출','bil USD',riv+who([['포켓몬 회사',OR,'일본, 닌텐도 계열 비상장사','26년 2월 결산 매출 3.5 bil USD','포켓몬 카드로 원피스·드래곤볼 카드와 정면 경쟁'],['레고',GN,'덴마크, 조립 블록. 비상장','2025년 매출 13 bil USD, 세계 최대','어른 수집가를 두고 건담 프라모델과 경쟁'],['마텔',BL,'미국, 바비 인형과 핫휠 미니카','2025년 매출 5.4 bil USD, 10년째 제자리','해외 장난감 매장의 진열 자리에서 경쟁']])))
 +sec('4Q26, 전망은 상향인데 성장은 둔화',A.old('now'))
 +sec('10년 영업이익 3배, PER은 15~39배 왕복',A.old('price','주가·영업이익·PER'))
 +A.why()};

PG['jp:9766']=A=>{/* 사업별 OPM 옛 분기: hist 의 smx */for(const l of A.c.sm.L)Object.entries(A.o.hx.smx[l[0]]||{}).forEach(([q,v])=>{const i=(+q.slice(2)-16)*4+ +q[0]-1;if(N0(l[1][i]))l[1][i]=v});if(A.c.sm.a)A.c.sm.a=0;const{S,o,c,N,X}=A,sec=(t,b)=>`<div class="sec">${t}</div>`+b,box=(h,u,b)=>`<section><h2>${h}${u?` <small>(${u})</small>`:''}</h2>${b}</section>`,who=L=>`</section><section><h2>경쟁사 소개</h2><div class="who">${L.map(w=>`<div style="--c:${w[1]}"><b>${w[0]}</b><i>${w[2]}</i><p>${w[3]}</p><p>${w[4]}</p></div>`).join('')}</div>`,nt=t=>`<div class="nt">${t}</div>`;
 /* 분기 날짜 축을 나눠 쓰는 칸: [이름,색,값,글자,'bar'|'line'] 모두 위로 자람 */
 const qp=(n,a0,P,o={})=>A.qt({n,a0,draw:(a,b,W)=>{const g=grd(W,a,b),m=g.m,z=m?14:19,lz=m?12:15;let s='',y0=0;const YE={},mk=(o.mk||[]).filter(q=>q[0]>=a&&q[0]<=b);
  if(mk.length)y0=m?20:28;
  P.forEach(([nm,c,V,F,ty],k)=>{const ph=m?(o.hm||[120])[k]||120:(o.h||[150])[k]||150;let tp=y0+lz*1.8;if(nm){s+=T(2,y0+z,nm,z,c,'start');tp=y0+z+lz*2}const bt=tp+ph,v=cut(V,g),mx=Math.max(...v),mn=Math.min(...v),neg=mn<0,y=ty=='bar'?sc(Math.min(0,mn),Math.max(0,mx),tp,bt-(neg?lz+4:0)):sc(mn,mx,tp,bt-lz-6);
   if(ty=='bar'){const tw=Math.max(...v.map(u=>tw0(F(u),1))),ev=m?Math.max(1,Math.ceil(tw*10.5/g.sw)):1,top=i=>{let q=y(V[i]);if(ev>1&&V[i]>=0)for(const j of[i-1,i+1])if(j>=a&&j<=b&&!N0(V[j]))q=Math.min(q,y(V[j]));return q};for(let i=a;i<=b;i++){const u=V[i];if(N0(u))continue;const t=F(u),H=Math.abs(y(u)-y(0));if(!k)YE[i]=top(i)-lz-10;s+=HB(i,g.x(i)-g.sw*.42,Math.min(y(u),y(0)),g.sw*.84,Math.max(1,H),i==b?YL:c)+((b-i)%ev?'':T(g.x(i),u<0?y(u)+lz+3:(i==b?y(u):top(i))-6,t,i==b?lz:m?Math.min(lz,g.sw*ev*.98/tw0(t,1)):szq(g,i,t,g.sw*.98,lz),i==b?YL:c))}s+=HL(8,y(0),W-8,y(0),'#4a5b69')}
   else{if(neg&&mx>0)s+=HL(8,y(0),W-8,y(0),'#5b6b78',1.5,'5 6');s+=all(ln(V,y,c,g,F,{sz:lz,w:m?3.5:4.5}))}
   y0=bt+(m?14:18)});
  let pre='';for(const q of mk)pre+=HL(g.x(q[0]),m?20:28,g.x(q[0]),YE[q[0]]||y0-(m?14:18),q[2]||'#5b6b78',2,'4 5');for(const q of mk){const w=tw0(q[1],m?12:17)/2;s+=T(Math.max(w+2,Math.min(W-w-2,g.x(q[0]))),m?14:20,q[1],m?12:17,q[2]||'#fff','middle',800,' class="ln"')}
  return{s:pre+s,h:y0-(m?8:10),tip:i=>ql(i)+P.map(p=>N0(p[2][i])?'':row(p[5]||p[0],p[3](p[2][i]),p[1])).join('')}}});
 /* 연도 선: 값은 겹치면 빼고, 선 끝에 이름 */
 const lines=(L,q)=>A.put(W=>{const m=W<500,z=m?12:16,h=m?q.hm||330:q.h||370,r=m?q.rm||116:q.r||200,tf=q.sq?Math.sqrt:v=>v,x=v=>(m?12:24)+(v-q.x0)/(q.x1-q.x0)*(W-r-(m?24:48)),V=L.flatMap(l=>l[1].map(p=>p[1])),ax=q.ax?(m?18:24):0,y0=sc(tf(q.lo??0),tf(Math.max(...V)),28,h-32-ax),Y=v=>y0(tf(v)),F=q.f||(v=>f(v)),B=[];let s='';for(const t of q.t)s+=HL(x(t[0]),8,x(t[0]),h-28-ax,'#24303b')+(m&&t[2]?'':T(Math.max(tw0(t[1],m?12:16)/2+1,x(t[0])),h-8-ax,t[1],m?12:16,'#fff','middle',700));if(ax)s+=T((W-r)/2,h-5,q.ax,m?12:16,'#fff','middle',700);
  const bt=h-46-ax,E=L.map(l=>[Y(l[1].at(-1)[1])-2,l]).sort((a,b)=>a[0]-b[0]),gp=z*2+(m?9:11);const ex=l=>x(l[1].at(-1)[0]);for(let i=1;i<E.length;i++)for(let j=0;j<i;j++)if(!q.nl||Math.abs(ex(E[i][1])-ex(E[j][1]))<(m?88:150))E[i][0]=Math.max(E[i][0],E[j][0]+gp);if(!q.nl&&E.at(-1)[0]>bt)for(let i=E.length-1;i>=0;i--)E[i][0]=Math.min(E[i][0],i==E.length-1?bt:E[i+1][0]-gp);
  for(const[ey,l]of E){const w=tw0(l[0],z+1),a=x(l[1].at(-1)[0])+8;B.push([a,ey-z-1,a+w+4,ey+z+9])}
  for(const l of [...L].reverse())s+=PT(l[1].map((p,i)=>(i?'L':'M')+x(p[0])+' '+Y(p[1])).join(''),l[2],l[2]==YL?(m?4:5):3)+l[1].map(p=>`<circle cx="${x(p[0])}" cy="${Y(p[1])}" r="${m?3:4.5}" fill="${l[2]}"${dt(l[0]+'<br>'+(q.lab?q.lab(p[0]):p[0])+' '+F(p[1])+' '+(q.u||''))}/>`).join('');
  for(const l of q.nl?[]:L)l[1].slice(0,-1).forEach(p=>{const t=F(p[1]),w=tw0(t,z)/2,cx=Math.max(w+2,x(p[0]));for(const cy of [Y(p[1])-(m?7:9),Y(p[1])+z+(m?4:6)]){const b=[cx-w-2,cy-z,cx+w+2,cy+3];if(B.some(e=>b[0]<e[2]&&e[0]<b[2]&&b[1]<e[3]&&e[1]<b[3])||cy>h-30-ax)continue;if(L.some(k=>k!=l&&k[1].some(e=>Math.abs(x(e[0])-cx)<w+3&&Y(e[1])>cy-z-2&&Y(e[1])<cy+3)))continue;B.push(b);s+=T(cx,cy,t,z,l[2],'middle',800,' class="ln"');break}});
  for(const[ey,l]of E){const x0=x(l[1].at(-1)[0])+(m?8:12),zz=Math.min(z+1,(W-x0-2)/tw0(l[0],1));s+=T(x0,ey,l[0],zz,l[2],'start',800,' class="ln"')+T(x0,ey+z+(m?5:6),F(l[1].at(-1)[1]),z+(m?3:5),l[2],'start',800,' class="ln"')}
  return{s,h}});
 const D=A.cv(S.rev.map((v,i)=>N0(v)||N0(S.dgs[i])?null:v*S.dgs[i]/100)),e=A.li(D),U=A.u(D),F=v=>f(v/U[0],U[2]);
 /* 디지털 게임 분기 매출과 YoY */
 const DY=yy(S.rev.map((v,i)=>N0(v)||N0(S.dgs[i])?null:v*S.dgs[i]/100)),lay=qp(e+1,D.findIndex(v=>!N0(v)),[['분기 매출 ('+U[1]+')',BL,D,F,'bar'],['매출 YoY (%, 엔 기준)',OR,DY,v=>pct(v).replace('+',''),'line']],{h:[150,100],hm:[150,110]});
 /* 내려받기 계단 */
 const SP=[[2023.16,6],[2024.03,7],[2025.29,8.5],[2025.71,9],[2026.04,9.5],[2026.27,10]];
 const step=A.put(W=>{const m=W<500,h=m?260:310,z=m?14:21,x=v=>(m?18:30)+(v-2023.1)/(2026.95-2023.1)*(W-(m?36:60)),Y=sc(4.5,10.4,30,h-34);let d=`M${x(2023.16)} ${h-32}`,s='';for(let y=2024;y<=2026;y++)s+=HL(x(y),10,x(y),h-30,'#24303b')+T(x(y),h-8,y,m?12.5:17,'#fff','middle',700);
  SP.forEach((p,i)=>d+=(i?`H${x(p[0])}`:'')+`V${Y(p[1])}`);s+=PT(d+`H${W-10}V${h-32}Z`,GN,m?3:4,GN,1).replace('fill="'+GN+'"','fill="#2b4a41"');SP.forEach((p,i)=>{const t=(p[1]%1?p[1].toFixed(1):p[1])+(i&&i<5?'':'억 회');s+=`<circle cx="${x(p[0])}" cy="${Y(p[1])}" r="${m?4:7}" fill="${GN}"${dt(`${Math.floor(p[0])}년 ${Math.round((p[0]%1)*12)+1}월<br>누적 ${p[1]}억 회`)}/>`+T(i==5?x(p[0])+(m?4:10):x(p[0])+(i?0:(m?24:34)),Y(p[1])-(m?8:13),t,i==5?z+5:z,i==5?YL:'#fff',i&&i<5?(i==4?'end':'middle'):i?'middle':'middle',800,' class="ln"')});return{s,h}});
 /* 이에이와 코나미 디지털 게임 */
 const yr=y=>[0,1,2,3].reduce((t,q)=>{const i=(y-2017)*4+1+q;return t+S.rev[i]*S.dgs[i]/100/S.fxq[i]},0)/1e9,Z=(a,...v)=>v.map((q,i)=>[a+i,q]);
 const ix=(L)=>L.map(p=>[p[0],p[1]/L[0][1]*100]),ko=[2021,2022,2023,2024,2025,2026].map(y=>[y,yr(y)*1000]),ea=Z(2021,5.63,6.99,7.43,7.56,7.46,7.53),tt=Z(2021,120,204,234.5,297.5,410.9,531.4);
 const riv=lines([['코나미 디지털 게임',ix([2021,2022,2023,2024,2025,2026].map(y=>[y,[0,1,2,3].reduce((t,q)=>{const i=(y-2017)*4+1+q;return t+S.rev[i]*S.dgs[i]},0)])),YL],['이에이',ix(ea),BL],['포켓몬 회사',ix(tt),OR]],{x0:2021,x1:2026,sq:1,lo:60,f:v=>pc(v),t:Z(2021,0,0,0,0,0,0).map(q=>[q[0],q[0]]),h:360,hm:330,r:190,rm:112});
 return sec('주말 경기가 끝나면 새 선수를 판매',A.old('biz','공짜 축구·야구 게임 안에서 선수 뽑기를 파는 회사'))
 +sec('매출 80%가 디지털 게임',A.old('brk'))
 +sec('3년째 감소한 분기 없음, 3Q26은 50% 증가',A.key('디지털 게임 분기 매출과 YoY','',lay,'월드컵 없는 2027년에도 YoY가 플러스면 이익 근거 유지'))
 +sec('최근 1년, 넉 달마다 5천만 회 추가',box('이풋볼 누적 내려받기','억 회',step))
 +sec('이에이는 5년간 1.3배, 코나미는 1.8배',box('게임·카드 회사 연 매출','21년 결산 = 100',riv+who([['이에이',BL,'미국, 축구 게임 FC 시리즈. 비상장 전환','26년 3월 결산 매출 7.5 bil USD','FC 모바일이 이풋볼의 직접 상대. 모바일 매출은 2년째 감소'],['포켓몬 회사',OR,'일본, 닌텐도 계열 비상장사','26년 2월 결산 매출 531 bil JPY, 5년 새 4배 넘게','포켓몬 카드가 유희왕 카드의 손님을 흡수'],])))
 +sec('10년 영업이익 5배, PER은 15~50배 왕복',A.old('price','주가·영업이익·PER')+'<div class="nt">회사 전망: 연 매출 505에서 583 bil JPY로 10월에 상향</div>')
 +A.why()};

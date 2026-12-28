PG['jp:8136']=A=>{/* 사업별 OPM 옛 분기: hist 의 smx */for(const l of A.c.sm.L)Object.entries(A.o.hx.smx[l[0]]||{}).forEach(([q,v])=>{const i=(+q.slice(2)-16)*4+ +q[0]-1;if(N0(l[1][i]))l[1][i]=v});if(A.c.sm.a)A.c.sm.a=0;const{S,o,c,N,X}=A,sec=(t,b)=>`<div class="sec">${t}</div>`+b,box=(h,u,b)=>`<section><h2>${h}${u?` <small>(${u})</small>`:''}</h2>${b}</section>`,who=L=>`</section><section><h2>경쟁사 소개</h2><div class="who">${L.map(w=>`<div style="--c:${w[1]}"><b>${w[0]}</b><i>${w[2]}</i><p>${w[3]}</p><p>${w[4]}</p></div>`).join('')}</div>`,nt=t=>`<div class="nt">${t}</div>`;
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
 /* 지역마다 솟은 때가 다른 능선 */
 const RG=[['아시아',S.asiy,OR],['북미',S.nay,BL],['유럽',S.euy,GN],['일본',S.jpny,YL]],e=A.li(S.jpny);
 const wave=A.qt({n:e+1,a0:20,draw:(a,b,W)=>{const g=grd(W,a,b),m=g.m,rh=m?80:80,h=RG.length*rh+(m?14:18),z=m?13:18;let s='';
  RG.forEach(([nm,V,c],k)=>{const v=cut(V,g),mx=Math.max(...v),b0=(k+1)*rh+(m?2:0),H=rh-(m?34:38),Y=x=>b0-Math.max(-.12,x/mx)*H,pk=V.indexOf(mx);let d=`M${g.x(a)} ${b0}`;for(let i=a;i<=b;i++)d+=`L${g.x(i)} ${Y(V[i])}`;
   s+=HL(10,b0,W-10,b0,'#4a5a68')+PT(d+`L${g.x(b)} ${b0}Z`,'none',0,c,.32)+PT(d.replace(/^M[^L]+L/,'M'),c,m?3:4);for(let i=a;i<=b;i++)s+=`<circle class="hl" data-k="${i}" data-f="${c}" cx="${g.x(i)}" cy="${Y(V[i])}" r="${i==pk||i==b?(m?4.5:7):(m?1.8:3)}" fill="${c}"/>`;
   const px=Math.max(tw0(ql(pk)+' 최고 '+pct(mx),z+1)/2+4,Math.min(W-90,g.x(pk)));s+=T(12,b0-H*.55-(m?10:0),nm,m?17:25,c,'start',800,' class="ln"')+T(px,Y(mx)-(m?8:12),ql(pk)+' 최고 '+pct(mx),z+1,c,'middle',800,' class="ln"');if(pk<b-1)s+=T(W-8,Y(V[b])-(m?9:13),pct(V[b]),z+(m?4:7),c,'end',800,' class="ln"')});
  return{s,h,tip:i=>ql(i)+' 라이선스 매출 YoY'+RG.map(r=>row(r[0],pct(r[1][i]),r[2])).join('')}}});
 /* 최근 1년 매출과 OPM */
 const T4=t4(S.rev),O4=t4(S.op),en=A.li(T4);const RV=A.cv(T4),U=A.u(RV);
 const path=qp(en+1,20,[['최근 1년 매출 ('+U[1]+')',BL,RV,v=>f(v/U[0],U[2]),'bar'],['OPM, 최근 1년 (%)',OR,T4.map((v,i)=>N0(v)||N0(O4[i])?null:O4[i]/v*100),v=>pct(v).replace('+',''),'line']],{h:[160,140],hm:[130,110]});
 const Q=a=>a.map((v,i)=>[i,v]),riv=lines([['산리오',Q([32,42,37,39,39,47,38,43,43,52,45,49,54,67,71,80,86,100,79,77]),YL],['치이카와',Q([6,9,15,19,20,21,25,29,25,20,21,23,21,25,23,25,21,22,100,74]),OR],['스누피',Q([84,73,82,100,95,82,71,73,71,61,62,65,80,63,74,76,60,63,71,88]),BL],['라부부',Q([0,0,0,0,0,0,0,0,0,0,0,0,1,8,100,75,18,5,3,3]).slice(12),PU]],{x0:0,x1:19,t:[0,4,8,12,16].map(i=>[i,2022+i/4]),lab:i=>`${i%4+1}Q${22+(i>>2)}`,f:v=>pc(v),h:400,hm:350,r:110,rm:66});
 return sec('재고는 빌려 간 회사가 부담',A.old('biz','헬로키티 얼굴을 빌려주고 사용료를 받는 회사'))
 +sec('해외 1등, 북미에서 중국으로 교체',A.old('brk'))
 +sec('아시아, 북미, 유럽, 일본 순서로 급증',A.key('지역별 라이선스 매출 YoY, 분기','%',wave+nt('높이는 지역마다 자기 최고치가 기준'),'네 지역이 모두 최고를 지남, 다음 급증 지역이 필요'))
 +sec(`5년 새 매출 ${f(T4[en]/T4[20])}배, OPM은 적자에서 ${pct(O4[en]/T4[en]*100)}로`,box('최근 1년 매출과 OPM','',path))
 +sec('치이카와 영화 흥행에도 산리오 관심은 유지',box('일본 구글 검색량, 분기 평균','각자 최고 분기 = 100',riv+who([['치이카와',OR,'일본 만화에서 나온 작은 동물 캐릭터','26년 여름 영화 흥행 17 bil JPY, 일본 1위','같은 문구·편의점 진열대를 두고 경쟁'],['스누피',BL,'미국 만화 피너츠의 강아지, 1950년 시작','25년 일본 어른 1,000명 조사에서 인기 1위','어른이 사는 옷·생활용품 협업에서 경쟁'],['라부부',PU,'중국 팝마트의 인형 캐릭터','25년 팝마트 매출 5.2 bil USD, 3Q26은 반토막','중국·미국 젊은 손님이 겹침. 검색은 거의 소멸']])))
 +sec('4Q26, 북미 관심은 작년보다 낮음',A.old('now'))
 +sec('이익이 10배 되는 동안 PER은 하락',A.old('price','주가·영업이익·PER'))
 +A.why()};

PG['us:IDXX']=A=>{
const{S,c,o}=A,sec=(t,b)=>`<div class="sec">${t}</div>`+b,box=(h,u,b)=>`<section><h2>${h}${u?` <small>(${u})</small>`:''}</h2>${b}</section>`,who=L=>`<div class="who">${L.map(w=>`<div style="--c:${w[1]}"><b>${w[0]}</b><i>${w[2]}</i>${w.slice(3).map(p=>`<p>${p}</p>`).join('')}</div>`).join('')}</div>`,nt=t=>`<div class="nt">${t}</div>`,num=(v,n=0)=>(+v).toLocaleString('en-US',{maximumFractionDigits:n});
 /* 키차트: 4Q19~3Q20 = 100 으로 두고 같은 분기 YoY 를 이어 붙인 뒤 최근 1년 평균 */
 const mk=Y=>{const r=S.rev.map(()=>null),s=qi('4Q19');for(let i=s;i<s+4;i++)r[i]=100;Y.forEach((v,i)=>{if(i>=s+4&&!N0(v)&&!N0(r[i-4]))r[i]=r[i-4]*(1+v/100)});return r.map((_,i)=>i>=s+3&&!N0(r[i])?(r[i]+r[i-1]+r[i-2]+r[i-3])/4:null)},V=mk(S.vis),D=mk(S.usr),e=A.li(V),k0=qi('3Q20');
 const wedge=A.qt({n:e+1,a0:k0,lg:[],draw:(a,b,W,off)=>{const g=grd(W,a,b),h=g.m?280:330,y=sc(80,Math.max(...cut(D,g)),g.m?44:56,h-(g.m?40:48));let s='';if(!off.size){let u='',d='';for(let i=a;i<=b;i++){u+=(u?'L':'M')+g.x(i)+' '+y(D[i]);d='L'+g.x(i)+' '+y(V[i])+d}s+=PT(u+d+'Z','none',0,YL,.2);const x=g.x(b)-(g.m?52:92),i=b-(g.m?2:2);s+=T(x-(g.m?30:40),(y(D[i])+y(V[i]))/2,'방문 1번당 검사 매출',g.m?13:20,'#fff','middle',800,' class="ln"')+T(x-(g.m?30:40),(y(D[i])+y(V[i]))/2+(g.m?22:34),'+'+pc((D[b]/V[b]-1)*100)+'%',g.m?20:32,'#fff','middle',800,' class="ln"')}s+=HL(10,y(100),W-10,y(100),'#6b7a88',1.5,'5 5');const zn=g.m?13:19;s+=T(W-4,y(D[b])-(g.m?24:32),'검사 매출',zn,YL,'end')+T(W-4,y(V[b])+(g.m?36:46),'병원 방문',zn,OR,'end');const L=[];if(!off.has('미국 검사 매출'))L.push(ln(D,y,YL,g,pc,{w:4.5,sz:g.m?11:16}));if(!off.has('미국 병원 방문'))L.push(ln(g.m?V.map((v,i)=>i==a?null:v):V,y,OR,g,pc,{w:4.5,sz:g.m?11:16,dn:1}));return{s:s+(L.length?all(...L):''),h,tip:i=>N0(V[i])?ql(i):ql(i)+row('미국 검사 매출',pc(D[i]),YL)+row('미국 병원 방문',pc(V[i]),OR)+row('방문 1번당 검사 매출','+'+pc((D[i]/V[i]-1)*100)+'%')}}});
 /* 세포 분석기: 실제와 5년 2만 대 직선 */
 const P=[['4Q24',0],['2Q25',2700],['4Q25',6400],['2Q26',9000],['3Q26',11000]],cell=A.put(W=>{const m=W<500,h=m?290:340,X=q=>(m?14:26)+(q)/20*(W-(m?54:110)),y=sc(0,20000,m?44:52,h-34),tx=q=>qi(q)-qi('4Q24');let s='';for(let yr=0;yr<=5;yr++)s+=HL(X(yr*4),20,X(yr*4),h-30,'#22303c')+T(X(yr*4),h-8,(yr?2024+yr+(m?'':' 말'):'출시'),m?12:17,'#fff','middle',700);
  s+=HL(X(0),y(0),X(20),y(20000),'#8A97A3',3,'8 7')+T(X(20)+(m?34:78),y(20000)-(m?14:16),'5년 목표 2만 대',m?14:20,'#c3ccd4','end');
  const pt=P.map(p=>[X(tx(p[0])),y(p[1]),p]);s+=PT('M'+pt.map(p=>p[0]+' '+p[1]).join('L')+`L${pt.at(-1)[0]} ${y(0)}Z`,'none',0,YL,.2)+PT('M'+pt.map(p=>p[0]+' '+p[1]).join('L'),YL,5);pt.slice(1).forEach(([x,Y,p],i)=>{const l=i==3;s+=`<circle cx="${x}" cy="${Y}" r="${l?(m?7:10):(m?4:6)}" fill="${YL}"${dt(`${p[0]}<br>누적 ${num(p[1])}대`)}/>`+T(x-(m?8:12),Y-(m?8:12),num(p[1]),l?(m?20:30):(m?13:18),YL,'end')});
  const Lx=pt.at(-1),py=y(7*1000);s+=HL(Lx[0],Lx[1]+10,Lx[0],py,'#fff',2)+T(Lx[0]+(m?8:12),(Lx[1]+py)/2+6,`목표 속도 7,000대보다 ${num(11000-7000)}대 많음`,m?13:19,'#fff','start',800,' class="ln"');return{s,h}});
 /* 연간 진단 매출 */
 const cp=c.seg[0][1],yrsum=y=>[0,1,2,3].reduce((t,q)=>t+(cp[(y-2016)*4+q]||0),0)/1e6,ZT={2017:44,2018:136,2019:268,2020:305,2021:374,2022:353,2023:376,2024:386,2025:434},ys=[2017,2018,2019,2020,2021,2022,2023,2024,2025];
 const LN=' class="ln"';
 const LC=(W,lab,Q,o)=>{const m=W<500,h=m?(o.hm||270):(o.h||330),z=m?12:16,rm=m?(o.rm||84):(o.r||150),l=m?16:26,n=lab.length,x=i=>l+i*(W-l-rm)/(n-1),av=Q.flatMap(q=>q[2]).filter(v=>!N0(v)),hi=Math.max(...av,o.hi??-1e18),lo=Math.min(...av,o.lo??0),y=sc(lo,hi,30,h-32),F=o.f,B=[],E=[];let s=o.bg?o.bg(x,y,m):'';
  if(o.zero!=null)s+=HL(l-6,y(o.zero),W-rm+8,y(o.zero),'#8A97A3',1.5,'5 5');
  const st=Math.max(1,Math.ceil(n*(m?38:46)/(W-l-rm)));lab.forEach((t,i)=>{if((n-1-i)%st==0)s+=T(x(i),h-6,t,z-(m?1:0),i==n-1?YL:'#fff','middle',700)});
  Q.forEach(([nm,c,V,op={}])=>{const I=V.map((v,i)=>i).filter(i=>!N0(V[i])),e=I.at(-1);s+=PT(I.map((i,j)=>(j?'L':'M')+x(i)+' '+y(V[i])).join(''),c,m?3:4.5);
   I.forEach(i=>{const est=op.est===i;s+=`<circle cx="${x(i)}" cy="${y(V[i])}" r="${m?(n>12?2.5:4):(n>16?4:6)}" fill="${est?'#0f1419':c}" stroke="${c}" stroke-width="2"${dt(lab[i]+(est?' 전망':'')+row(nm,F(V[i])+(o.u||''),c))}/>`;const lb=op.lb&&op.lb.find(p=>p[0]==i);if(op.lb?lb:i!=e&&!(op.s0&&i==I[0])&&(e-i)%(st>1&&m?st:Math.max(1,Math.ceil(n*30/(W-l-rm))))==0){const p=V[i-1],q=V[i+1];B.push({x:x(i)+(op.dx||0)*(m?.6:1),y:y(V[i]),t:F(V[i]),c,dn:lb?lb[1]:op.dn||(!N0(p)&&!N0(q)&&V[i]<=q&&V[i]<=p)})}});if(op.left)s+=T(x(e)-10,y(V[e])-z*1.5,nm+' '+F(V[e]),z+1,c,'end');else E.push([x(e),y(V[e]),nm,F(V[e]),c,0,op.dy])});
  E.sort((a,b)=>a[1]-b[1]);const gp=z*2.7;E.forEach((p,i)=>{p[5]=Math.max(p[1]-z*.2,i?E[i-1][5]+gp:z+4)+(p[6]||0)});let ov=(E.at(-1)[5]+z*1.4)-(h-30);if(ov>0)for(let i=E.length-1;i>=0;i--){E[i][5]-=ov;ov=i?Math.max(0,E[i-1][5]+gp-E[i][5]):0}
  E.forEach(p=>s+=T(p[0]+(m?8:12),p[5],p[2],z,p[4],'start')+T(p[0]+(m?8:12),p[5]+z*1.2,p[3],z+3,p[4],'start'));
  return{s:s+labs(B.sort((a,b)=>a.x-b.x),m?11.5:15,7),h}};
 const sq=A.put(W=>LC(W,ys.map(String),[['아이덱스',YL,ys.map(yrsum)],['조에티스',BL,ys.map(y=>ZT[y])]],{f:v=>num(v),u:' mil USD',h:330,hm:280}));
 return sec('방문은 줄고, 온 김에 하는 검사는 증가',A.old('biz','동물병원에 피검사 기계와 카드를 파는 회사'))
 +sec('검사 카드와 외부 검사실이 매출 대부분',A.old('brk'))
 +sec(`방문 1번당 검사 매출 6년 새 ${pc((D[e]/V[e]-1)*100)}% 증가`,A.key('미국 동물병원 방문과 검사 매출, 최근 1년 평균','3Q20 = 100',wedge,'방문 1번당 검사가 멈추면 매출도 방문을 따라 감소'))
 +sec('5년 목표 2만 대, 2년 안에 절반 돌파',box('세포 분석기 누적 설치','대',cell+nt('세포 분석기 = 귀·혈액 속 세포를 AI로 읽는 인뷰. 설치 뒤 검사 카드가 계속 팔림')))
 +sec('조에티스의 9배, 다음 상대는 마스',box('개·고양이 진단 연간 매출, 아이덱스와 조에티스','mil USD',sq+nt('조에티스는 동물 진단 전체'))+box('같은 동물병원에 파는 회사','',who([['조에티스',BL,'세계 최대 동물약 회사, 미국','2025년 전체 매출 9.5 bil USD, 진단은 434 mil','약 영업망으로 혈액검사기와 새 세포 분석기를 같은 병원에 판매'],['앤텍',OR,'초콜릿 회사 마스의 동물 진단 사업','미국 검사센터 70곳 이상, 2023년 헤스카를 1.3 bil USD에 인수','마스 소유 동물병원이 고정 고객. 외부 검사와 병원 안 장비 모두 겹침']])))
 +sec('4Q26 예상 성장률 8%, 방문은 감소 가정',A.old('now','매출 YoY와 회사 전망'))
 +sec('이익은 최고, PER은 2021년보다 낮음',A.old('price','주가·영업이익·PER'))
 +A.why()};

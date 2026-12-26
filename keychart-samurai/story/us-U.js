PG['us:U']=A=>{const{S}=A,sec=(t,b)=>`<div class="sec">${t}</div>`+b,box=(h,u,b)=>`<section><h2>${h}${u?` <small>(${u})</small>`:''}</h2>${b}</section>`;
 /* 광고 AI 교체 직전 분기를 100으로 맞춘 두 회사의 매출 */
 const VE=[100,115,135,153,180,219,306,373],AP=[355,406,504,576,678,711,835,999,1159,1259,1405,1658,1842,1924,2185].map(v=>v/3.55),
 run=A.put(W=>{const m=W<500,h=m?345:400,rt=m?8:120,x=i=>(m?16:24)+i/14*(W-(m?16:24)-rt-(m?14:0)),y=sc(80,630,m?34:36,h-(m?48:54)),z=m?13:18;let s='';
  for(let i=0;i<15;i+=2)s+=`<line x1="${x(i)}" x2="${x(i)}" y1="20" y2="${h-(m?44:50)}" stroke="#2a3540"/>`+T(x(i),h-(m?28:30),i||(m?'교체':'교체 직전'),z-1,'#fff',i?'middle':'start',700);
  s+=T(W/2,h-6,'광고 AI를 바꾼 뒤 지난 분기 수',z-1,'#fff','middle',700)+PT(AP.map((v,i)=>(i?'L':'M')+x(i)+' '+y(v)).join(''),BL,3.5)+PT(VE.slice(0,7).map((v,i)=>(i?'L':'M')+x(i)+' '+y(v)).join(''),YL,6)+`<path d="M${x(6)} ${y(306)}L${x(7)} ${y(373)}" stroke="${YL}" stroke-width="5" stroke-dasharray="7 7" fill="none"/>`;
  AP.forEach((v,i)=>{s+=`<circle cx="${x(i)}" cy="${y(v)}" r="${m?3.5:5}" fill="${BL}"${dt(ql(28+i)+' 앱러빈 '+f(v))}/>`;if(i>6&&i<14&&(!m||i%2))s+=T(x(i),y(v)+z+9,f(v),z,BL,'middle',800,' class="ln"')});
  VE.forEach((v,i)=>{s+=`<circle cx="${x(i)}" cy="${y(v)}" r="${m?5:7}" fill="${i>6?BG:YL}" stroke="${YL}" stroke-width="3"${dt(ql(36+i)+' 벡터 '+f(v)+(i>6?' 전망':''))}/>`;if(i>2)s+=T(x(i)-(m?5:8),y(v)-(m?10:14),f(v),i>5?z+(m?3:7):z,YL,'middle',800,' class="ln"')});
  s+=T(x(7)+(m?-6:-10),y(373)-(m?32:46),'유니티 벡터, 4Q26 전망',m?13:18,YL,m?'middle':'end');
  s+=m?T(x(14)+4,y(AP[14])-10,'앱러빈 '+f(AP[14]),15,BL,'end'):T(x(14)+12,y(AP[14])+2,'앱러빈',20,BL,'start')+T(x(14)+12,y(AP[14])+27,f(AP[14]),24,BL,'start');return{s,h}});
 /* 총매출 YoY 를 만든 몫(%p). 2026년부터는 회사가 공시한 정리 사업을 따로 */
 const rv=S.rev,gw=S.grow,cr=S.crea,n0=28,n1=43,SG=S.sg,NS=S.ns,D=[];
 for(let i=n0;i<=n1;i++){const b=rv[i-4]/100;if(i==43)D[i]={v:(517.5e6-SG[39])/b,c:8e6/b,o:(5e6-NS[39])/b,e:1};else if(i>=40)D[i]={v:(SG[i]-SG[i-4])/b,o:(NS[i]-NS[i-4])/b,c:(rv[i]-SG[i]-NS[i]-rv[i-4]+SG[i-4]+NS[i-4])/b};else D[i]={g:(gw[i]-gw[i-4])/b,c:(cr[i]-cr[i-4])/b}}
 D[28]={g:(gw[28]-155.582e6)/(rv[24]/100),c:(cr[28]-cr[24])/(rv[24]/100)};
 const L=[['벡터가 든 게임 광고','v',YL],['게임 광고 전체(2025년까지)','g',BL],['게임 엔진','c',GN],['정리한 사업','o',OR]],
 dec=A.qt({n:n1+1,a0:n0,lg:L.map(l=>[l[0],l[2]]),draw:(a,b,W,off)=>{a=Math.max(a,n0);const g=grd(W,a,b),h=g.m?320:370,Q=L.filter(l=>!off.has(l[0]));let hi=1,lo=0;for(let i=a;i<=b;i++){let p=0,n=0;Q.forEach(q=>{const v=D[i][q[1]]||0;v>0?p+=v:n+=v});hi=Math.max(hi,p);lo=Math.min(lo,n)}const y=sc(lo,hi,34,h-10);let s='';
  for(let i=a;i<=b;i++){let p=0,n=0;const d=D[i];for(const q of Q){const v=d[q[1]];if(N0(v))continue;const up=v>=0,y0=y(up?p:n),y1=y((up?p:n)+v);up?p+=v:n+=v;const H=Math.abs(y1-y0),t=pc(v),z=Math.min(g.m?11:15,Math.max(8,H-1));s+=d.e?R(g.x(i)-g.sw*.42,Math.min(y0,y1),g.sw*.84,H,q[2],` fill-opacity=".25" stroke="${q[2]}" stroke-width="2" stroke-dasharray="5 4"`):HB(i,g.x(i)-g.sw*.43,Math.min(y0,y1),g.sw*.86,H,q[2]);if(H>=9&&t.length*z*.58<g.sw*.95)s+=T(g.x(i),(y0+y1)/2+z*.36,t,z,d.e?q[2]:INK)}
   const t=pc(p+n)+'%';s+=T(g.x(i),y(p)-7,t,fit(g.m?14:19,g.sw,[t]),'#fff','middle',800,' class="ln"')}
  return{s:s+`<line x1="10" x2="${W-10}" y1="${y(0)}" y2="${y(0)}" stroke="#9fb0bd"/>`,h,tip:i=>D[i]?ql(i)+(D[i].e?' 회사 전망':'')+Q.filter(q=>!N0(D[i][q[1]])).map(q=>`<br><span style="color:${q[2]}">●</span> ${q[0]} ${pc(D[i][q[1]])}%p`).join(''):ql(i)}}});
 /* 선 여러 개, 오른쪽 끝에 이름과 값 */
 const lines=(P,a0,H)=>{const e=A.li(P[0][1]),pad=innerWidth<600?0:6;return A.qt({n:e+1+pad,a0,lab:i=>i>e?'':ql(i),lg:P.map(p=>[p[0],p[2]]),draw:(a,b,W,off)=>{const m=W<500,g=grd(W,a,b),h=m?H[1]:H[0],Q=P.filter(p=>!off.has(p[0])),y=sc(0,Math.max(1,...Q.flatMap(p=>cut(p[1],g)))/1e6,m?26:30,h-12),z=m?13:18;let s='';const E=[];for(const p of Q){let d='',l=null;for(let i=a;i<=b;i++){const v=p[1][i];if(N0(v))continue;d+=(d?'L':'M')+g.x(i)+' '+y(v/1e6);l=i;s+=`<circle class="hl" data-k="${i}" data-f="${p[2]}" cx="${g.x(i)}" cy="${y(v/1e6)}" r="${p[3]?4:3}" fill="${p[2]}"/>`}if(l==null)continue;s=PT(d,p[2],p[3]?6:3.5)+s;E.push([y(p[1][l]/1e6)+6,p,l])}
  E.sort((q,r)=>q[0]-r[0]);for(let i=1;i<E.length;i++)E[i][0]=Math.max(E[i][0],E[i-1][0]+z+5);const ov=E.length?E.at(-1)[0]-(h-4):0;if(ov>0)for(let i=E.length-1;i>=0;i--)E[i][0]=Math.min(E[i][0],i==E.length-1?h-4:E[i+1][0]-z-5);
  if(!m)E.forEach(([Y,p,l])=>s+=T(g.x(l)+12,Y,(p[4]||p[0])+' '+f(p[1][l]/1e6),z,p[2],'start'));else E.forEach(([Y,p,l])=>s+=T(W-6,Y-9,f(p[1][l]/1e6),14,p[2],'end',800,' class="ln"'));return{s,h,tip:i=>i>e?'':ql(i)+Q.map(p=>N0(p[1][i])?'':`<br><span style="color:${p[2]}">●</span> ${p[0]} ${f(p[1][i]/1e6)} mil USD`).join('')}}})};
 const reg=lines([['중화권',S.cn,YL,1],['유럽·중동·아프리카',S.eu,GN,0,'유럽·중동'],['미국',S.us,BL],['그 밖의 아시아',S.ap,PU]],14,[330,290]),
 N1=rv.length,at=(s,V)=>{const r=Array(N1).fill(null);V.forEach((v,i)=>r[s+i]=v*1e6);return r},ad=gw.map((v,i)=>v??(i<=24?S.opr[i]:null)),
 app=lines([['앱러빈',at(16,[46,41,40,80,88,146,193,247,119,318,307,306,355,406,504,576,678,711,835,999,1159,1259,1405,1658,1842,1924,2185]),BL],['유니티 게임 광고',ad,YL,1,'유니티'],['리프트오프',at(35,[142,150,162,180,194,206,220,238]),PU]],16,[300,270]);
 const who=[['앱러빈',BL,'미국, 게임 광고 1위','광고 매출 2.2 bil USD, 1년 새 55% 증가','유니티 광고의 절반 이상이 앱러빈 경매를 거침. 데이터 사용을 두고 중재 중'],['메타·구글',OR,'미국, 세계 최대 광고 회사 둘','3Q26 회사 전체 매출은 메타 65, 구글 128 bil USD','게임 광고비를 다투는 상대. 구글은 유니티 스파크 제휴사이기도 함'],['리프트오프',PU,'미국, 앱 광고 전문, 12월 상장','3Q26 매출 238 mil USD, 32% 증가','같은 앱 설치 광고에서 경쟁. 게임 밖 앱으로도 확장'],['언리얼 엔진',GN,'미국 에픽게임즈의 게임 엔진','포트나이트를 만든 회사의 엔진. 다른 게임사에도 빌려줌','고화질 PC·콘솔 대작에서 엔진끼리 경쟁. 폰 게임은 유니티가 앞섬']];
 return sec('엔진은 싸게, 매출의 73%는 게임 광고',A.old('biz','게임 만드는 도구를 빌려주고 완성된 게임을 광고해 주는 회사'))
 +sec('3년 만에 다시 뛴 광고, 엔진은 한 자릿수',A.old('brk'))
 +sec('벡터, 앱러빈이 걸은 길을 더 빠르게',A.key('광고 AI 교체 뒤 분기 매출, 유니티 벡터와 앱러빈','교체 직전 분기를 100으로',run,'벡터는 회사가 밝힌 QoQ를 이어 계산. QoQ가 10% 아래로 꺾이는지가 관건'))
 +sec('가속은 벡터, 정리한 사업은 15%p 끌어내림',box('총매출 YoY를 만든 몫','%p, 막대 위는 총매출 YoY',dec+'<div class="nt">2023년은 아이언소스 합병, 4Q23 엔진은 계약 종료 일회성 99 mil USD, 4Q26은 회사 전망</div>')+box('지역별 분기 매출','mil USD',reg+'<div class="nt">3Q26에 늘어난 매출의 44%가 중화권, 처음으로 미국 추월</div>'))
 +sec('앱러빈의 5분의 1, 경매는 앱러빈 시스템에 의존',box('앱 광고 회사별 분기 광고 매출','mil USD',app)+box('경쟁사 규모와 겹치는 곳','',`<div class="who" style="margin-top:4px">${who.map(w=>`<div style="--c:${w[1]}"><b>${w[0]}</b><i>${w[2]}</i><p>${w[3]}</p><p>${w[4]}</p></div>`).join('')}</div>`))
 +sec('4Q26 광고는 두 배, 정리한 사업은 거의 0',A.old('now'))
 +sec('구글 지니에 급락, 벡터 실적에 3배 회복',A.old('price','주가·영업이익·PSR'))
 +A.why()};

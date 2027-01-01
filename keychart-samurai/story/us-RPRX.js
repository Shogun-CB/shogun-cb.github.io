/* 로열티파마: 크는 로열티와 끝나는 로열티 */
PG['us:RPRX']=A=>{const S=A.S,sec=(t,b)=>`<div class="sec">${t}</div>`+b,box=(h,u,b)=>`<section><h2>${h}${u?` <small>(${u})</small>`:''}</h2>${b}</section>`,who=L=>`<div class="who">${L.map(w=>`<div style="--c:${w[1]}"><b>${w[0]}</b><i>${w[2]}</i><p>${w[3]}</p><p>${w[4]}</p></div>`).join('')}</div>`;
 const TC={[BL]:'#8fc0f0'};
 /* 분기 선: 값은 점 위아래, 이름은 오른쪽 끝 */
 const LN=(a,b,L,o)=>A.put(W=>{const m=W<500,h=m?330:390,r=m?(o.rm||78):(o.r||130),n=b-a+1,l=m?18:26,x=i=>l+(i-a)*(W-l-r)/(n-1),V=L.flatMap(q=>q[2].slice(a,b+1).filter(v=>!N0(v))),y=sc(Math.min(0,...V),Math.max(...V),m?28:36,h-(m?34:42)),z=m?11.5:15,st=m?3:2;let s=HL(4,y(0),x(b)+6,y(0),'#8A97A3',1.5),B='';
  for(let i=a;i<=b;i++)if((b-i)%st==0)s+=T(x(i),h-7,ql(i),m?11:15,'#fff','middle',700);
  L.forEach(([nm,c,X,off])=>{const tc=TC[c]||c;let d='',k=0;for(let i=a;i<=b;i++){const v=X[i];if(N0(v)){k=0;continue}d+=(k?'L':'M')+x(i)+' '+y(v);k=1}s+=PT(d,c,m?3:4.5);for(let i=a;i<=b;i++){const v=X[i];if(N0(v))continue;s+=`<circle cx="${x(i)}" cy="${y(v)}" r="${m?3.5:5}" fill="${c}"${dt(ql(i)+row(nm.join(' '),o.f(v),tc))}/>`;const up=typeof off=='function'?off(i):off;if((b-i)%st==0)B+=T(x(i),y(v)+(up?-z*.8:z*1.6),o.f(v),z,tc,'middle',800,' class="ln"')}
   const e=y(X[b])+(nm.dy||0)*(m?1:1.3);nm.forEach((t,j)=>s+=T(x(b)+(m?9:15),e+5+(j-(nm.length-1)/2)*(m?15:22),t,m?13:18,tc,'start'))});return{s:s+B,h}});
 const M=X=>X.map(v=>N0(v)?null:v/1e6),G=M(S.grow),C=M(S.cf),E=M(S.exp),e=A.li(S.grow),a=qi('1Q23');
 const nm=(t,dy)=>Object.assign(t,{dy});
 const key=LN(a,e,[[nm(['낭포성','섬유증'],-17),BL,C,1],[nm(['크는 약'],22),YL,G,i=>i==qi('3Q25')],[['만료 앞둔','세 약'],OR,E,i=>i>qi('2Q24')?0:1]],{f:v=>pc(v)});
 /* 약별로 받는 기간: 산 해부터 끝나는 해까지 */
 const R0=[['낭포성섬유증',2014,2040,'39~41년',YL],['임델트라',2025,2040,'38~41년',GN],['보라니고',2024,2038.5,'38년',GN],['에브리스디',2020,2036,'35~36년',GN],['트렘피어',2021,2032,'31~32년',GN],['트렐리지',2022,2030,'29~30년',BL],['엑스탄디',2016,2028,'27~28년',OR],['프로막타',2019,2028,'25~28년',OR]];
 const gan=A.put(W=>{const m=W<500,z=m?13:18,L=m?84:130,rh=m?34:42,t=m?26:32,X=v=>L+(v-2014)*(W-L-(m?58:86))/(2041-2014),H=t+rh*R0.length+8;let s='';[2014,2020,2027,2034,2040].forEach(q=>s+=HL(X(q),t-4,X(q),H-6,q==2027?'#FFCB05':'#33404c',q==2027?2.5:1,q==2027?'5 5':'')+T(X(q),m?14:18,m?"’"+String(q).slice(2):q,m?12:16,q==2027?'#FFCB05':'#fff','middle',700));
  R0.forEach((q,i)=>{const y=t+i*rh+4,bh=rh-10;s+=T(L-10,y+bh/2+z*.36,q[0],z,'#fff','end',700)+R(X(q[1]),y,X(q[2])-X(q[1]),bh,q[4],dt(q[0]+row('받는 기간',q[1]+'~'+q[3],'#fff')))+T(X(q[2])+(m?5:9),y+bh/2+z*.36,q[3],m?11.5:16,'#fff','start',700)});return{s,h:H}});
 /* 해마다 새 로열티에 쓴 현금 */
 const Y=['2018','2019','2020','2021','2022','2023','2024','2025','26.1~9월'],B=[270,1721,2182,2192,1742,2116,2506,1698,1239];
 const buy=A.put(W=>{const m=W<500,h=m?250:300,g=W/B.length,b0=h-(m?26:34),y=sc(0,2506,m?26:34,b0);let s=HL(4,b0,W-4,b0,'#8A97A3',1.5);B.forEach((v,i)=>{const l=i==B.length-1;s+=R(g*i+g*.12,y(v),g*.76,b0-y(v),l?YL:BL,dt(Y[i]+row('취득 현금',f(v)+' mil USD',YL)))+T(g*(i+.5),y(v)-7,m?(v/1e3).toFixed(1):f(v),m?13:18,l?YL:'#8fc0f0')+T(g*(i+.5),h-7,m?(l?'’26':'’'+Y[i].slice(2)):Y[i],m?12.5:16,'#fff','middle',700)});return{s,h}});
 const P=A.S.ry,LG={'1Q24':9,'2Q24':11,'3Q24':33,'4Q24':55,'1Q25':44,'2Q25':57,'3Q25':47,'4Q25':45,'1Q26':56,'2Q26':32,'3Q26':51},Lg=P.map((_,i)=>LG[ql(i)]??null);
 const riv=LN(qi('1Q24'),e,[[['로열티','파마'],YL,P,i=>i==qi('1Q24')],[['리간드'],BL,Lg,i=>i!=qi('1Q24')]],{f:v=>pc(v)+'%'});
 return sec('약 매출의 일부를 받는 권리를 사 모으는 회사',A.old('biz','신약 로열티를 사서 오래 나눠 받는 회사'))
 +sec('낭포성섬유증이 4분의 1, 기타는 승인 때 받는 일시 수입',A.old('brk'))
 +sec('크는 약 4개가 3년 만에 낭포성섬유증과 같은 크기',A.key('로열티 수령액, 크는 약과 만료 앞둔 약','mil USD, 분기',key,'크는 약은 트렘피어·보라니고·에브리스디·임델트라. 만료 앞둔 세 약은 엑스탄디·임브루비카·프로막타'))
 +sec('27년 엑스탄디 다음은 29년 트렐리지',box('약별 로열티를 받는 기간','산 해부터 만료 예상 해까지',gan+'<div class="nt">2025년 연간보고서 기준. 타이사브리는 기한 없이 수령, 임브루비카는 27~32년에 나라별로 만료</div>'))
 +sec('해마다 2 bil USD 안팎으로 새 로열티 매입',box('새 로열티 취득에 쓴 현금','mil USD',buy+'<div class="nt">현금흐름표의 취득 금액. 회사는 해마다 2~2.5 bil USD 투입이 목표</div>'))
 +sec('리간드보다 느리지만 훨씬 큰 로열티',box('피어 비교: 로열티 수령액 YoY','%, 분기',riv)+who([['로열티파마',YL,'3Q26 로열티 883 mil USD','500 mil USD 넘는 큰 거래 중심','판매 중인 약을 많이 사 증가율은 낮고 규모가 큼'],['리간드',BL,'3Q26 로열티 70 mil USD','작은 거래와 소재 캡티솔 판매','신약 한두 개의 성공에 따라 크게 움직임']]))
 +sec('4Q26, 2027년 첫 전망이 핵심',A.old('now','4Q26 회사 전망과 증권사 예상'))
 +sec('운용사 인수 뒤 PER 6배에서 13배로',A.old('price','주가·영업이익·PER'))
 +A.why()};

/* 액소젠: 유방 재건이 끈 유기 가속과 인수로 부푼 4Q26 */
PG['us:AXGN']=A=>{const S=A.S,x=A.o.hx,sec=(t,b)=>`<div class="sec">${t}</div>`+b,box=(h,u,b)=>`<section><h2>${h}${u?` <small>(${u})</small>`:''}</h2>${b}</section>`,GY='#8A97A3';
 const rv=[x.r15['1Q15'],x.r15['2Q15'],x.r15['3Q15'],x.r15['4Q15'],...S.rev],n=A.li(S.rev)+1,yo=S.rev.map((v,i)=>N0(v)?null:(v/rv[i]-1)*100);
 const last=(X,Y,nm,v,c,z)=>T(X,Y,nm,z,c,'start')+T(X,Y+z*1.2,v,z+3,c,'start');
 /* 매출: 막대 = 매출, 위 선 = YoY */
 const rev=A.put(W=>{const m=W<500,a=0,I=[...Array(n-a)].map((_,k)=>a+k),h=m?330:390,rm=m?62:92,g=(W-rm)/I.length,X=i=>(i-a+.5)*g,b=h-26,yt=m?118:140,y=sc(-14,55,24,yt),yb=sc(0,80,yt+24,b);let s=HL(0,y(0),W-rm+4,y(0),GY,1.5,'5 5'),L=[];
  I.forEach(i=>{const v=S.rev[i]/1e6;s+=R(X(i)-g*.4,yb(v),g*.8,b-yb(v),'#3f6f9f',dt(ql(i)+row('매출',pc(v)+' mil USD')));if((n-1-i)%(m?8:4)==0){s+=T(X(i),h-6,ql(i),m?11.5:15,i==n-1?YL:'#fff','middle',700);if(i!=n-1)L.push({x:X(i),y:yb(v),t:pc(v),c:'#fff'})}});
  s+=PT(I.map((i,k)=>(k?'L':'M')+X(i)+' '+y(yo[i])).join(''),YL,m?3:4);const P=[];I.forEach(i=>{s+=`<circle cx="${X(i)}" cy="${y(yo[i])}" r="${m?2.5:4.5}" fill="${YL}"${dt(ql(i)+row('YoY',pct(yo[i]),YL))}/>`;if((n-1-i)%(m?8:4)==0&&i!=n-1)P.push({x:X(i),y:y(yo[i]),t:pct(yo[i]),c:YL,dn:yo[i]<(yo[i-1]??0)&&yo[i]<=yo[i+1]})});
  s+=labs(L,m?12:15,7)+labs(P,m?12:16,9)+last(X(n-1)+g*.6,y(yo[n-1])-2,'YoY',pct(yo[n-1]),YL,m?13:17)+last(X(n-1)+g*.6,yb(S.rev[n-1]/1e6)+14,'매출',pc(S.rev[n-1]/1e6),BL,m?13:17);return{s,h}});
 /* 키차트: 영업 인력과 매출 증가율 */
 const Q=Object.keys(x.rep),key=A.put(W=>{const m=W<500,h=m?350:396,rm=m?70:128,g=(W-rm)/Q.length,X=i=>(i+.5)*g,b=h-26,yt=m?112:132,y=sc(0,52,28,yt),yb=sc(0,170,yt+30,b),z=m?12:18;let s='',P=[];
  Q.forEach((q,i)=>{const[t,br]=x.rep[q],w=g*.78,X0=X(i)-w/2,o=t-(br||0);s+=R(X0,yb(o),w,b-yb(o),BL,dt(q+row(br?'손·팔·얼굴 담당':'전체',o+'명',BL)))+T(X(i),(yb(o)+b)/2+z*.36,o,z,INK);if(br){s+=R(X0,yb(t),w,yb(o)-yb(t)-1.5,YL,dt(q+row('유방 담당',br+'명',YL)));{const f=Math.min(z,yb(o)-yb(t)-1);s+=T(X(i),(yb(t)+yb(o))/2+f*.33,br,f,INK)};s+=T(X(i),yb(t)-6,t,z)}s+=T(X(i),h-6,m&&i<Q.length-1?"'"+q.slice(2):q,m?11.5:16,i==Q.length-1?YL:'#fff','middle',700)});
  const V=Q.map(q=>x.ry[q]);s+=PT(V.map((v,i)=>(i?'L':'M')+X(i)+' '+y(v)).join(''),GN,m?3:4.5);V.forEach((v,i)=>{s+=`<circle cx="${X(i)}" cy="${y(v)}" r="${m?4:6}" fill="${GN}"${dt(Q[i]+row('매출 YoY',v+'%',GN))}/>`;if(i<Q.length-1)P.push({x:X(i),y:y(v),t:v+'%',c:GN,dn:0})});
  const e=Q.length-1,R0=X(e)+g*.45,nz=m?13:18;s+=labs(P,m?12:17,9)+last(R0,y(V[e])-4,'매출 YoY',V[e]+'%',GN,nz)+last(R0,yb(155),'유방','31명',YL,nz)+last(R0,yb(72),m?'그 외':'손·팔·얼굴','132명',BL,nz);return{s,h}});
 /* 성장률을 분야별로 쪼갬 */
 const M=x.mix,q0=qi('1Q22'),dec=A.put(W=>{const m=W<500,e=qi('4Q26'),a=m?qi('1Q24'):q0,I=[...Array(e-a+1)].map((_,k)=>a+k),h=m?330:380,rm=m?0:0,g=(W-rm)/I.length,X=i=>(i-a+.5)*g,b=h-26,y=sc(0,42,28,b),z=m?13:19;let s='';
  I.forEach(i=>{const q=ql(i),w=g*.8,x0=X(i)-w/2,K=M[q];if(!K){const v=yo[i];s+=R(x0,y(v),w,b-y(v),GY,dt(q+row('매출 YoY',pct(v))))+T(X(i),y(v)-7,pct(v),z)}else{let c=0;[[K[1],q=='4Q26'?GN:BL,q=='4Q26'?'인수 제외 전체':'손·팔·얼굴 등'],[K[0],YL,'유방 재건'],[K[2],OR,'인수']].forEach(([v,cl,nm])=>{if(!v)return;s+=R(x0,y(c+v),w,y(c)-y(c+v)-1.5,cl,dt(q+(q=='4Q26'?' 회사 전망':'')+row(nm,v+'%p',cl)))+T(X(i),(y(c)+y(c+v))/2+z*.36,v,z+1,INK);c+=v});s+=T(X(i),y(c)-7,c+'%',z+1,q=='4Q26'?OR:'#fff')}
   if((e-i)%(m?1:1)==0)s+=T(X(i),h-6,q,Math.min(m?11.5:15,g*.36),i==e?YL:'#fff','middle',700)});return{s,h}},[['손·팔·얼굴 등',BL],['유방 재건',YL],['4Q26 인수 제외 전체',GN],['인수(신경 테이프)',OR],['나눠 공개하기 전',GY]]);
 /* 경쟁사와 매출 YoY */
 const C=x.cmp,Y=C.y.slice(1),gr=a=>a.slice(1).map((v,i)=>(v/a[i]-1)*100),ax=Y.map(v=>x.ry[v]),riv=A.put(W=>{const m=W<500,h=m?270:320,rm=m?92:140,l=m?16:28,g=(W-rm-l)/Y.length,X=i=>l+i*(W-l-rm)/(Y.length),lab=[...Y,'3Q26'],y=sc(-12,50,26,h-34);let s=HL(0,y(0),W-rm+4,y(0),GY,1.5,'5 5'),P=[];
  lab.forEach((t,i)=>s+=T(X(i),h-6,m&&i<lab.length-1?"'"+(t+'').slice(2):t,m?11.5:16,i==lab.length-1?YL:'#fff','middle',700));const z=m?12.5:17,L=[['액소젠',YL,[...ax,24],0],['스트라이커',BL,[...gr(C.SYK),10],0],['인테그라',GY,[...gr(C.IART),1],0]];
  L.forEach(([nm,c,V],j)=>{s+=PT(V.map((v,i)=>(i?'L':'M')+X(i)+' '+y(v)).join(''),c,j?3:m?3.5:5);V.forEach((v,i)=>{s+=`<circle cx="${X(i)}" cy="${y(v)}" r="${m?3.5:5}" fill="${c}"${dt(lab[i]+row(nm,pct(v),c))}/>`;if(i<V.length-1&&(j!=1))P.push({x:X(i),y:y(v),t:pct(v),c,dn:j==2})});s+=last(X(V.length-1)+(m?8:12),y(V.at(-1))-(j==1?6:2),nm,pct(V.at(-1)),c,z)});return{s:s+labs(P,m?11.5:15,8),h}});
 const who=L=>`<div class="who">${L.map(w=>`<div style="--c:${w[1]}"><b>${w[0]}</b><i>${w[2]}</i><p>${w[3]}</p><p>${w[4]}</p></div>`).join('')}</div>`;
 return sec('손·유방의 끊긴 감각을 되살리는 이식재',A.old('biz','끊어진 신경 사이를 기증 신경으로 잇는 회사'))
 +sec('2022년 9%였던 성장이 26%로 회복',box('분기 매출과 매출 YoY','mil USD, %',rev))
 +sec('5년 멈춘 영업 인력, 유방 전담으로 증원',A.key('연말 직접 영업 인력과 연간 매출 YoY','명, %, 3Q26은 최근 1년',key,'유방 담당이 60명이 될 때까지 매출 20%대 증가가 관건')+'')
 +sec('4Q26 급등은 인수, 3Q26까지는 유방',box('매출 YoY를 만든 분야, 4Q26은 회사 전망','%p',dec+'<div class="nt">2026년 분야별 값은 회사가 밝힌 유방 성장률과 기여율로 계산. 3Q26 유방은 60% 증가 기준, 매출 비중 31%에서 40%로 상승</div>'))
 +sec('정식 허가 신경 이식재는 아반스 하나',box('매출 YoY, 신경 제품을 파는 상장사','%, 3Q26은 최근 1년',riv)+who([['인테그라',GY,'미국 수술 재료 회사, 2025년 매출 1.6 bil USD','콜라겐 관 뉴라젠을 판매','짧은 틈에서 아반스와 겹침'],['스트라이커',BL,'미국 수술 장비 회사, 2025년 매출 25 bil USD','신경 관과 감싸개를 판매','인공관절과 함께 병원에 공급'],['환자 자신의 신경',GN,'회사가 아닌 수술법','다리 신경을 떼어 옮겨 제품값이 없음','긴 틈에서 가장 큰 경쟁 상대'],['허가 장벽',YL,'2025년 12월 정식 허가','복제약 진입을 12년 막는 독점권','민간보험 적용은 50%에서 96%로 확대']]))
 +sec('4Q26 회사 전망에 인수분 7 mil 포함',A.old('now','분기 매출'))
 +sec('2026년 주가는 이익보다 배수로 상승',A.old('price','주가·영업이익·PSR'))
 +A.why()};

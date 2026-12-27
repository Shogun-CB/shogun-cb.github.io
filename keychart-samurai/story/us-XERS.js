/* 제리스: 영업사원을 늘릴 때마다 레코를레브가 빨라졌나, 2030년 1 bil 까지 얼마나 남았나 */
PG['us:XERS']=A=>{const S=A.S,X=A.o.hx,LN=' class="ln"',sec=(t,b)=>`<div class="sec">${t}</div>`+b,box=(h,u,b)=>`<section><h2>${h}${u?` <small>(${u})</small>`:''}</h2>${b}</section>`,who=L=>`<div class="who">${L.map(w=>`<div style="--c:${w[1]}"><b>${w[0]}</b><i>${w[2]}</i><p>${w[3]}</p><p>${w[4]}</p></div>`).join('')}</div>`;
 const mi=v=>N0(v)?null:v/1e6,sg=v=>{const r=Math.round(v);return(r>0?'+':r<0?'−':'')+Math.abs(r)};
 /* 키차트: 분기 매출 = 전 분기 매출 + 새로 늘어난 몫, 위 띠는 영업사원 수 */
 const q0=qi('1Q23'),RC=[...Array(15)].map((_,i)=>mi(S.rc[q0+i])),PV=[...Array(15)].map((_,i)=>mi(S.rc[q0+i-1]));
 const key=A.put(W=>{const m=W<500,h=m?340:352,n=16,g=(W-8)/n,x=i=>4+g*i,z=m?11.5:17,t=m?46:56,b=h-(m?24:30),y=sc(0,76,t+(m?42:62),b);let s='';
  [[0,6,'28명','#3b4a57','#fff'],[6,12,'42명',BL,INK],[12,16,m?'80명 넘음':'80명 넘음, 의사 1.2만 명',YL,INK]].forEach(([a,c,nm,cl,tc])=>{s+=R(x(a),m?18:22,x(c)-x(a)-3,m?22:28,cl)+T((x(a)+x(c))/2,(m?18:22)+(m?15.5:20),(a?'':'영업사원 ')+nm,m?12:17,tc);if(a)s+=HL(x(a)-1,t-4,x(a)-1,b,cl,1.5,'4 5')});
  s+=T(x(6)-1,m?13:16,'3Q24',m?11:15,BL,'middle')+T(x(12)-1,m?13:16,'26년 1월',m?11:15,YL,'middle');
  RC.forEach((v,i)=>{const p=PV[i],w=g*.84,X0=x(i)+g*.08,tp=dt(ql(q0+i)+row('레코를레브 매출',f(v)+' mil USD',YL)+row('전 분기보다','+'+f(v-p)+' mil USD',OR));s+=R(X0,y(p),w,b-y(p),i>11?'#c79a00':i>5?'#3f6f9f':'#4b5a67',tp)+R(X0,y(v),w,y(p)-y(v),YL,tp)+T(X0+w/2,y(v)-(m?5:8),pc(v),m?(i==14?13.5:11.5):(i==14?21:17),'#fff')+T(X0+w/2,y(v)-(m?(i==14?19:17):(i==14?31:26)),'+'+pc(v-p),m?(i==14?13.5:11):(i==14?24:17),YL);if(m?i%3==0:1)s+=T(X0+w/2,h-6,ql(q0+i),m?10.5:14.5,i==14?YL:'#fff','middle',700)});
  s+=`<rect x="${x(15)+g*.08}" y="${t+(m?2:4)}" width="${g*.84}" height="${b-t-(m?2:4)}" fill="${YL}" fill-opacity=".07" stroke="${YL}" stroke-width="2" stroke-dasharray="5 5"/>`+(m?'':T(x(15)+g/2,(t+b)/2-10,'발표',17,YL)+T(x(15)+g/2,(t+b)/2+12,'전',17,YL))+T(x(15)+g/2,h-6,'4Q26',m?10.5:14.5,YL,'middle',700);
  return{s:s+HL(4,b,W-4,b,'#fff',1.5),h}},[['전 분기보다 늘어난 매출',YL],['전 분기 매출','#3f6f9f']]);
 /* 회사 매출 YoY 를 만든 것: 줄마다 하나씩 */
 const r0=qi('2Q24'),Q=Object.keys(X.vp),cn=Q.map((q,i)=>{const k=r0+i,p=mi(S.rev[k-4]),d=a=>(mi(a[k])-mi(a[k-4]))/p*100,V=X.vp[q];return[(mi(S.rev[k])/p-1)*100,V[0]/p*100,V[1]/p*100,d(S.gv),d(S.kv)+d(S.ot)]});
 const NM=[['회사 매출 YoY','#fff','%'],['레코를레브 판매량',YL,'%p'],['레코를레브 값',OR,'%p'],['지보크',BL,'%p'],['케베이스·기타',PU,'%p']];
 const dec=A.put(W=>{const m=W<500,h=m?360:392,l=m?4:160,g=(W-l-4)/Q.length,z=m?11.5:16,H=m?[78,86,60,64,56]:[96,86,52,56,58],k=(h-(m?22:26)-10)/H.reduce((a,b)=>a+b),u=m?.5:.92;let s='',t=6;
  Q.forEach((q,i)=>{if(i==9)s+=R(l+g*i,2,g,h-4,'#1f2a34');s+=T(l+g*i+g/2,h-5,q,m?10.5:15,i==9?YL:'#fff','middle',700)});
  NM.forEach((r,j)=>{const hh=H[j]*k,zb=t+hh*([1,1,.62,.62,.62][j])-(j<2?4:0);if(m)s+=T(4,t+12,r[0],12,r[1],'start');else s+=T(4,zb-4,r[0],17,r[1],'start');s+=HL(l,zb,W-4,zb,'#50606e',1);
   cn.forEach((c,i)=>{const v=c[j],b=Math.abs(v)*u*k;s+=R(l+g*i+g*.16,v>=0?zb-b:zb,g*.68,Math.max(1,b),r[1],dt(Q[i]+row(r[0],sg(v)+r[2],r[1])))+T(l+g*i+g/2,v>=0?zb-b-4:zb+b+z*.95,j?sg(v):pc(v)+'%',i==9?z+(m?1:3):z,r[1],'middle',800,LN)});t+=hh});
  return{s,h}});
 /* 쿠싱 약 두 회사 합계 */
 const c0=qi('1Q22'),CO=X.cort,RR=CO.map((_,i)=>mi(S.rc[c0+i])),CB='#8db9e2',mk=A.put(W=>{const m=W<500,h=m?345:390,rm=m?4:112,n=CO.length,g=(W-rm-4)/n,b=h-(m?44:28),x=i=>4+g*(i+.5),y=sc(0,335,m?24:34,b);let s='';
  const up=CO.map((v,i)=>x(i)+' '+y(v+RR[i])),mid=CO.map((v,i)=>x(i)+' '+y(v));s+=PT('M'+mid.join('L')+`L${x(n-1)} ${b}L${x(0)} ${b}Z`,'none',0,'#2f5578')+PT('M'+up.join('L')+'L'+[...mid].reverse().join('L')+'Z','none',0,YL);
  /* 글자 폭 안에서 면의 가장 높은(낮은) 곳을 피해 놓음 */
  const at=(A,i,d)=>{const k=i+d;if(k<0||k>n-1)return y(A[i]);const j=Math.min(n-2,Math.floor(k));return y(A[j]+(A[j+1]-A[j])*(k-j))},TT=CO.map((v,i)=>v+RR[i]),ds=[-.42,0,.42];
  CO.forEach((v,i)=>{const r=Math.round(RR[i]/(RR[i]+v)*100),e=i==n-1,yu=Math.min(...ds.map(d=>at(TT,i,d))),yl=Math.max(...ds.map(d=>at(CO,i,d)));s+=T(x(i),yu-(m?4:6),r+'%',m?(e?12.5:10.5):e?22:16,YL)+T(x(i),yl+(m?13:18),pc(v),m?10.5:e?18:16,'#fff');
   s+=m?`<text transform="translate(${x(i)+4},${b+6}) rotate(-90)" font-size="12" font-weight="700" fill="${e?YL:'#fff'}" text-anchor="end">${ql(c0+i)}</text>`:T(x(i),h-6,ql(c0+i),14.5,e?YL:'#fff','middle',700);
   s+=`<rect x="${x(i)-g/2}" y="0" width="${g}" height="${b}" fill="transparent"${dt(ql(c0+i)+row('레코를레브',f(RR[i])+' mil USD',YL)+row('코셉트 쿠싱 약',f(v)+' mil USD',CB)+row('레코를레브 몫',r+'%'))}/>`});
  if(m)s+=T(x(0)-4,y(200),'레코를레브 몫',13.5,YL,'start')+T(x(9),y(45),'코셉트 매출',13.5,CB);
  else s+=T(x(n-1)+24,y(300),'레코를레브',17,YL,'start')+T(x(n-1)+24,y(300)+23,pc(RR[n-1]),20,YL,'start')+T(x(n-1)+24,y(130),'코셉트',17,CB,'start')+T(x(n-1)+24,y(130)+23,pc(CO[n-1]),20,CB,'start');
  return{s,h}});
 /* 약별 매출과 YoY: 끝 값은 선 오른쪽에 이름과 함께 */
 const BQ=A.o.stacks.drug.map((q,i)=>[q[0],S[q[1]],q[2]||[YL,BL][i]]),bn=qi('3Q26')+1,bk='<div class="lg" id="xrbl"></div><div id="xrb"></div>';
 A.run.push(()=>{const off=new Set(),D=brk(BQ,off,[1e6,'mil USD'],bn),go=mount('xrb',bn,(a,b,W)=>{const m=W<500,Rm=m?62:96,w=W-Rm,o=D(a,b,w),k=o.s.lastIndexOf('<g transform');if(k<0||!o.s.slice(k).includes('YoY'))return{...o,R:Rm};
   let t=o.s.slice(k).replace(/<text[^>]*text-anchor="end"[^>]*>.*?<\/text>/g,'');const ty=+t.match(/translate\(0,([\d.]+)/)[1],E=BQ.filter(q=>!off.has(q[0])&&q[0]!='기타'&&!N0(q[1][b])&&!N0(q[1][b-4])).map(q=>{const c=[...t.matchAll(/data-k="(\d+)" data-f="(#\w+)" cx="([\d.]+)" cy="([\d.]+)"/g)].find(c=>+c[1]==b&&c[2]==q[2]);return c&&[ty+ +c[4],+c[3],q[0],pc((q[1][b]/q[1][b-4]-1)*100)+'%',q[2]]}).filter(e=>e).sort((p,q)=>p[0]-q[0]);
   const z=m?12:16,gp=z*2.45,Y=E.map(e=>e[0]-2);for(let i=1;i<Y.length;i++)Y[i]=Math.max(Y[i],Y[i-1]+gp);const ov=Y.at(-1)+z*1.2-o.h;if(ov>0)for(let i=Y.length-1,q=o.h-z*1.2;i>=0;i--){Y[i]=Math.min(Y[i],q);q=Y[i]-gp}
   return{...o,R:Rm,s:o.s.slice(0,k)+t+E.map((e,i)=>T(e[1]+(m?9:14),Y[i],e[2],z,e[4],'start')+T(e[1]+(m?9:14),Y[i]+z*1.2,e[3],z+3,e[4],'start')).join('')}},qi('4Q19'));legend('xrbl',BQ,off,go)});
 /* 재고, 개월수 = 재고 ÷ 분기 원가 × 3 */
 const inv=A.inv({rv:S.rev,inv:[null,null,null,null,null,null,null,null,null,null,null,null,null,null,null,2.18,2.17,4.82,5.63,8.35,12.5,12.3,14.24,18.12,16.87,17.89,20.12,24.73,29.04,36.54,38.14,38.84,40.88,42.98,45.12,48.17,52.69,67.28,67.46,68.67,74.23,80.93,76.92].map(v=>v&&v*1e6),mo:[null,null,null,null,null,null,null,null,null,null,null,null,null,null,null,4.07,3.63,11.14,5.97,7.36,20.53,10.91,13.27,11.12,8.07,11.16,11.48,11.8,16.38,14.51,13.95,15.39,20.54,16.55,9.96,15.25,18.11,16.96,18.41,18.82,21.06,19.4,18.57],a0:15,name:'재고'});
 /* 주가 차트: 바로 옆에 같은 PSR 값이 두 번 나오면 하나만 */
 A.run.push(()=>{const el=$('mkb');if(!el)return;const fix=()=>{const L=[...el.querySelectorAll('text')].filter(t=>/배$/.test(t.textContent)&&t.getAttribute('fill')=='#FFCB05'&&t.getAttribute('text-anchor')=='middle');L.forEach((t,i)=>{if(L.slice(i+1).some(u=>u.textContent==t.textContent&&Math.abs(u.getAttribute('x')-t.getAttribute('x'))<60)){const c=t.previousElementSibling;if(c?.tagName=='circle')c.remove();t.remove()}})};fix();new MutationObserver(fix).observe(el,{childList:true})});
 /* 2030년 1 bil 까지 */
 const yr=y=>[0,1,2,3].reduce((a,q)=>a+mi(S.rev[(y-2016)*4+q]),0),G=X.g,rd=A.put(W=>{const m=W<500,h=m?330:385,g=(W-8)/8,b=h-(m?24:30),y=sc(0,1080,m?26:32,b),z=m?11.5:18,x=i=>4+g*i;let s='';
  const B=(X0,w,v,c,o,t,nm,zz)=>{s+=(o?`<rect x="${X0}" y="${y(v)}" width="${w}" height="${b-y(v)}" fill="${c}" fill-opacity=".22" stroke="${c}" stroke-width="2.5" stroke-dasharray="7 5"${t}/>`:R(X0,y(v),w,b-y(v),c,t))+T(X0+w/2,y(v)-(m?6:9),nm,zz||z,c)};
  [2023,2024,2025,2026].forEach((Y,i)=>{const L=G[Y],a=(L[0]+L[1])/2,o=Y==2026,v=o?400:yr(Y),w=g*.42;B(x(i)+g*.05,w,a,GR,0,dt(Y+'년 3월에 낸 전망<br>'+L.join('~')+' mil USD'),pc(a));B(x(i)+g*.52,w,v,o?OR:YL,o,dt(Y+'년 '+(o?'11월에 낸 전망<br>395~405':'실제<br>'+f(v))+' mil USD'),pc(v),z+(m?1:2))});
  B(x(4)+g*.22,g*.56,526,BL,1,dt('2027년 증권사 평균 예상<br>526 mil USD'),'526',z+2);
  B(x(7)+g*.05,g*.42,750,GR,1,dt('2025년 6월에 낸 2030년 목표<br>약 750 mil USD'),'750');B(x(7)+g*.52,g*.42,1000,OR,1,dt('2026년 11월에 낸 2030년 목표<br>1,000 mil USD 넘음'),m?'1천+':'1,000+',z+1);
  s+=`<path d="M${x(4)+g*.84} ${y(526)-4}L${x(7)-2} ${y(960)}" stroke="#fff" stroke-width="2" stroke-dasharray="3 6" fill="none"/>`+T(x(5.55),y(m?905:870),m?'해마다 24%':'해마다 24% 늘어야 도달',m?12.5:18,'#fff')+(m?T(x(5.55),y(905)+15,'늘어야 도달',12.5,'#fff'):'');
  for(let i=0;i<8;i++)s+=T(x(i)+g/2,h-6,m?"'"+(23+i):2023+i+'년',m?12:16,i==3?YL:'#fff','middle',700);
  return{s:s+HL(4,b,W-4,b,'#fff',1.5),h}},[['처음 낸 전망·목표',GR],['실제',YL],['가장 최근 회사 전망·목표',OR],['증권사 예상',BL]]);
 return sec('수술로 안 낫는 쿠싱증후군의 알약',A.old('biz','코르티솔을 덜 만들게 하는 약'))
 +sec('성장은 레코를레브 하나, 나머지는 제자리',box('약별 매출과 YoY','mil USD',bk))
 +sec('재고 19개월 치, 3년 평균 14개월보다 많음',box('분기 매출과 재고, 재고 개월수',A.u(A.cv(S.rev))[1]+', 막대는 개월수',inv+'<div class="nt">재고는 1년 새 14% 늘고 매출은 44% 늘어남. 3Q26 재고의 53%는 원재료</div>'))
 +sec('영업사원을 늘린 뒤 두세 분기면 가속',A.key('레코를레브 분기 매출과 영업사원 수, 미국','mil USD',key+'<div class="nt">26년 2월 중순 현장 투입, 회사는 효과까지 6~9개월로 봄. 점선 칸은 아직 발표 전</div>','증원 효과는 3Q26이 첫 분기, 4Q26부터 온전히 반영')
  +box('회사 매출 YoY를 만든 약, 판매량과 값','%p',dec+'<div class="nt">계산. 3Q26 지보크는 한 번뿐인 할인금 조정 −5%p 포함. 3Q24 기타는 1년 전 받은 계약금이 빠진 영향</div>'))
 +sec('코셉트가 키운 시장에서 몫 22%로',box('쿠싱 약 분기 매출, 코셉트와 레코를레브, 레코를레브 몫(%), 미국','mil USD',mk)+who([['코셉트',BL,'코르럼, 이 시장의 첫 번째 약','코르티솔이 붙는 곳을 막음. 3Q26 매출 249 mil USD','다음 약 릴라코릴란트의 FDA 결정은 2027년 3월 17일'],['레코르다티',OR,'이스투리사, 같은 방식의 알약','이탈리아 회사. 2026년 9개월 매출 286 mil EUR, 55% 증가','레코를레브와 새 환자를 직접 다투는 약'],['복제약 회사',PU,'테바·산도스 등','테바는 2024년 코르럼 복제약 출시','레코를레브 복제약은 5곳이 신청, 재판 잠정 2028년 11월'],['암파스타',GN,'바크시미, 코에 뿌리는 저혈당 약','3Q26 매출 59 mil USD, 10% 증가','지보크는 22 mil USD로 14% 감소']]))
 +sec('첫 전망은 늘 낮았고, 2030년은 두 배 반',box('연간 매출, 회사 전망과 실제, 2030년 목표','mil USD',rd+'<div class="nt">범위로 낸 전망은 가운데 값. 24%는 2027년 예상 526에서 2030년 1,000까지 계산</div>'))
 +sec('4Q26, 증원 효과가 이어지는지 확인',A.old('now','4Q26 회사 전망과 증권사 예상'))
 +sec('첫 분기 흑자 뒤 주가 여섯 배',A.old('price','주가·영업이익·PSR'))
 +A.why()};

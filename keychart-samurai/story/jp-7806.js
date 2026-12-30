PG['jp:7806']=A=>{const{S}=A,sec=(t,b)=>`<div class="sec">${t}</div>`+b,box=(h,u,b)=>`<section><h2>${h}${u?` <small>(${u})</small>`:''}</h2>${b}</section>`,RD='#FF6B57';
 const mir=A.inv({rv:S.rev,inv:S.inv,mo:S.invm,a0:9,name:'완제품 재고',hot:i=>S.invm[i]>7});
 /* 연도 축을 나눠 쓰는 칸: [이름,색,값,글자,'bar'|'line'] 모두 위로 자람 */
 const yp=(K,P,o={})=>A.put(W=>{const m=W<500,n=K.length,z=m?14:19,lz=m?13:18,st=(W-12)/n,x=i=>6+st*(i+.5);let s='',y0=0;P.forEach(([nm,c,V,F,ty],k)=>{const ph=m?(o.hm||[])[k]||95:(o.h||[])[k]||120,tp=y0+z+lz*2,bt=tp+ph,mx=Math.max(...V),mn=Math.min(...V),y=ty=='bar'?sc(0,mx,tp,bt):sc(mn-(mx-mn)*.12,mx,tp,bt-6);s+=T(2,y0+z,nm,z,c,'start');
   if(ty!='bar')s+=PT(V.map((v,i)=>(i?'L':'M')+x(i)+' '+y(v)).join(''),c,m?3.5:4.5);
   V.forEach((v,i)=>{const e=i==n-1,t=F(v),d=dt(K[i]+'<br>'+(o.tip?o.tip[k]:nm)+' '+t),w=tw0(t,1);s+=ty=='bar'?R(x(i)-st*.36,y(v),st*.72,bt-y(v),e?YL:c,d):`<circle cx="${x(i)}" cy="${y(v)}" r="${m?4:6}" fill="${e?YL:c}"${d}/>`;s+=T(x(i),y(v)-(ty=='bar'?6:m?9:12),t,Math.min(lz+(e?2:0),st*.98/w),e?YL:c,'middle',800,' class="ln"')});y0=bt+(m?10:14)});
  K.forEach((k,i)=>{const t=m?(o.K||K)[i].replace(/^20(\d\d)$/,"’$1"):K[i];s+=T(x(i),y0+(m?9:12),t,Math.min(m?13:17,st*.98/tw0(t,1)),'#fff','middle',700)});return{s,h:y0+(m?16:20)}});
 /* 신제품 수와 매출, 같은 연도 축 두 칸 */
 const usd=(A.cy(2020,1)!=1),NW=[['2021',42.8,38],['2022',48.98,44],['2023',60.15,102],['2024',71.87,139],['2025',98.81,191],['2026',143.56,752]],bub=yp(NW.map(q=>q[0]),[['한 해 신제품 수 (개)',PU,NW.map(q=>q[2]),v=>v+'','bar'],['연매출 ('+(usd?'mil USD':'bil JPY')+')',BL,NW.map(q=>usd?A.cy(q[0],q[1]*1e9)/1e6:q[1]),v=>f(v),'bar']],{h:[130,130]});
 /* 엠티지와 야만 */
 const L=[['엠티지',YL,[[2018.75,58.4],[2019.75,36],[2020.75,34.8],[2021.75,42.8],[2022.75,49],[2023.75,60.2],[2024.75,71.9],[2025.75,98.8],[2026.75,143.6]]],['야만',PU,[[2017.33,20],[2018.33,23],[2019.33,27.3],[2020.33,23],[2021.33,36.6],[2022.33,40.9],[2023.33,43],[2024.33,32],[2025.33,25]]]],cv=p=>usd?A.cy(p[0],p[1]*1e9)/1e6:p[1];
 const race=A.put(W=>{const m=W<500,H=m?300:360,z=m?13:17,x=t=>14+(t-2017.2)/(2026.95-2017.2)*(W-(m?52:80)),y=sc(0,Math.max(...L[0][2].map(cv)),z*2.4,H-30);let s='';for(let q=2018;q<=2026;q++)if(!m||q%2==0)s+=T(x(q+.5),H-6,q,z-1,'#fff','middle',700);for(const l of L){const P=l[2];s+=`<path d="M${x(P[0][0])} ${H-28}${P.map(p=>'L'+x(p[0])+' '+y(cv(p))).join('')}L${x(P.at(-1)[0])} ${H-28}Z" fill="${l[1]}" opacity=".18"/>`+PT(P.map((p,i)=>(i?'L':'M')+x(p[0])+' '+y(cv(p))).join(''),l[1],4);P.forEach((p,i)=>{const w=i==P.length-1,a=Math.floor(p[0]);s+=`<circle cx="${x(p[0])}" cy="${y(cv(p))}" r="5" fill="${l[1]}"${dt(l[0]+' '+a+(l[1]==YL?'.9':'.4')+' 결산<br>'+pc(cv(p))+(usd?' mil USD':' bil JPY'))}/>`;s+=T(Math.max(14,x(p[0])),y(cv(p))+(l[1]==PU?z+8:-10),pc(cv(p)),w?z+7:z,l[1],'middle',800,' class="ln"')})}
  s+=T(x(2024.4),y(cv([2024.75,80]))-(m?22:34),'엠티지 · 리파',m?15:20,YL,'end',800,' class="ln"')+T(x(2025.55),y(cv([2025.3,25]))+4,'야만',m?15:20,PU,'start',800,' class="ln"');return{s,h:H}});
 const who=[['야만',PU,'일본, 가정용 피부 미용기기','2023년까지 엠티지와 비슷한 성장, 이후 중국 부진으로 매출 40% 감소','엠티지 롤러·얼굴 기기와 경쟁'],['파나소닉',BL,'일본, 나노케어 드라이어','일본 누적 1,900만 대 판매','양판점 드라이어 매대에서 정면 경쟁'],['다이슨',GN,'영국계, 고가 청소기·드라이어','매출 2023년 7.1 → 2025년 6.1 bil GBP','비싼 드라이어 시장을 연 원조, 리파와 같은 값대'],['워크맨',OR,'일본, 작업복 체인','회복 의류를 25.9~26.3월 11.5 bil JPY 판매','엠티지 레드보다 훨씬 싼 회복 의류']];
 return sec('드라이어·샤워헤드를 직접 기획해 매장과 온라인 판매',A.old('biz','고급 미용기기 리파를 기획해 파는 회사'))
 +sec('매출의 절반은 리파 헤어기기',A.old('brk'))
 +sec('매출 43% 늘 때 재고 105% 증가',A.key('분기 매출과 완제품 재고, 재고 개월수',A.u(A.cv(S.rev))[1]+', 막대는 개월수',mir,'재고 개월치 6 아래면 부담 해소, 10이면 2019년 재고 평가손 직전 수준'))
 +sec('1년 신제품 191 → 752개, 재고 급증의 출발점',box('한 해 신제품 수와 연매출, 9월 결산','',bub))
 +sec('같은 유행을 탔던 야만은 정점에서 40% 감소',box('연매출, 엠티지와 야만',usd?'mil USD':'bil JPY',race)+box('경쟁사 규모와 겹치는 곳','',`<div class="who" style="grid-template-columns:repeat(auto-fit,minmax(230px,1fr));margin-top:4px">${who.map(w=>`<div style="--c:${w[1]};grid-column:auto"><b>${w[0]}</b><i>${w[2]}</i><p>${w[3]}</p><p>${w[4]}</p></div>`).join('')}</div>`))
 +sec('4Q26, 43% 성장 뒤 28% 예상',`<section class="nw"><h2>회사 전망과 증권사 예상</h2>${(A.old('now').match(/<div class="ng">[\s\S]*?<\/div>/)||[''])[0]}</section>`)
 +sec('이익은 2년 새 5배, 주가는 4Q26에 30% 하락',A.old('price','주가·영업이익·PER'))
 +A.why()};

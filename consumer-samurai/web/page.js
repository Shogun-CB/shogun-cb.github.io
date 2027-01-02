/* 한 자리 숫자는 마우스를 올리면 한 자리 더 보인다 */
const two=Object.assign(v=>one(v),{tip:v=>v.toFixed(2)});
/* 탭을 누르면 첫 화면에 보이는 차트만 바로 그리고, 나머지는 화면이 뜬 뒤(0.3초) 한 묶음씩 이어 그린다. 다 그린 모습은 한꺼번에 그린 것과 똑같다.
   기간을 같이 쓰는 차트(grp)는 서로 기간을 맞추므로 늘 한 묶음으로 그린다. 아직 안 그린 칸은 높이를 잡아 둔다 */
let Q=null,QT=0,QL=[];
const later=(c,o)=>{if(!Q)return chart(c,o);const e=c.querySelector('.chart'),k=o.grp||c;e.style.minHeight=(phone()?o.hm:o.h)+'px';Q.has(k)||Q.set(k,[]);Q.get(k).push([c,o,e])};
const drawQ=q=>q.forEach(([c,o,e])=>{e.removeAttribute('style');chart(c,o)}),rest=()=>{clearTimeout(QT);const L=QL;QL=[];L.forEach(drawQ)};
const first=f=>{clearTimeout(QT);QL=[];Q=new Map;try{f()}finally{const t=main.getBoundingClientRect().top,top=q=>Math.min(...q.map(z=>z[2].getBoundingClientRect().top))-t,L=[...Q.values()].map(q=>[top(q),q]).sort((a,b)=>a[0]-b[0]);Q=null;
 L.filter(z=>z[0]<innerHeight).forEach(z=>drawQ(z[1]));QL=L.filter(z=>z[0]>=innerHeight).map(z=>z[1]);
 const step=()=>{const q=QL.shift();if(q){drawQ(q);QT=setTimeout(step,16)}};QT=setTimeout(step,300)}};
addEventListener('click',e=>{if(QL.length&&e.target.closest('.jump'))rest()},true);addEventListener('beforeprint',rest);
const card=(p,t,u,src,o)=>{const c=$(`<div class="card"><h2>${t} <span>(${u})</span></h2><div class="chart"></div><div class="src">자료: ${src}</div></div>`);p.append(c);if(o.s.length>1){c.lg=$('<div class="lg"></div>');p.append(c.lg);c.classList.add('hl')}later(c,o)};
/* 위아래로 딱 붙은 두 장(금액 + YoY, 이익 + 이익률). 범례는 맨 아래 하나 */
const duo=(p,A,Z)=>{const w=$('<div class="duo"></div>'),pal={off:new Set(),list:[]},H=[[265,270],[305,320]],top=Math.max(...[A,Z].flatMap(q=>q[3].s.flatMap(s=>s.v)).map(v=>Math.abs(v||0)))*1.25,lm=top>=1e3?tw('0'.repeat(String(Math.round(top)).length),phone()?12:16)+10:0;p.append(w);
 [A,Z].forEach(([t,u,src,o],i)=>{const c=$(`<div class="card hl"><h2>${t} <span>(${u})</span></h2><div class="chart"></div><div class="src"${i||src!=Z[2]?'':' hidden'}>자료: ${src}</div></div>`);w.append(c);if(i&&o.s.length>1){c.lg=$('<div class="lg"></div>');w.after(c.lg)}
  later(c,{...o,nox:!i,lm,pal,h:H[i][0],hm:H[i][1],max:phone()?H[i][1]:H[i][0]})})};
/* 통화: 엔으로 받은 자료를 그 분기(달)의 평균 환율로 나눈다 */
let USD=0,QTR=0;
/* 통화나 월별·분기를 바꿔도 다른 차트가 보던 기간과 화면 위치는 그대로 둔다 */
const flip=(k,set)=>{const y=k.getBoundingClientRect().top,q='.cur2 button',n=[...document.querySelectorAll(q)].indexOf(k);set();KEEP={};for(const z in groups)KEEP[z]={a:groups[z].a,b:groups[z].b};go();KEEP={};const m=document.querySelectorAll(q)[n];if(m)scrollBy(0,m.getBoundingClientRect().top-y)};
const sw=(names,at,set)=>{const b=$(`<div>${names.map((n,i)=>`<button${i==at?' class="on"':''} aria-pressed="${i==at}">${n}</button>`).join('')}</div>`);[...b.children].forEach((k,i)=>k.onclick=()=>i!=at&&flip(k,()=>set(i)));return b};
const grp=(p,t,cur,per)=>{const g=$(`<section class="grp"><h3>${t}</h3></section>`);if(cur){const b=$('<div class="cur2"></div>');if(per)b.append(sw(['월별','분기'],QTR,i=>QTR=i));b.append(sw(['JPY','mil USD'],USD,i=>USD=i));g.append(b)}p.append(g);return g};
const foot=(p,a)=>p.append($(`<div class="card foot">${a.map(([b,t])=>`<p><b>${b}</b> ${t}</p>`).join('')}</div>`));
const mon=m=>m.slice(2,4)+'년 '+ +m.slice(5)+'월';
const yoy=(v,k)=>Object.assign(v.map((x,i)=>x!=null&&v[i-k]>0?(x/v[i-k]-1)*100:null),{raw:v,k,d:0});
const div=(a,b)=>a.map((x,i)=>x!=null&&b[i]?x/b[i]*100:null);
const FXM=D.fx,FXL=Object.keys(FXM).sort().at(-1),avg=a=>{const q=a.map(m=>FXM[m]).filter(Boolean);return q.length?q.reduce((c,v)=>c+v,0)/q.length:FXM[FXL]};
const fxQ=(q,d=0)=>{if(q[0]=='F')return fxY('FY'+(+q.slice(2)-d));if(q[1]=='H'){const y=2000+ +q.slice(2)-d;return avg((q[0]==1?[4,5,6,7,8,9]:[10,11,12,1,2,3]).map(m=>`${m<4?y+1:y}-${String(m).padStart(2,'0')}`))}const n=+q[0],y=2000+ +q.slice(2)-d;return avg([2,1,0].map(k=>`${y}-${String(n*3-k).padStart(2,'0')}`))},fxY=f=>{const y=2000+ +f.slice(2,4);return avg([4,5,6,7,8,9,10,11,12].map(m=>`${y-1}-${String(m).padStart(2,'0')}`).concat([1,2,3].map(m=>`${y}-0${m}`)))};
const BU=()=>USD?'단위: mil USD':'단위: bil JPY',cq=(v,x=F.x)=>USD?v.map((z,i)=>z==null?null:z*1e3/fxQ(x[i])):v,cy=v=>USD?v.map((z,i)=>z==null?null:z*1e3/fxY(F.fy[i])):v,cg=(v,x=F.x)=>USD?v.map((z,i)=>z==null?null:((1+z/100)*fxQ(x[i],1)/fxQ(x[i])-1)*100):v;
const F=D.fin,X=F.x,CO=[['8050','세이코',Y],['7762','시티즌',B],['6952','카시오',O]];
const each=f=>CO.map(([k,n,c])=>({n,c,v:f(F.co[k])}));
const TD='결산단신',at=q=>X.indexOf(q);
/* 3사 비교. 1Q18부터 전부 보인다 */
const Q3=(t,u,f,o={})=>[t,u,TD,{grp:'q',x:X,full:1,h:400,hm:360,s:each(f),...o}],three=(p,...a)=>card(p,...Q3(...a));
/* 월별 금액 막대 + YoY */
const pair=(p,g,t,u,src,x,v,c,o={})=>{const big=Math.max(...v.filter(z=>z!=null));duo(p,[t,u,src,{grp:g,bar:1,x,def:36,defm:20,wide:big>=1e3,...o,s:[{n:t,c,v}]}],[t+' YoY','단위: %',src,{grp:g,x,f:pct,def:36,defm:20,wide:big>=1e3,names:false,s:[{n:'YoY',c,v:o.yoy||yoy(v,12)}]}])};
/* 앞 12달은 YoY 를 내는 데만 쓰고 화면은 그 다음부터 */
const from=(x,v,a)=>{const i=Math.max(0,x.findIndex(m=>m>=a));const y=yoy(v,12);return[x.slice(i).map(mon),v.slice(i),Object.assign(y.slice(i),{raw:v,k:12,d:i})]};

const SRC_JP='일본 재무성 무역통계',SRC_US='미국 통계국',LK={ed:'<a href="https://disclosure2.edinet-fsa.go.jp/">유가증권보고서·반기보고서(EDINET)</a>',td:'<a href="https://www.release.tdnet.info/inbs/I_main_00.html">결산단신(TDnet)</a>',jp:'<a href="https://www.customs.go.jp/toukei/info/index.htm">일본 재무성 무역통계</a>',us:'<a href="https://www.census.gov/foreign-trade/data/IMDB.html">미국 통계국 수입 통계</a>',fx:'<a href="https://fred.stlouisfed.org/series/EXJPUS">세인트루이스 연준</a>'};
const cutE=at('2Q21'),fyx=F.fy.slice(0,-1).concat(F.fy.at(-1)+' 전망');
const EX=D.exp,XM=Object.keys(EX.all.W).sort(),CN=D.ctry,ser=(k,c,j)=>XM.map(m=>EX[k][c]?.[m]?.[j]??(EX[k][c]?0:null));
const L12=XM.slice(-12),TOP=Object.keys(EX.all).filter(c=>c!='W'&&CN[c]).map(c=>[c,L12.reduce((a,m)=>a+(EX.all[c][m]?.[0]||0),0)]).sort((a,b)=>b[1]-a[1]).map(z=>z[0]);
let PICK='W';const NM=c=>c=='W'?'전 세계':CN[c];
const FM=m=>FXM[m]||FXM[FXL];
const EX0=XM[0]<'2018-01'?'2018-01':XM[0];

/* 회사별 탭 */
const SRC_R='유가증권보고서·반기보고서',SRC_C='카시오 결산 설명자료',REG=F.reg;
/* 여러 갈래를 금액과 YoY 두 장으로. L=[[이름,색,[금액,YoY]]] */
const lines=(p,g,t,src,x,L,o={})=>duo(p,[t,BU(),src,{grp:g,x,full:1,s:L.map(([n,c,v])=>({n,c,v:cq(v[0],x)})),...o}],[t+' YoY','단위: %',src,{grp:g,x,full:1,f:pct,s:L.map(([n,c,v])=>({n,c,v:cg(v[1],x)})),...o}]);
const y4=(v,k=4)=>[v,v.map((z,i)=>z!=null&&v[i-k]>0?(z/v[i-k]-1)*100:null)];
const segs=(g,k,n,pal)=>{const c=F.co[k],ks=Object.keys(c.seg).filter(z=>!(k=='8050'&&z=='기타')),S=(t,q)=>[t,BU(),TD,{grp:'s'+k,x:X,full:1,s:ks.map((z,i)=>({n:z.split('·')[0]=='전자사전'?'교육·악기':z,c:pal[i],v:cq(c[q][z])}))}];
 duo(g,S(n+' 사업부별 매출','seg'),S(n+' 사업부별 영업이익','segop'));
 card(g,n+' 사업부별 영업이익률','단위: %',TD,{grp:'s'+k,x:X,full:1,f:pct,h:400,hm:380,s:ks.filter(z=>z!='기타').map((z,i)=>({n:z.split('·')[0]=='전자사전'?'교육·악기':z,c:pal[i],v:div(c.segop[z],c.seg[z])}))})};
const year=(g,k,n,L)=>{const q=REG[k];lines(g,'a'+k,n+(k=='8050'?' 중국·미국':' 지역별')+' 연간 매출',SRC_R,q.ay,L.map(([a,c])=>[a,c,y4(q.an[a],1)]))};
const HF=['반기','1H26은 2026년 4~9월, 2H25는 2025년 10월~2026년 3월입니다. 이 표는 회사가 반기에 한 번만 냅니다.'],P4=[Y,B,G,P];
const seikoTab=p=>{const k='8050',q=REG[k],c=F.co[k],I=(L)=>L.map(([n,z,col])=>[n,col,q.item[z]]);
 const a=grp(p,'사업부',1);segs(a,k,'세이코',[Y,B,G]);
 const b=grp(p,'시계',1);
 lines(b,'h','세이코 시계 도매·소매 매출',SRC_R,REG.h,I([['도매','도매',Y],['소매','소매',B]]));
 lines(b,'h','세이코 지역별 시계 매출',SRC_R,REG.h,['일본','미주','유럽','아시아·기타'].map((z,i)=>[z,P4[i],q.reg['시계'][z]]));
 const d=grp(p,'전자부품·시스템',1);
 lines(d,'h','세이코 전자부품 제품별 매출',SRC_R,REG.h,I([['수정진동자·전지','전자',Y],['정밀부품','정밀',B],['프린터 부품','프린팅',G]]));
 lines(d,'h','세이코 시스템 사업 매출',SRC_R,REG.h,I([['IT 시스템','시스템',Y],['IoT','IoT',B],['결제','결제',G]]));
 const e=grp(p,'전사 지역',1);
 lines(e,'dx','세이코 일본·해외 매출',TD,c.dx,[['해외',B,c.ovsL],['일본',Y,c.domL]]);
 year(e,k,'세이코',[['중국',P],['미국',B]]);
 foot(p,[['도매','세이코 자체 브랜드를 만들어 매장에 넘기는 매출입니다. 수리도 들어갑니다.'],['소매','와코 등 직접 운영하는 매장 매출입니다. 다른 회사 시계도 팝니다.'],['지역별 시계','회사가 1H21부터 공개했습니다. 와코 백화점이 들어간 시계 사업부 숫자입니다.'],['일본·해외','4Q15~3Q16은 회사가 발표한 전년 대비 증감률로 거꾸로 계산했습니다.'],HF,['미국','회사가 FY22부터 따로 냈습니다.'],['시계 사업부','2Q21부터 와코와 벽시계 등이 합쳐졌습니다. YoY는 같은 기준끼리 비교했습니다.'],['출처',LK.td+' · '+LK.ed]])};
const citizenTab=p=>{const k='7762',q=REG[k];
 const a=grp(p,'사업부',1);segs(a,k,'시티즌',[B,Y,G]);
 [['시계','시계'],['공작기계','공작기계'],['디바이스','디바이스']].forEach(([z,n])=>lines(grp(p,n+' 지역별',1),'h',`시티즌 지역별 ${n} 매출`,SRC_R,REG.h,['일본','미주','유럽','아시아'].map((r,i)=>[r,P4[i],q.reg[z][r]])));
 year(grp(p,'전사 지역',1),k,'시티즌',[['일본',Y],['미국',B],['유럽',G],['아시아',P]]);
 foot(p,[['사업부 지역별','회사가 1H21부터 공개했습니다.'],['시계','시티즌·부로바 완제품과 미요타 무브먼트를 합친 숫자입니다.'],['디바이스','자동차·LED 부품에 프린터와 건강기기를 더했습니다. 회사가 FY26부터 한 사업부로 합쳐서 그 전도 똑같이 더했습니다.'],HF,['아시아','중국을 포함합니다. 회사가 내는 중국 숫자는 FY25에 기준이 달라진 것으로 보여 따로 그리지 않았습니다.'],['출처',LK.td+' · '+LK.ed]])};
const casioTab=p=>{const k='6952',q=F.casio,r=REG[k],sr=SRC_C,w=q.x.map(z=>F.co[k].seg['시계'][at(z)]),sh=v=>v.map((z,i)=>z==null?null:z*w[i]/100),g=q.gV,R=[['일본',Y,'국내'],['북미',B,'북미'],['유럽',G,'유럽'],['중국',P,'중국'],['그 밖',V,'기타']];
 const a=grp(p,'사업부',1);segs(a,k,'카시오',[O,B,V]);
 const b=grp(p,'지샥과 카시오 워치',1);
 lines(b,'gs','지샥·카시오 워치 매출',sr,q.x,[['지샥',O,y4(g)],['카시오 워치 등',B,y4(g.map((v,i)=>v==null?null:w[i]-v))]]);
 lines(b,'gs','지샥 메탈·플라스틱 매출',sr,q.x,[['플라스틱',B,y4(q.plasticV)],['메탈',Y,y4(q.metalV)]]);
 card(b,'카시오 시계 매출에서 지샥 비중','단위: %',sr,{grp:'gs',full:1,x:q.x,f:pct,h:380,hm:340,s:[{n:'지샥 전체',c:O,v:q.g},{n:'플라스틱',c:B,v:q.plastic},{n:'메탈',c:Y,v:q.metal}]});
 {const i=q.units.findIndex(v=>v!=null),x=q.x.slice(i),n=q.units.slice(i),v=n.map((z,j)=>z&&g[i+j]!=null?g[i+j]/z*100*(USD?1e3/fxQ(x[j]):1):null),o={grp:'gu',full:1,x,names:false};
  duo(b,['지샥 판매량','단위: 만 개',sr,{...o,bar:1,f:int,u:'만 개',s:[{n:'지샥',c:O,v:n}]}],['지샥 판매량 YoY','단위: %',sr,{...o,f:pct,s:[{n:'YoY',c:O,v:yoy(n,4)}]}]);
  duo(b,['지샥 1개당 매출',USD?'단위: USD':'단위: 천 엔',sr,{...o,s:[{n:'지샥',c:O,v}]}],['지샥 1개당 매출 YoY','단위: %',sr,{...o,f:pct,s:[{n:'YoY',c:O,v:y4(v)[1]}]}])}
 const d=grp(p,'시계 지역별',1);
 card(d,'카시오 지역별 시계 매출',BU(),sr,{grp:'gs',full:1,x:q.x,h:420,hm:390,s:R.map(([n,c,z])=>({n,c,v:cq(q.mix[z],q.x)}))});
 {const i=q.loc['북미'].findIndex(v=>v!=null);card(d,'카시오 지역별 시계 매출 YoY, 현지 통화','단위: %',sr,{grp:'gl',full:1,x:q.x.slice(i),f:pct,h:440,hm:400,s:R.map(([n,c,z])=>({n,c,v:q.loc[z].slice(i)}))})}
 {const i=q.ia.findIndex(v=>v!=null);lines(d,'ia','카시오 인도·아세안 시계 매출',sr,q.x.slice(i),[['인도·아세안',T,y4(sh(q.ia).slice(i))]],{names:false})}
 const e=grp(p,'교육·악기',1),N=[['교육','EdTech',B],['악기','사운드',V]];
 lines(e,'ed','카시오 교육·악기 매출',sr,r.e,N.map(([n,z,c])=>[n,c,[r.rev[z],r.revY[z]]]));
 {const i=r.op.EdTech.findIndex(v=>v!=null),x=r.e.slice(i),S=f=>N.map(([n,z,c])=>({n,c,v:f(z).slice(i)}));duo(e,['카시오 교육·악기 영업이익',BU(),sr,{grp:'eo',x,full:1,s:S(z=>cq(r.op[z],r.e))}],['카시오 교육·악기 영업이익률','단위: %',sr,{grp:'eo',x,full:1,f:pct,s:S(z=>div(r.op[z],r.rev[z]))}])}
 const h=grp(p,'전사 지역',1);
 lines(h,'s'+k,'카시오 일본·해외 매출','카시오 결산 참고자료',r.q,[['해외',B,r['해외']],['일본',Y,r['일본']]]);
 lines(h,'hc','카시오 지역별 전체 매출','카시오 결산 참고자료',r.h,[['일본','국내'],['북미','북미'],['유럽','유럽'],['아시아·기타','아시아·기타']].map(([n,z],i)=>[n,P4[i],r.reg[z]]));
 foot(p,[['지샥 매출','1Q22까지는 회사가 낸 금액이고, 2Q22부터는 회사가 낸 비중(정수)을 시계 매출에 곱해 분기마다 3억 엔쯤 차이가 날 수 있습니다. 베이비지를 포함합니다. 회사가 나눠서 낸 첫 분기가 2Q18입니다.'],['카시오 워치 등','시계 매출에서 지샥을 뺀 값입니다. 에디피스·오셔너스·프로트렉도 들어 있습니다.'],['지샥 판매량','회사가 낸 첫 분기가 2Q21입니다. 1Q22까지는 베이비지가 들어 있는지 회사가 적지 않았습니다.'],['지역별 시계 매출','1Q22까지는 회사가 막대그래프로만 내서 막대 길이를 재 옮겼습니다. 1% 안쪽 차이가 날 수 있습니다.'],['지샥 1개당 매출','지샥 매출을 판매량으로 나눈 값입니다. 매장 판매가가 아니라 카시오가 받은 금액입니다.'],['인도·아세안','지역별 매출의 그 밖에 들어 있는 숫자입니다.'],['교육','공학용·일반 계산기와 전자사전입니다. 1Q21까지 교육·악기 매출은 당시 사업 매출에 회사가 낸 구성비(대략값)를 곱해 7억 엔쯤 차이가 날 수 있습니다.'],['악기','전자피아노와 키보드입니다. 회사가 사운드라고 부르는 사업입니다.'],['교육·악기 영업이익','회사가 낸 이익률(정수)을 매출에 곱했습니다. 악기는 3Q22부터 회사가 낸 금액입니다. 회사가 나눠서 낸 첫 분기가 2Q21입니다.'],['반기','1H26은 2026년 4~9월, 2H25는 2025년 10월~2026년 3월입니다.'],['시계','1Q20까지는 설명자료의 시계 매출과 이익률로 계산했습니다.'],['관세 환급','2026년 4~9월 이익에 미국 관세 환급이 들어 있습니다. 3Q26 시계 영업이익률은 환급을 빼면 18.7%입니다.'],['출처',LK.td+' · 카시오 결산 설명자료·참고자료 · '+LK.ed]])};

const TABS=[['fin','전사 실적',p=>{
  const a=grp(p,'분기 실적',1);
  duo(a,Q3('매출',BU(),c=>cq(c.rev)),Q3('매출 YoY','단위: %',c=>cg(c.revY),{f:pct}));
  duo(a,Q3('영업이익',BU(),c=>cq(c.op)),Q3('영업이익률','단위: %',c=>div(c.op,c.rev),{f:pct}));
  duo(a,Q3('순이익',BU(),c=>cq(c.ni)),Q3('매출총이익률','단위: %',c=>div(c.gp,c.rev),{f:pct}));
  duo(a,Q3('판매관리비',BU(),c=>cq(c.gp.map((v,i)=>v-c.op[i]))),Q3('매출 대비 판매관리비','단위: %',c=>div(c.gp.map((v,i)=>v-c.op[i]),c.rev),{f:pct}));
  const b=grp(p,'연간 실적과 회사 전망',1),n=fyx.length-1,Z=(t,u,f,o={})=>[t,u,TD,{grp:'y',x:fyx.map(z=>phone()?z.replace(' 전망','E'):z),fc:n,s:each(f),...o}];
  duo(b,Z('연간 매출',BU(),c=>cy(c.an.rev)),Z('연간 매출 YoY','단위: %',c=>cy(c.an.rev).map((v,i,q)=>i?(v/q[i-1]-1)*100:null),{f:pct}));
  duo(b,Z('연간 영업이익',BU(),c=>cy(c.an.op)),Z('연간 영업이익률','단위: %',c=>div(c.an.op,c.an.rev),{f:pct}));
  foot(p,[['분기','실제 달력 분기입니다. 3Q26은 2026년 7~9월입니다.'],['연간','4월에 시작해 다음 해 3월에 끝납니다. FY27은 2027년 3월에 끝나는 해입니다.'],['전망',`세 회사가 가장 최근 결산에서 낸 전망입니다.`],['관세 환급','2026년 4~9월 영업이익에 미국 관세를 돌려받은 돈이 들어 있습니다. 시티즌 36억 엔, 카시오 28억 엔(2Q26 21억, 3Q26 7억)입니다.'],['mil USD','엔 금액을 그 분기 평균 환율로 나눈 값입니다. 연간은 그 회계연도 평균이고, FY27은 2026년 4월부터 지금까지의 평균입니다. YoY도 달러로 다시 계산합니다.'],['4Q24 카시오','랜섬웨어 피해로 출하가 막혔던 분기입니다. 그래서 4Q25 증가율이 크게 나옵니다.'],['출처',LK.td]])}],
 ['watch','시계부문',p=>{
  const a=grp(p,'시계부문 비교',1);
  duo(a,Q3('시계 매출',BU(),c=>cq(c.seg['시계'])),Q3('시계 매출 YoY','단위: %',c=>cg(c.wY),{f:pct}));
  duo(a,Q3('시계 영업이익',BU(),c=>cq(c.segop['시계'])),Q3('시계 영업이익률','단위: %',c=>div(c.segop['시계'],c.seg['시계']),{f:pct}));
  three(a,'전체 매출에서 시계 비중','단위: %',c=>div(c.seg['시계'],c.rev),{f:pct});
  const r=grp(p,'지역별 시계 매출 비교',1),sr=SRC_R+', 카시오 결산 설명자료',RG=F.reg,one3=(z,i)=>[['세이코',Y,RG['8050'].reg['시계'][z]],['시티즌',B,RG['7762'].reg['시계'][z.slice(0,3)=='아시아'?'아시아':z]],['카시오',O,RG.cw[z]]].map(([n,c,v])=>({n,c,v:i?cg(v[1],RG.h):cq(v[0],RG.h)}));
  ['일본','미주','유럽','아시아·기타'].forEach(z=>duo(r,[z+' 시계 매출',BU(),sr,{grp:'rw',x:RG.h,full:1,s:one3(z,0)}],[z+' 시계 매출 YoY','단위: %',sr,{grp:'rw',x:RG.h,full:1,f:pct,s:one3(z,1)}]));
  foot(p,[['세이코 시계','2Q21부터 와코 백화점과 벽시계 등이 합쳐진 사업부 숫자입니다. 그 전은 손목시계 사업만입니다. YoY는 같은 기준끼리 비교했습니다.'],['카시오 시계','1Q20까지는 설명자료에 나온 시계 매출과 이익률로 계산했습니다. 이때 영업이익은 이익률이 정수라 조금 다를 수 있습니다.'],['시티즌 시계','시티즌·부로바 완제품과 미요타 무브먼트를 합친 숫자입니다. 2Q24부터 사업부 기준이 조금 바뀌었습니다.'],['지역별','세이코와 시티즌은 이 표를 반기에 한 번만 냅니다. 1H26은 2026년 4~9월, 2H25는 2025년 10월~2026년 3월입니다. 세이코는 와코 백화점이 들어간 시계 사업부 숫자이고, 카시오의 미주는 북미만입니다. 카시오 중남미는 아시아·기타에 들어갑니다.'],['관세 환급','2026년 4~9월 이익에 미국 관세 환급이 들어 있습니다. 카시오 3Q26 시계 영업이익률은 환급을 빼면 18.7%입니다.'],['출처',LK.td+' · '+LK.ed+' · 카시오 결산 설명자료']])}],
 ['seiko','세이코',seikoTab],['citizen','시티즌',citizenTab],['casio','카시오',casioTab],
 ['exp','일본 수출',p=>{
  const k=$('<div class="pick"></div>');['W',...TOP.slice(0,11)].forEach(c=>{const b=$(`<button${c==PICK?' class="on" aria-pressed="true"':''}>${NM(c)}</button>`);b.onclick=()=>{PICK=c;const y=scrollY;go();scrollTo(0,y)};k.append(b)});p.append(k);
  const to=PICK=='W'?'':` ${NM(PICK)}행`,sr=SRC_JP;
  [['all','손목시계 전체',B],['mech','기계식 시계',Y],['quartz','쿼츠 시계',G],['move','무브먼트',V]].forEach(([z,n,c])=>{if(!EX[z]?.[PICK]||z=='move'&&PICK!='W'&&L12.reduce((a,m)=>a+(EX.move[PICK][m]?.[0]||0),0)<5e5)return;const g=grp(p,n,1),v0=ser(z,PICK,0),big=!USD&&Math.max(...v0)>=1e6,v=v0.map((q,i)=>q==null?null:USD?q/1e3/FM(XM[i]):q/(big?1e6:1e3)),n1=ser(z,PICK,1).map(q=>q==null?null:q/1e4),pr=v0.map((q,i)=>n1[i]>0?q/n1[i]/1e4*(USD?1e3/FM(XM[i]):z=='move'?1e3:1):null);
   const[x,v2,y2]=from(XM,v,EX0),[,q2,qy]=from(XM,n1,EX0),[,p2]=from(XM,pr,EX0);
   pair(g,'e',`일본${to} ${n} 수출액`,USD?'단위: mil USD':big?'단위: bil JPY':'단위: mil JPY',sr,x,v2,c,{f:big||USD?two:int,yoy:y2});
   pair(g,'e',`일본${to} ${n} 수출량`,'단위: 만 개',sr,x,q2,c,{f:sm,u:'만 개',yoy:qy});
   card(g,`일본${to} ${n} 수출 단가`,USD?'단위: USD':z=='move'?'단위: 엔':'단위: 천 엔',sr,{grp:'e',x,def:36,defm:20,h:320,hm:280,names:false,...(z=='move'&&!USD?{f:int}:{}),s:[{n:'단가',c,v:p2}]})});
  if(PICK=='W'){const g=grp(p,'나라별',1,1),qx=[],qm={};XM.forEach(m=>{const q=Math.ceil(+m.slice(5)/3)+'Q'+m.slice(2,4);if(!qm[q]){qm[q]=[];qx.push(q)}qm[q].push(m)});const xs=qx.filter(q=>qm[q].length==3),pal=[B,O,G,P,Y,V];
   [['mech','기계식 시계'],['quartz','쿼츠 시계'],['move','무브먼트']].forEach(([z,n])=>{if(!EX[z])return;const t=Object.keys(EX[z]).filter(c=>c!='W'&&CN[c]).map(c=>[c,L12.reduce((a,m)=>a+(EX[z][c][m]?.[0]||0),0)]).sort((a,b)=>b[1]-a[1]).slice(0,6);
    card(g,`${n} 나라별 ${QTR?'분기':'월별'} 수출액`,BU(),sr,{...(QTR?{grp:'c',x:xs,full:1}:{grp:'cm',x:XM.map(mon),def:24,defm:13}),f:two,h:440,hm:420,s:t.map(([c],i)=>({n:CN[c],c:{304:B,108:P,207:O,112:G,105:'#E04A50',601:V,123:T,103:K}[c]||pal[i],v:QTR?cq(xs.map(q=>qm[q].reduce((a,m)=>a+(EX[z][c][m]?.[0]||0),0)/1e6),xs):XM.map(m=>(EX[z][c][m]?.[0]||0)/(USD?1e3*FM(m):1e6))}))})})}
  foot(p,[['범위','일본 공장에서 나간 물량입니다. 카시오는 태국·중국 공장 비중이 커서 이 숫자에 덜 잡힙니다.'],['기계식','태엽으로 가는 자동·수동 손목시계입니다.'],['쿼츠','전지로 가는 손목시계입니다. 스마트워치도 들어갑니다.'],['네덜란드·홍콩·싱가포르','유럽과 아시아로 다시 나가는 물류 거점이라 실제 판매국과 다를 수 있습니다.'],['무브먼트','시계 안에 들어가는 구동 장치입니다. 시티즌의 미요타와 세이코가 다른 시계 회사에도 팝니다. 대부분 홍콩을 거쳐 나갑니다.'],['품목 번호','기계식 910121·910129·910221·910229 · 쿼츠 9101·9102의 11·12·19'+(EX.move?' · 무브먼트 9108':'')],['갱신','다음 달 28일쯤 새 달이 나옵니다.'],['출처',LK.jp]])}],
 ['us','미국 수입',p=>{
  const U=D.us,xm=Object.keys(U.W).sort(),a=grp(p,'미국이 사 간 손목시계');
  [['JP','일본산',O],['W','전체',B],['CH','스위스산',P],['TH','태국산',G],['CN','중국산',V]].forEach(([k,n,c])=>{const[x,v,y]=from(xm,xm.map(m=>U[k][m]/1e6),'2018-01');pair(a,'u',`미국 ${n} 손목시계 수입`,'단위: mil USD',SRC_US,x,v,c,{yoy:y,wide:k=='W'||k=='CH'?false:undefined})});
  if(D.box){const b=grp(p,'카시오 아메리카 시계 수입'),q=D.box,x=q.x.map(mon);
   duo(b,['카시오 아메리카 시계 수입량','단위: 박스','임포트예티',{grp:'bx',bar:1,x,def:36,defm:14,part:x.length-1,wide:true,f:int,s:[{n:'박스',c:O,v:q.v}]}],['카시오 아메리카 시계 수입량 YoY','단위: %','임포트예티',{grp:'bx',x,def:36,defm:14,wide:true,f:pct,names:false,s:[{n:'YoY',c:O,v:yoy(q.v,12).map((v,k)=>k==x.length-1?null:v)}]}])}
  {const b=grp(p,'미국 법인 해상 수입');[['casio','카시오 아메리카',O],['citizen','시티즌 아메리카',B]].forEach(([k,n,c])=>{const q=D.ship[k],m=Object.keys(q).sort();pair(b,'sh',`${n} 선적 건수`,'단위: 건','임포트예티',m.map(mon),m.map(z=>q[z]),c,{f:int,wide:false})})}
  foot(p,[...(D.box?[['박스 수','임포트예티 월별 차트에서 읽은 어림값이라 실제와 조금 다를 수 있습니다. 26년 12월은 18일까지입니다.']]:[]),['범위','만든 나라 기준입니다. 금·백금 케이스 시계는 빠져 있습니다.'],['태국산','카시오와 시티즌 등 일본 회사의 시계 공장이 태국에 있습니다.'],['스위스산','2025년 4월과 7월은 관세 인상 전에 미리 들여온 물량이 몰렸습니다.'],['선적 건수','회사가 배로 받은 짐 전체입니다. 카시오는 계산기와 전자악기가 대부분이고 시계는 약 14%, 시티즌은 시계 상자와 진열대가 많습니다. 세이코는 비행기로 들여와 배로 온 기록이 거의 없습니다.'],['품목 번호','9102'],['갱신','다다음 달 5일쯤 새 달이 나옵니다.'],['출처',LK.us+' · <a href="https://www.importyeti.com/company/casio-america">임포트예티</a>']])}],
 ['etc','검색량·환율',p=>{
  const N=[['g-shock','지샥',O],['casio','카시오',G],['seiko','세이코',Y],['citizen watch','시티즌',B],['grand seiko','그랜드세이코',V]];
  const a=grp(p,'구글 검색량');[['WW','전 세계'],['US','미국']].forEach(([g,n])=>{const s=D.trend[g];if(!s)return;const w=[...new Set(Object.values(s).flatMap(o=>Object.keys(o)))].sort().slice(0,-1),ms=[...new Set(w.map(d=>d.slice(0,7)))],mo=k=>ms.map(m=>{const q=w.filter(d=>d.startsWith(m)&&s[k][d]!=null);return q.length?q.reduce((c,d)=>c+s[k][d],0)/q.length:null});
   card(a,`${n} 시계 브랜드 구글 검색량`,'단위: 가장 높았던 주 100','구글 트렌드, 월평균',{x:ms.map(mon),def:36,defm:20,h:440,hm:400,s:N.filter(z=>s[z[0]]).map(([k,n,c])=>({n,c,v:mo(k)}))})});
  const b=grp(p,'엔·달러 환율'),x=Object.keys(D.fx).sort(),[q,v,y]=from(x,x.map(m=>D.fx[m]),'2018-01');
  card(b,'1달러당 엔','단위: 엔, 월평균','세인트루이스 연준',{grp:'f',x:q,f:int,def:36,defm:20,h:340,hm:300,names:false,s:[{n:'엔',c:B,v}]});
  card(b,'1달러당 엔 YoY','단위: %','세인트루이스 연준',{grp:'f',x:q,f:pct,def:36,defm:20,h:300,hm:260,names:false,s:[{n:'YoY',c:B,v:y}]});
  foot(p,[['검색량','다섯 검색어를 같은 자로 잰 값이라 서로 비교할 수 있습니다. 가장 높았던 주가 100이고, 그 주들을 달마다 평균 냈습니다.'],['환율','숫자가 커지면 엔이 싸진 것입니다. 세 회사 모두 해외 매출이 커서 엔이 싸지면 매출이 늘어납니다.'],['출처','<a href="https://trends.google.com/trends/">구글 트렌드</a> · '+LK.fx]])}]];

/* 업종이 늘면 여기에 한 줄씩 더한다: [주소, 이름, 탭들] */
const MENU=[['watch','시계',TABS]];
const nav=document.getElementById('nav'),main=document.getElementById('main');
const find=()=>{const h=location.hash.slice(1).split('-'),m=MENU.find(z=>z[0]==h[0])||MENU[0];return[m,m[2].find(z=>z[0]==h[1])||m[2][0]]};
function go(){clearTimeout(QT);QL=[];const[m,t]=find();nav.innerHTML=MENU.map(z=>`<a href="#${z[0]}-${z[2][0][0]}"${z==m?' class="on" aria-current="page"':''}>${z[1]}</a>`).join('');for(const g in groups)delete groups[g];main.innerHTML='';
 main.append($(`<div class="sub">${m[2].map(z=>`<a href="#${m[0]}-${z[0]}"${z==t?' class="on" aria-current="true"':''}>${z[1]}</a>`).join('')}</div>`));t[2](main);
 const gs=[...main.querySelectorAll('.grp')];if(gs.length>1){const j=$('<div class="jump"></div>');gs.forEach(g=>{const b=$(`<button>${g.querySelector('h3').textContent}</button>`);b.onclick=()=>g.scrollIntoView({behavior:'smooth'});j.append(b)});main.querySelector('.sub').after(j)}}
addEventListener('hashchange',()=>{first(go);scrollTo(0,0)});let W0=phone();addEventListener('resize',()=>{if(phone()!=W0){W0=phone();go()}});
document.fonts.load("800 16px '42dot Sans'").catch(()=>{}).then(()=>first(go));

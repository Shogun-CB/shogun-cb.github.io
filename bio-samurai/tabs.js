/* 바이오사무라이 나중에 더한 탭: 제약사(실적, 연구비, 약별 매출, 국내, 중국) 등. 차트 부품은 common/samurai.js, 설명 부품(say)은 index.html 에 있다 */
const LC=[B,O,G,Y,V,P,T,K];
/* 자료 묶음 {x, v:{이름:매출}, y:{이름:YoY}, o:{이름:영업이익}} 을 매출, YoY, 영업이익률 차트로. ns 는 [이름, 색] 또는 이름 */
const tri=(p,t,A,ns,g,u,src,o={})=>{const N=ns.map((e,i)=>Array.isArray(e)?e:[e,LC[i]]).filter(([n])=>A.v[n]),k=o.k||1,b={grp:g,x:A.x,def:16,defm:10,h:460,hm:420,...o.all},S=f=>N.map(([n,c])=>({n,c,v:f(n)})),W=Math.max(...N.flatMap(([n])=>A.v[n]))/k;
 card(p,t+' 매출','단위: '+u,src,{...b,u:' '+u,wide:W>=1e4?2:W>=1e3?1:0,s:S(n=>A.v[n].map(v=>v==null?null:v/k)),...o.v});
 card(p,t+' 매출 YoY','단위: %',src,{...b,...PC,s:S(n=>A.y[n]),...o.y});
 /* y1: 한 번에 털어 낸 비용으로 분기마다 튀는 회사들은 최근 네 분기를 더해 나눈다 */
 const four=(v,i)=>{const w=v.slice(Math.max(0,i-3),i+1);return i>2&&w.every(x=>x!=null)?w.reduce((a,c)=>a+c,0):null};
 if(o.m!==0)card(p,t+' 영업이익률'+(o.y1?', 최근 1년':''),'단위: %',src,{...b,...PC,s:S(n=>A.v[n].map((v,i)=>{const r=o.y1?four(A.v[n],i):v,e=o.y1?four(A.o[n],i):A.o[n][i];return r>0&&e!=null?e/r*100:null})),...o.m})};

/* 분기마다 크게 튀는 숫자는 최근 네 분기를 더해서 본다 */
const sum1=v=>v.map((_,i)=>{const w=v.slice(Math.max(0,i-3),i+1);return i<3||w.some(x=>x==null)?null:w.reduce((a,c)=>a+c,0)});
const roll=A=>{const f=o=>Object.fromEntries(Object.entries(o||{}).map(([n,v])=>[n,sum1(v).slice(3)])),v=f(A.v);return{x:A.x.slice(3),v,o:f(A.o),y:Object.fromEntries(Object.entries(v).map(([n,w])=>[n,yoy(w,4)]))}};
/* 이름마다 한 줄씩: 금액이나 건수, 바로 아래 YoY. min: 1년 전 값이 이보다 작으면 YoY 를 비운다(몇 백 %로 튀어 다른 선이 눌린다) */
const pair=(p,t,u,src,g,A,ns,o={})=>{const N=ns.map((e,i)=>Array.isArray(e)?e:[e,LC[i]]).filter(([n])=>A.v[n]),b={grp:g,x:A.x,def:16,defm:10,h:460,hm:420,...o.all},S=f=>N.map(([n,c])=>({n,c,v:f(n)}));
 card(p,t,'단위: '+u,src,{...b,u:u.length<3?u:' '+u,f:o.f||int,s:S(n=>A.v[n]),...o.v});
 card(p,t+' YoY','단위: %',src,{...b,...PC,s:S(n=>(A.y?.[n]||yoy(A.v[n],4)).map((e,i)=>o.min&&!(A.v[n][i-4]>=o.min)?null:e)),...o.y})};

function pharmaT(p){const A=D.f_ph,us='미국 증권거래위원회 공시',eu='회사 분기 보고서';
 let s=sec(p,'미국 제약사');tri(s,'미국 제약사',A,['존슨앤드존슨','일라이릴리','머크','애브비','화이자','브리스톨'],'ph','bil USD',us,{k:1e3,y1:1,all:{def:12}});
 s=sec(p,'미국 바이오 회사');tri(s,'미국 바이오 회사',A,['암젠','길리어드','리제네론','버텍스','바이오젠'],'pb','bil USD',us,{k:1e3,y1:1});
 s=sec(p,'유럽 제약사');tri(s,'유럽 제약사',A,['노바티스','아스트라제네카','사노피','노보노디스크','GSK'],'pe','bil USD',eu,{k:1e3,y1:1});
 }
function krT(p){const A=D.f_kr,src='금융감독원 공시';let s;
 if(D.kall){const K_=D.kall,t=`국내 상장 제약사 ${K_.n}곳`,o={x:K_.x,def:20,defm:11};s=sec(p,'국내 상장 제약사 전체');
  duo(s,t+' 매출','조원',src,'ka',K_.v['매출'],K_.v['매출 YoY'],{...o,n:'모두 더한 값',s2:[{n:'한가운데 회사',c:Y,v:K_.v['한가운데 회사']}],y:{h:360,hm:340}});card(s,t+' 영업이익률','단위: %',src,{...o,f:pct,h:340,hm:300,names:false,s:[{n:'영업이익률',c:O,v:K_.v['영업이익률']}]});
  }
 s=sec(p,'국내 제약사');
 tri(s,'국내 제약사',A,['셀트리온','유한양행','한미약품','대웅제약','SK바이오팜'],'kr','억원',src);
 s=sec(p,'국내 바이오 기술 회사');pair(s,'국내 바이오 기술 회사 매출, 최근 1년','억원',src,'kb',roll(A),['알테오젠','에스티팜','리가켐바이오','에이비엘바이오']);
 if(D.from){s=sec(p,'국내 회사의 새 임상');const v=sum1(D.from.v['한국 회사']);duo(s,'국내 회사가 미국 등록부에 올린 새 임상, 최근 1년','건','미국 국립보건원 ClinicalTrials.gov','kc',v.slice(3),yoy(v,4).slice(3),{x:D.from.x.slice(3),def:24,defm:14,u:'건',f:int});}
 notes(p,['셀트리온'])}
function cnT(p){const A=D.f_cnq,H=D.f_cnh;let s=sec(p,'중국 제약사');
 tri(s,'중국 제약사',A,['비원메디슨','헝루이제약','CSPC'],'cn2','mil USD','중국·홍콩·미국 공시');
 s=sec(p,'중국 신약 회사');const Z=Object.fromEntries(Object.entries(H.y).map(([n,v])=>[n,v.map((e,i)=>H.v[n][i-2]>=(n=='켈룬바이오'?60:100)?e:null)]));
 tri(s,'중국 신약 회사',{...H,y:Z},['시노바이오팜','이노벤트','한소제약','아케소','켈룬바이오'],'cnh','mil USD','홍콩 거래소 공시',{all:{def:12,defm:8},m:0,y:{floor:-50}});
 cnShare(p);}

/* 새 임상을 약 종류, 병, 중국 회사 비중으로 */
function typeT(p){const src='미국 국립보건원 ClinicalTrials.gov',o={all:{def:16,defm:9}};let s=sec(p,'약 종류별 새 임상');
 pair(s,'약 종류별 새 임상, 최근 1년','건',src,'tk',roll(D.kind),['ADC','이중항체','GLP-1','CAR-T','siRNA·ASO','방사성 치료제'],o);
 if(D.pmoda){s=sec(p,'약 종류별 연구 논문');pair(s,'약 종류별 연구 논문, 최근 1년','편',PM,'tp',roll({x:D.pmoda.x,v:D.pmoda.v}),[['GLP-1 비만약',G],['CAR-T',Y],['ADC',B],['이중항체',O],['단백질 분해제',T],['방사성 치료제',P]],{all:{def:16,defm:9}});
  }
 s=sec(p,'병별 새 임상');pair(s,'병별 새 임상, 최근 1년','건',src,'ti',roll(D.ill),['암','자가면역·염증','비만·당뇨','뇌·신경·정신','감염병','심장·혈관'],{...o,v:{ceil:600}});
 s=sec(p,'중국 회사 비중');const c={'전체':Y,'1상':B,'2상':O,'3상':G},b={x:D.cn.x,def:20,defm:11,...PC,h:440,hm:420,wide:1};
 card(s,'새 임상 가운데 중국 회사 비중','단위: %',src,{...b,s:Object.keys(c).map(n=>({n,c:c[n],v:D.cn.v[n]}))});
 const k={'ADC':B,'CAR-T':Y,'이중항체':O,'GLP-1':G,'siRNA·ASO':V};card(s,'약 종류마다 중국 회사 비중, 최근 1년','단위: %',src,{...b,x:D.cnk.x,s:Object.keys(k).map(n=>({n,c:k[n],v:D.cnk.v[n]}))});
 }

/* AI 의료기기: FDA 허가 건수, 쓰임새, 만든 회사의 나라, 병원이 실제로 쓰는 양 */
function medT(p){const A=D.aidev,src='미국 식품의약국 openFDA';let s=sec(p,'AI 의료기기');
 duo(s,'FDA가 허가한 AI 의료기기','건',src,'md',A.v['전체'],yoy(A.v['전체'],4).map((e,i)=>A.v['전체'][i-4]>=10?e:null),{x:A.x,u:'건',f:int});
 if(D.aishr){const H=D.aishr;card(s,'새로 허가받은 의료기기에서 AI가 차지하는 비중','단위: %',src,{x:H.x,def:20,defm:11,f:one,h:420,hm:400,s:[{n:'영상 소프트웨어',c:B,v:H.v['새 영상 소프트웨어 가운데 AI']},{n:'의료기기 전체',c:O,v:H.v['새 의료기기 전체 가운데 AI']}]});
  }
 const o={def:16,defm:9,x:A.x.slice(3),u:'건',f:int,h:460,hm:440},S=(v,c)=>Object.keys(c).filter(n=>v[n]).map(n=>({n,c:c[n],v:sum1(v[n]).slice(3)}));
 card(s,'쓰임새별 AI 의료기기 허가, 최근 1년','단위: 건',src,{...o,s:S(A.v,{'영상 분석·측정':B,'급한 환자 알림':P,'암·골절 찾기':O,'방사선 치료 계획':G,'영상 밖(심장 신호·내시경·눈 등)':Y}).map(e=>({...e,n:e.n.replace(/\(.*/,'')}))});
 card(s,'나라별 AI 의료기기 허가, 최근 1년','단위: 건',src,{...o,s:S(D.aictry.v,{'미국':B,'유럽':G,'이스라엘':V,'한국':Y,'중국':O})});
 if(D.ainew){}
 if(D.medco){s=sec(p,'AI로 진단하는 회사');const E_=D.medco,sh=n=>n.split(' (')[0].replace(' 부문',''),A_={x:E_.x,v:Object.fromEntries(Object.entries(E_.v).map(([n,v])=>[sh(n),v]))};
  pair(s,'AI로 진단하는 회사 매출','mil USD','미국 증권거래위원회 공시','mc',A_,[['아이리듬',O],['하트플로',B],['세리벨',G],['래드넷 AI',V]],{f:one,y:{floor:-20}});
  }
 if(D.kmed){s=sec(p,'국내 AI 의료 회사');pair(s,'국내 AI 의료 회사 매출','억원','금융감독원 공시','km',D.kmed,[['루닛',B],['씨어스',O],['뷰노',G],['쓰리빌리언',V],['코어라인',Y]],{f:one,y:{floor:-60,ceil:300}});
  }
 if(D.cases){s=sec(p,'병원이 AI에 맡긴 분석');const F=D.cases,N=Object.keys(F.v),c=n=>n.split(' (')[0],A_={x:F.x,v:Object.fromEntries(N.map(n=>[c(n),F.v[n].map(e=>e==null?null:e/1e4)]))};pair(s,'하트플로·소피아 제네틱스가 맡은 AI 분석','만 건','미국 증권거래위원회 공시','ff',A_,[['하트플로',B],['소피아 제네틱스',G]],{f:one});
  }
 if(D.pdx){s=sec(p,'검사마다 AI를 연구하는 정도');card(s,'검사별 논문에서 AI를 말한 비율','단위: %',PM,{x:D.pdx.x,def:20,defm:11,...PC,h:460,hm:440,s:pick(D.pdx,{'당뇨 망막 사진':O,'가슴 엑스레이':B,'유방 촬영':P,'심전도':G,'병리 사진':V,'대장내시경':Y})});
  }
 if(D.robops){s=sec(p,'수술 로봇');const v=D.robops.v['다빈치 로봇 수술'].map(e=>e/1e4),g=D.robot?.v['로봇 수술 건수 YoY'];
  duo(s,'다빈치 로봇으로 한 수술','만 건','미국 증권거래위원회 공시','rb',v,D.robops.x.map((q,i)=>g?.[D.robot.x.indexOf(q)]??yoy(v,4)[i]),{x:D.robops.x,u:'만 건',f:int});
  if(D.robot)card(s,'병원에 깔린 다빈치 로봇','단위: 대','미국 증권거래위원회 공시',{x:D.robot.x,def:20,defm:11,u:'대',f:int,h:400,hm:360,names:false,s:[{n:'깔린 로봇',c:B,v:D.robot.v['깔려 있는 로봇']}]});
  }
 }

/* 약별 매출: 비만약, 잘 팔리는 약, 특허가 끝난 약, 한 약에 기대는 정도 */
function drugT(p){const A=D.drug,x=A.x,src='회사 분기 보고서',b=v=>v.map(e=>e==null?null:e/1e3),o={def:16,defm:10,x,h:460,hm:430},two=(s,t,g,c,q={})=>{const N=Object.keys(c).filter(n=>A.v[n]),nm=n=>q.nm?.[n]||n;
  card(s,t+' 매출','단위: bil USD',src,{...o,grp:g,u:' bil USD',s:N.map(n=>({n:nm(n),c:c[n],v:b(A.v[n])})),...q.all,...q.v});card(s,t+' 매출 YoY','단위: %',src,{...o,grp:g,...PC,s:N.map(n=>({n:nm(n),c:c[n],v:yoy(A.v[n],4).map((e,i)=>A.v[n][i-4]>=(q.min||0)?e:null)})),...q.all,...q.y})};
 const L_='마운자로·젭바운드',N_='오젬픽·위고비';
 let s=sec(p,'비만·당뇨 약');two(s,'비만·당뇨 약','gl',{[L_]:B,[N_]:O},{min:300,nm:{[N_]:'오젬픽·위고비·리벨서스'}});
 if(D.glp){const G_=D.glp,c={'마운자로':B,'젭바운드':T,'오젬픽':O,'위고비':Y};pair(s,'이름별 비만·당뇨 약 매출','bil USD',src,'gn2',G_,Object.entries(c),{f:one,min:.8});
  }
 if(D.lly){const L=D.lly;card(s,'일라이릴리 매출을 움직인 판매량과 약값','단위: %p','일라이릴리 실적 발표문',{x:L.x,def:20,defm:11,f:int,u:'%p',h:440,hm:420,s:pick(L,{'판매량':G,'약값':P})});
  }
 if(D.oral){s=sec(p,'먹는 비만약');card(s,'먹는 비만·당뇨 약 매출','단위: mil USD',src,{x:D.oral.x,def:28,defm:12,u:' mil USD',f:int,wide:1,h:460,hm:400,s:pick(D.oral,{'리벨서스':G,'위고비 알약':Y,'파운다요':B})});
  }
 s=sec(p,'비만약 말고 많이 팔리는 약');two(s,'비만약 말고 많이 팔리는 약','tp',{'키트루다':B,'듀피젠트':G,'스카이리치':O,'엘리퀴스':Y,'다잘렉스':V,'빅타비':P});
 s=sec(p,'특허가 끝난 약');const OFF=[['휴미라',B,'1Q23'],['레블리미드',V,'1Q22'],['스텔라라',O,'1Q25'],['프롤리아',G,'3Q25']].filter(e=>A.v[e[0]]),cl_=OFF.map(([n,c,q])=>{const i=x.indexOf(q),m=sum4(A.v[n].slice(0,i))/4;return{n,c,m:m*4/1e3,z:sum4(A.v[n])/1e3,v:[100,...A.v[n].slice(i).map(e=>e==null?null:e/m*100)]}}),$b=n=>{const e=cl_.find(e=>e.n==n);return e?[`직전 1년 매출 ${sm(e.m)} bil USD, 최근 1년 ${sm(e.z)} bil USD`]:[]},nx=Math.max(...cl_.map(e=>e.v.length));
 card(s,'미국에 복제품이 나온 뒤 남은 매출','단위: 직전 1년 평균=100',src,{x:Array.from({length:nx},(_,i)=>i?i%4?String(i):i/4+'년':'직전'),def:nx,defm:nx,all:1,f:int,zero:1,h:440,hm:420,s:cl_.map(e=>({...e,v:Array.from({length:nx},(_,i)=>e.v[i]??null)}))});
 if(D.price){s=sec(p,'미국 약값');const P_=D.price,y1=n=>{const y=yoy(P_.v[n],12);return Object.assign(y.slice(12),{raw:y.raw,k:12,d:12})},v=y1('처방약 출고가'),g=y1('전체 물가'),a=v.slice(0,3).reduce((a,b)=>a+b,0)/3;card(s,'처방약 출고가와 전체 물가 YoY','단위: %','미국 노동통계국, 세인트루이스 연방준비은행(FRED)',{x:mth(P_.x.slice(12)),...MO(P_.x,6,4),def:999,f:v=>one(Math.round(v*10)/10),h:440,hm:420,s:[{n:'처방약 출고가',c:B,v},{n:'전체 물가',c:O,v:g}]});
  }
 if(D.mod){s=sec(p,'새 기술로 만든 약');pair(s,'새 기술로 만든 약 매출','bil USD',src,'md2',{x:D.mod.x,v:Object.fromEntries(Object.entries(D.mod.v).map(([n,v])=>[n,v.map(e=>e<.02?null:e)]))},[['ADC',B],['CAR-T',O],['이중항체',G],['RNA 간섭',Y],['유전자가위',P]],{f:one,min:.05});
  }
 if(D.vac){s=sec(p,'백신');pair(s,'백신 매출','bil USD',src,'vc2',D.vac,[['가다실',B],['프리베나',O],['홍역·수두 백신',G]],{f:one});
  }
 if(D.lean){s=sec(p,'한 약에 기대는 정도');const Z=D.lean,c={'머크':B,'일라이릴리':O,'노보노디스크':G,'길리어드':V,'버텍스':Y,'사노피':P};
  card(s,'회사 매출에서 대표 약이 차지하는 비중','단위: %',src,{...o,x:Z.x,...PC,s:Object.keys(c).map(n=>({n,c:c[n],v:Z.v[n]}))});
  }
 }

/* 미국 의약품 수입과 관세 */
function impT(p){const A=D.imp,I_=D.impc,src='미국 통계청 통관 자료',o={def:16,defm:10,u:' bil USD',h:440,hm:420},cs=(V,c)=>Object.keys(c).map(n=>({n,c:c[n],v:V[n]}));let s=sec(p,'미국 의약품 수입');
 const e1=[[A.x.indexOf('2026-07'),'100% 관세 시작']];duo(s,'미국 의약품 수입','bil USD',src,'im',A.v['전체'],yoy(A.v['전체'],12),{x:mth(A.x),def:36,defm:20,cap:36,lastq:1,ev:e1,y:{def:36,defm:20,cap:36,lastq:1,ceil:100,floor:-60}});
 const c={'항체·백신 등 바이오의약품':[B,'바이오의약품'],'알약·주사제':[O,'알약·주사제'],'비만약 등 호르몬 원료':[G,'비만약 등 호르몬 원료'],'그 밖의 원료':[V,'그 밖의 원료']};
 card(s,'종류별 의약품 수입','단위: bil USD',src,{...o,x:mth(A.x),def:24,defm:14,cap:36,lastq:1,s:Object.keys(c).map(n=>({n:c[n][1],c:c[n][0],v:A.v[n]}))});
 card(s,'비만약 등 호르몬 원료 수입 무게','단위: 톤',src,{...o,u:'톤',x:D.imph.x,s:cs(D.imph.v,{'아일랜드':B,'중국':O})});
 s=sec(p,'나라별 의약품 수입');pair(s,'아시아에서 들여온 의약품','bil USD',src,'ia',I_,[['한국',Y],['인도',O],['중국',P],['일본',V],['싱가포르',G]],{f:one,all:{h:440,hm:420}});
 if(D.impb){card(s,'미국이 들여온 바이오의약품 가운데 한국산','단위: %',src,{...o,x:D.impb.x,f:pct,u:'%',h:400,hm:360,names:false,s:[{n:'한국산',c:Y,v:D.impb.share}]});
  }
 card(s,'유럽에서 들여온 의약품','단위: bil USD',src,{...o,defm:6,x:I_.x,s:cs(I_.v,{'아일랜드':B,'독일':O,'스위스':G,'이탈리아':V})});
 if(D.tar){s=sec(p,'의약품 관세');const T_=D.tar,m=T_.x.map(q=>`${q.slice(2,4)}년 ${+q.slice(5)}월`),i=q=>T_.x.indexOf(q),k={'전체':Y,'한국':O,'일본':V,'유럽':B},q={def:24,defm:12,x:m,grp:'tr',ev:[[i('2026-07'),'100% 관세 시작']]};
  card(s,'미국이 의약품에서 걷은 관세','단위: mil USD',src,{...q,bar:1,u:' mil USD',h:TALL,hm:400,names:false,s:[{n:'걷은 관세',c:B,v:T_.usd}]});
  card(s,'실제 관세율','단위: %',src,{...q,h:TALL,hm:420,u:'%',f:one,s:Object.keys(k).map(n=>({n,c:k[n],v:T_.v[n]}))});
  if(D.inv){card(s,'미국 제약사와 도매상이 쌓아 둔 의약품','단위: bil USD','미국 통계청',{...o,x:D.inv.x,wide:1,s:cs(D.inv.v,{'제약사':B,'도매상':O})});
   }}
 }
/* 제약 공장과 미국 안 생산 */
function fabT(p){const src='미국 통계청',W=D.uspp,F=D.fab,M=D.made;let s=sec(p,'미국 제약 공장');
 if(W){const v=W.v['공장·설비'];duo(s,'미국 제약업 전체의 공장과 설비','bil USD',src,'pp',v,yoy(v,4),{x:W.x});
  }
 if(D.cap){const R=roll(D.cap),N=Object.entries(R.v).sort((a,b)=>b[1].at(-1)-a[1].at(-1)).slice(0,6);card(s,'제약사별 공장·설비 투자, 최근 1년','단위: bil USD','미국 증권거래위원회 공시',{x:R.x,def:16,defm:10,u:' bil USD',f:sm,h:460,hm:440,s:N.map(([n,v],i)=>({n,c:LC[i],v}))});
  }
 if(F){const v=F.v['화학·제약 공장'];duo(s,'화학·제약 공장 건설비','bil USD',src,'fb',v,yoy(v,12),{x:mth(F.x),def:36,defm:18,cap:36,lastq:1,y:{def:36,defm:18,cap:36,lastq:1}});
  }
 if(M){s=sec(p,'미국 안 생산과 수입');card(s,'미국 공장 출하와 수입','단위: bil USD',src,{def:30,defm:16,cap:36,lastq:1,x:mth(M.x),u:' bil USD',h:TALL,hm:420,s:[{n:'미국 공장 출하',c:B,v:M.v['미국 공장 출하']},{n:'수입',c:O,v:M.x.map((q,i)=>{const h=D.imp?.v['비만약 등 호르몬 원료'][D.imp.x.indexOf(q)];return M.v['수입'][i]==null||h==null?null:M.v['수입'][i]-h})}]});
  }
 if(D.out){const v=D.out.v['의약품 생산량'],x=D.out.x;if(!M)s=sec(p,'미국 안 생산과 수입');duo(s,'미국 공장이 만든 의약품의 양','22년=100','미국 연방준비제도, 세인트루이스 연방준비은행(FRED)','ot',v,yoy(v,12),{x:mth(x),...MO(x),u:'',f:int,y:{...MO(x),f:pct}});
  }
 }

/* 새 약 후보: 약마다 붙은 개발 번호로 하나씩 따라간다 */
function candT(p){const src='미국 국립보건원 ClinicalTrials.gov',c={'중국 밖 회사':B,'중국 회사':O},o={def:20,defm:11,h:440,hm:420},N=Object.entries(c),y1=(k,n)=>{const v=sum1(D[k].v[n]);return[v[D[k].x.indexOf(Z0)],v.at(-1)]},R1=k=>({x:D[k].x.slice(3),v:Object.fromEntries([['전체',sum1(D[k].x.map((_,i)=>N.reduce((a,[n])=>a+D[k].v[n][i],0))).slice(3)],...N.map(([n])=>[n,sum1(D[k].v[n]).slice(3)])])});
 let s=sec(p,'사람에게 처음 시험한 새 약');const a=y1('cand','중국 밖 회사');
 pair(s,'사람에게 처음 시험한 새 약, 최근 1년','개',src,'cd',R1('cand'),[['전체',Y],...N],{all:o});
 s=sec(p,'3상까지 간 약');pair(s,'3상에 처음 들어간 약, 최근 1년','개',src,'p3',R1('p3'),N,{all:o});
 card(s,'첫 사람 시험부터 3상까지 걸린 시간','단위: 년',src,{...o,x:D.go3.x,u:'년',f:one,s:pick(D.go3,c)});
 card(s,'3년 안에 2상으로 넘어간 새 약','단위: %',src,{...o,x:D.move.x,...PC,s:pick(D.move,c)});
 }

/* 임상에 걸리는 시간, 참가자, 멈춘 비율과 까닭. 모두 그때까지 1년 동안 끝난 시험으로 센다 */
function longT(p){const src='미국 국립보건원 ClinicalTrials.gov',o={def:20,defm:11,h:440,hm:420},S=(k,c)=>Object.keys(c).map(n=>({n,c:c[n],v:D[k].v[n]}));let s=sec(p,'임상에 걸리는 시간');
 if(D.fih){const v=D.fih.v,z=v['가운데 값'];card(s,'첫 사람 시험부터 FDA 승인까지','단위: 년','ClinicalTrials.gov, 미국 식품의약국',{...o,x:D.fih.x,u:'년',f:one,s:[{n:'한가운데 약',c:B,v:z},{n:'빠른 4분의 1',c:G,v:v['빠른 4분의 1']}]});
  }
 card(s,'임상 시험 기간','단위: 달',src,{...o,x:D.dur.x,u:'달',s:S('dur',{'1상(건강한 사람)':T,'1상(환자)':B,'2상':O,'3상':G})});
 card(s,'암 시험과 다른 병 시험의 기간','단위: 달',src,{...o,x:D.durc.x,u:'달',s:S('durc',{'2상 암':O,'2상 그 밖의 병':Y,'3상 암':G,'3상 그 밖의 병':B}).map(e=>({...e,n:e.n.replace('그 밖의 병','다른 병')}))});
 card(s,'시험 하나의 참가자 수','단위: 명',src,{...o,x:D.size.x,u:'명',f:int,wide:1,s:S('size',{'2상':O,'3상':G})});
 if(D.pace){card(s,'시험 하나가 한 달에 모은 참가자','단위: 명',src,{...o,x:D.pace.x,u:'명',f:one,s:S('pace',{'2상':O,'3상':G})});
  }
 s=sec(p,'중간에 멈춘 임상');card(s,'끝까지 못 간 임상의 비율','단위: %',src,{...o,x:D.stop.x,...PC,s:S('stop',{'1상':B,'2상':O,'3상':G})});
 card(s,'멈춘 까닭','단위: %',src,{...o,x:D.why.x,...PC,s:S('why',{'회사 사정':P,'효과 부족':O,'환자 모집':B,'안전성':Y})});
 }

/* 연구개발비: 미국 제약사 합과 매출 대비 비율 */
function rndT(p){const A=D.rnd,v=A.v['연구개발비 합'],src='미국 증권거래위원회 공시',o={def:20,defm:11,h:440,hm:420},T_=D.buy?Object.keys(D.buy.v):[];let s;
 if(D.use){s=sec(p,'제약사가 번 돈을 쓰는 곳');card(s,`큰 제약사 ${T_.length}곳이 쓴 돈, 최근 1년`,'단위: bil USD',src,{...o,x:D.use.x,u:' bil USD',f:int,s:pick(D.use,{'연구개발':B,'회사·신약 후보 인수':O,'배당':G,'공장·설비':Y,'자사주':V})});
  if(D.rd){const R=roll(D.rd),N=Object.entries(R.v).sort((a,b)=>b[1].at(-1)-a[1].at(-1)).slice(0,6);card(s,'제약사별 연구개발비, 최근 1년','단위: bil USD',src,{...o,x:R.x,def:16,defm:10,u:' bil USD',f:sm,h:460,hm:440,s:N.map(([n,v],i)=>({n,c:LC[i],v}))});}
  s=sec(p,'회사를 사 온 돈');const R=roll(D.buy),N=Object.entries(R.v).sort((a,b)=>b[1].at(-1)-a[1].at(-1)).slice(0,5);card(s,'제약사별 회사·신약 후보 인수, 최근 1년','단위: bil USD',src,{...o,x:R.x,def:16,defm:10,u:' bil USD',f:Object.assign(e=>e<2?'':sm(e),{tip:sm.tip}),h:460,hm:440,s:N.map(([n,v],i)=>({n,c:LC[i],v}))});
  }
 s=sec(p,'제약사 연구개발비');if(D.rdall){const t=D.rdall.x.map((_,i)=>Object.values(D.rdall.v).reduce((a,v)=>a+v[i],0));duo(s,'미국 상장 제약·바이오 회사 연구개발비','bil USD',src,'rd',t,yoy(t,4),{x:D.rdall.x,f:int});pair(s,'큰 제약사와 나머지 상장사의 연구개발비','bil USD',src,'re',D.rdall,[[`큰 제약사 ${T_.length}곳`,B],['나머지 상장사',O]])}else duo(s,`미국 제약사 ${A.n}곳 연구개발비`,'bil USD',src,'rd',v,yoy(v,4),{x:A.x});
 card(s,`매출 대비 연구개발비, 미국 제약사 ${A.n-1}곳의 한가운데 값`,'단위: %',src,{x:A.x,def:20,defm:11,f:pct,h:380,hm:340,names:false,s:[{n:'매출 대비',c:Y,v:A.s['매출 대비 (가운데 회사)']}]});
 if(D.per){s=sec(p,'신약 하나에 드는 돈');const w=D.per.v['신약 1개당 연구비'];card(s,'승인된 신약 하나에 들어간 연구개발비, 최근 1년','단위: bil USD',src+', 미국 식품의약국',{x:D.per.x,def:20,defm:12,u:' bil USD',f:one,h:420,hm:360,names:false,s:[{n:'신약 하나에 든 돈',c:O,v:w}]});
  const F=rdn();if(F){card(s,'연구개발비 100억 달러로 처음 시험한 새 약, 최근 1년','단위: 개',src+', 미국 국립보건원 ClinicalTrials.gov',{x:F.x,def:40,defm:20,u:'개',f:int,h:420,hm:380,names:false,s:[{n:'새 약',c:G,v:F.v}]});
   }}
 }

/* 연구개발비 100억 달러마다 사람에게 처음 시험한 새 약(중국 밖 회사), 최근 1년 */
const rdn=()=>{if(!D.rdall||!D.cand)return null;const R=D.rdall,t=R.x.map((_,i)=>Object.values(R.v).reduce((a,v)=>a+v[i],0)),c=R.x.map(q=>D.cand.v['중국 밖 회사'][D.cand.x.indexOf(q)]),x=R.x.filter((_,i)=>i>2&&c[i]!=null&&t[i]);return{x,v:x.map(q=>{const i=R.x.indexOf(q);return 10*sum4(c.slice(i-3,i+1))/sum4(t.slice(i-3,i+1))})}};

/* 임상 대행사가 새로 딴 일감, 항체 약 공장이 사는 물건 (index.html 의 cl, tool 이 부른다) */
function croX(s,src){if(!D.cro)return;card(s,'새로 딴 일감 ÷ 매출','단위: 배',src,{x:D.cro.x,def:20,defm:11,u:'배',f:v=>v.toFixed(2),h:420,hm:400,s:pick(D.cro,{'아이큐비아':B,'메드페이스':G,'포트리아':V})});
 }
/* 미국 정부가 새로 연구비를 준 과제 */
function nihX(p){if(!D.nih)return;const N=D.nih,v=N.v['새 연구 과제'].map(e=>e/1e4),s=sec(p,'미국 정부 연구 과제');duo(s,'새로 연구비를 준 과제, 최근 1년','만 건','미국 국립보건원','nh',v,yoy(v,4),{x:N.x,def:24,defm:12,y:{def:24,defm:12,f:pct}});
 }
function makeX(p,src){if(!D.make)return;const s=sec(p,'항체 약 공장이 사는 물건');pair(s,'다나허가 항체 약 공장에 판 물건','mil USD',src,'mk',D.make,[['소모품',B],['장비',O]]);
 }

/* 달 자료. 차트에는 달마다 넣고(넓게 보면 차트가 분기 평균으로 묶는다), 글과 표에는 석 달이 다 찬 분기 평균(qavg)이나 가장 새 달들의 평균(now3)을 쓴다 */
const qavg=(x,v)=>{const q=[...new Set(x.map(qm))].filter(q=>x.filter(m=>qm(m)==q).length==3);return{x:q,v:q.map(k=>{const w=v.filter((e,i)=>e!=null&&qm(x[i])==k);return w.length?w.reduce((a,b)=>a+b,0)/w.length:null})}};
const now3=(x,v)=>{const I_=x.map((_,i)=>i).filter(i=>qm(x[i])==qm(x.at(-1))&&v[i]!=null),n=I_.length,s=(k,l=I_.filter(i=>v[i-12]!=null))=>l.reduce((a,i)=>a+v[i-k],0),m=i=>+x[i].slice(5);return{t:n==3?qm(x.at(-1)):`${x.at(-1).slice(2,4)}년 ${n>1?m(I_[0])+'~':''}${m(I_.at(-1))}월`,v:s(0,I_)/n,y:(s(0)/s(12)-1)*100}};
const at3=(x,v,q=Z0)=>{const A=qavg(x,v);return A.v[A.x.indexOf(q)]},MO=(x,y=6,m=3)=>{const k=(+x.at(-1).slice(5)-1)%3+1;return{def:12*y-3+k,defm:12*m-3+k,cap:36,lastq:1}};
/* 바이오가 AI 를 실제로 얼마나 쓰나: 단계별 논문, 회사, 실적 발표, 채용 */
const qm=m=>`${Math.ceil(m.slice(5)/3)}Q${m.slice(2,4)}`,mth=x=>x.map(q=>`${q.slice(2,4)}년 ${+q.slice(5)}월`),pick=(A,c)=>Object.keys(c).filter(n=>A.v[n]).map(n=>({n,c:c[n],v:A.v[n]})),PM='미국 국립보건원 펍메드',GY='#c9d1d9';
function useT(p){let s;
 if(D.pstep){s=sec(p,'신약 단계마다 AI를 쓰는 정도');card(s,'단계별 논문에서 AI를 말한 비율','단위: %',PM,{x:D.pstep.x,def:20,defm:11,f:one,h:480,hm:460,s:pick(D.pstep,{'단백질 구조':B,'약 설계':T,'병 원인 찾기':Y,'약 생산':V,'독성·동물시험':G,'임상시험':O})});
  }
 if(D.pwork){const W=D.pwork;s=sec(p,'연구실 일마다 AI를 쓰는 정도');card(s,'연구실 일마다 논문에서 AI를 말한 비율, 최근 1년','단위: %',PM,{x:W.x,def:20,defm:11,f:one,h:480,hm:460,s:pick(W,{'새 단백질 설계':B,'항체 설계':T,'후보 물질 고르기':Y,'기존 약 새 쓰임새 찾기':O,'단일세포 분석':V,'유전자가위':G})});
  }
 if(D.nih){const N=D.nih,v=N.v['AI를 쓰는 과제'];s=sec(p,'정부 연구비를 받은 AI 연구');card(s,'새 연구 과제 가운데 AI를 쓰는 과제, 최근 1년','단위: %','미국 국립보건원',{x:N.x,def:20,defm:11,f:one,h:400,hm:360,names:false,s:[{n:'AI를 쓰는 과제',c:B,v}]});
  }
 if(D.aitr){s=sec(p,'AI를 쓰는 임상시험');pair(s,'새로 등록된 AI 임상시험','건','미국 국립보건원 ClinicalTrials.gov','ar',D.aitr,[['해 보는 시험',B],['지켜보는 연구',O]],{min:20});
  }
 if(D.aiuse){s=sec(p,'AI를 쓰는 회사');const A=D.aiuse;card(s,'지난 2주 동안 AI를 쓴 회사 비율','단위: %','미국 통계청 기업 조사',{x:mth(A.x),def:A.x.length-A.cut,defm:A.x.length-A.cut,all:1,cut:A.cut,lastq:1,...PC,h:460,hm:440,s:pick(A,{'연구·전문 서비스':B,'제약·화학 제조':Y,'의료':P,'전체 기업':GY}).map(e=>e.n=='제약·화학 제조'?{...e,n:'화학 제조(제약 포함)'}:e)});
  }
 if(D.talk){s=sec(p,'회사가 말한 AI');card(s,'실적 발표문에서 AI를 사업으로 말한 회사','단위: %','미국 증권거래위원회 공시',{x:D.talk.x,def:20,defm:11,...PC,h:440,hm:420,s:pick(D.talk,{'의료기기·진단·장비':P,'병원·보험·서비스':T,'제약·바이오':Y})});
  }
 if(D.tenk){const K=D.tenk;if(!D.talk)s=sec(p,'회사가 말한 AI');card(s,'연간 보고서에 AI를 적은 제약·바이오 회사, 최근 1년','단위: %','미국 증권거래위원회 공시',{x:K.x,def:20,defm:11,...PC,h:440,hm:400,s:pick(K,{'AI를 적은 회사':B,'우리 AI라고 적은 회사':Y})});
  }
 if(D.hire){s=sec(p,'미국 채용과 일자리');const H=D.hire;
  card(s,'미국 직종별 채용 공고','단위: 20년 2월=100','인디드 채용연구소',{x:mth(H.x),...MO(H.x,5),f:int,h:460,hm:440,ev:[[H.x.indexOf('2022-11'),'챗GPT 공개']],s:pick(H,{'의사':G,'의료기사':V,'과학 연구직':O,'소프트웨어 개발':B,'의료 사무':P})});
  }
 if(D.work){const W=D.work,t=W.x.map((_,i)=>Object.values(W.v).reduce((a,v)=>a==null||v[i]==null?null:a+v[i],0)),k=e=>`${Math.floor(Math.round(e)/10)}만 ${Math.round(e)%10?Math.round(e)%10+'천 ':''}명`,w=(n,e)=>{const a=at3(W.x,W.v[n]),b=now3(W.x,W.v[n]);return`${e} ${Z0} ${k(a)}에서 ${b.t} ${k(b.v)}으로 ${b.v>a*1.01?'늘어남':b.v<a*.99?'줄어듦':'거의 그대로'}`};if(!D.hire)s=sec(p,'미국 채용과 일자리');
  duo(s,'미국 6개 주 연구개발 회사 일자리','만 명','미국 노동통계국, 세인트루이스 연방준비은행(FRED)','wk',t.map(e=>e==null?null:e/10),yoy(t,12),{x:mth(W.x),...MO(W.x),f:v=>v.toFixed(1),y:{...MO(W.x),f:v=>one(Math.round(v*10)/10)}});
  }
 }

/* 연구실이 쓰는 AI: 도구, 논문 도우미, AI 손을 거친 논문, 새로 올라온 프로그램, 제약사 */
function labaiT(p){let s;const PC='미국 국립보건원 펍메드 센트럴';
 if(D.ptool){s=sec(p,'연구실이 쓰는 AI 도구');card(s,'AI 도구 이름이 본문에 나온 논문','단위: 편',PC,{x:D.ptool.x,def:18,defm:10,u:'편',f:int,h:460,hm:440,s:pick(D.ptool,{'엔엔유넷':B,'셀포즈':O,'딥랩컷':G,'볼츠·차이':Y,'알에프디퓨전·프로틴MPNN':P,'토털세그멘테이터':V}).map(e=>({...e,v:e.v.map(n=>n<20?null:n)}))});
  }
 if(D.phelp){s=sec(p,'논문 쓸 때 도움받은 AI');const H=D.phelp,k=Math.max(0,H.x.indexOf('4Q24')),h=(t,c,o)=>card(s,t,'단위: 편',PC,{grp:'hp',x:H.x.slice(k),def:12,defm:9,u:'편',f:int,s:pick(H,c).map(e=>({...e,v:e.v.slice(k).map(n=>n<30?null:n)})),...o});
  h('챗GPT 도움을 밝힌 논문',{'챗GPT':G},{h:340,hm:300,names:false});h('다른 AI 도움을 밝힌 논문',{'클로드':O,'제미나이':B,'딥시크':V,'코파일럿':T,'퍼플렉시티':P},{h:440,hm:420});
  }
 if(D.writec){s=sec(p,'AI 손을 거친 논문');card(s,'AI로 다듬은 것으로 보이는 논문, 추정','단위: %',PM,{x:D.writec.x,def:14,defm:11,...PC,h:460,hm:440,s:pick(D.writec,{'한국':Y,'중국':O,'일본':P,'미국':B,'전체':GY})});
  }
 if(D.repo){s=sec(p,'새로 올라온 바이오 프로그램');pair(s,'깃허브에 새로 올라온 바이오 프로그램','개','깃허브','gh',D.repo,[['유전자 자료 분석',B],['의료 영상',O],['신약 발굴',Y]],{min:20});
  }
 if(D.pfirm){s=sec(p,'제약사별 AI 논문');card(s,'제약사 논문에서 AI를 말한 비율, 최근 1년','단위: %',PM,{x:D.pfirm.x,def:18,defm:10,f:one,h:460,hm:440,s:pick(D.pfirm,{'로슈':B,'아스트라제네카':O,'화이자':V,'일라이릴리':P,'대형 제약사 16곳':Y,'전체 논문':GY})});
  }
 }

/* 연구실에서 나오는 자료: 유전자 해독, 세포 하나씩 재기, 단백질 구조 */
function labT(p){const G_='미국 국립보건원',o={def:16,defm:10,h:440,hm:420};let s=sec(p,'유전자 해독');
 if(D.psra){const v=D.psra.v['유전자 해독 자료'].map(e=>e/1e4);duo(s,'새로 공개된 유전자 해독 자료','만 건',G_,'sr',v,yoy(v,4),{x:D.psra.x,u:'만 건',f:int});
  }
 if(D.pseq){card(s,'일루미나를 뒤쫓는 유전자 해독 장비의 비중','단위: %',G_,{...o,x:D.pseq.x,f:one,s:pick(D.pseq,{'MGI':O,'옥스퍼드 나노포어':G,'엘리먼트':B,'팩바이오':V})});
  }
 if(D.pgeo){s=sec(p,'세포 실험');pair(s,'새로 공개된 유전자 실험','건',G_,'ge',D.pgeo,[['단일세포',B],['공간전사체',O],['마이크로어레이',V]],{min:30});
  }
 if(D.ppdb){s=sec(p,'단백질 구조');pair(s,'실험으로 밝힌 단백질 구조, 최근 1년','건',G_,'pd',roll(D.ppdb),[['엑스선',B],['초저온 전자현미경',O]]);
  }
 }

/* 동물시험을 대신하는 방법 */
function altT(p){const s=sec(p,'동물시험을 대신하는 방법'),A=D.palt;pair(s,'시험 방법별 논문','편',PM,'al',A,[['컴퓨터 시험',B],['오가노이드',O],['동물 모델',G],['장기칩',V]],{min:20});
 if(D.pmice){const v=D.pmice.v['쥐를 쓴 논문'];card(s,'전체 논문 가운데 쥐를 쓴 논문','단위: %',PM,{x:D.pmice.x,def:20,defm:12,f:one,zero:1,h:380,hm:340,names:false,s:[{n:'쥐를 쓴 논문',c:G,v}]});
  }
 }

/* FDA 승인 탭 아래쪽: 어떤 약을 승인하나, 바이오시밀러, 승인을 미룬 까닭 */
function fdaMore(p){const src='미국 식품의약국 openFDA';let s;
 if(D.mix){s=sec(p,'어떤 약을 승인하나');card(s,'신약 가운데 비중, 최근 1년','단위: %',src,{x:D.mix.x,def:20,defm:12,...PC,h:420,hm:400,s:pick(D.mix,{'희귀질환 약':B,'우선심사 약':O})});
  }
 if(D.crl){s=sec(p,'승인을 미룬 까닭');card(s,'FDA가 보낸 보류 편지','단위: 건',src,{x:D.crl.x,def:20,defm:12,u:'건',f:int,h:420,hm:400,s:pick(D.crl,{'공장·품질':V,'임상 자료':O})});
  }
 if(D.bios){s=sec(p,D.anda?'바이오시밀러와 복제약':'바이오시밀러');const v=sum1(D.bios.v['바이오시밀러']).slice(3),x=D.bios.x.slice(3);card(s,'바이오시밀러 승인, 최근 1년','단위: 건',src,{x,def:32,defm:14,all:1,bar:1,u:'건',f:int,h:380,hm:320,names:false,s:[{n:'승인',c:G,v}]});
  }
 if(D.anda){const v=sum1(D.anda.v['복제약']);duo(s,'복제약 승인, 최근 1년','건',src,'an',v.slice(3),yoy(v,4).slice(3),{x:D.anda.x.slice(3),def:32,defm:14,u:'건',f:int,c:T});}}
/* 논문 탭 아래쪽: 생성형 AI, AI 에이전트, 나라별 */
function aiMore(p){let s;
 if(D.pgen){s=sec(p,'생성형 AI 논문');const v=D.pgen.v['생성형 AI'],i=D.pgen.x.indexOf('1Q23');duo(s,'생성형 AI를 말한 의학 논문','편',PM,'gn',v.slice(i),yoy(v,4).map((e,k)=>v[k-4]>=300?e:null).slice(i),{x:D.pgen.x.slice(i),u:'편',f:int});
  }
 if(D.pagent){card(s,'새 AI 기술을 말한 논문','단위: 편',PM,{x:D.pagent.x,def:14,defm:10,u:'편',f:int,h:460,hm:440,s:pick(D.pagent,{'파운데이션 모델':B,'디지털 트윈':V,'AI 에이전트':Y,'단백질 언어모델':T,'자율 실험실':O,'가상세포':P}).map(e=>({...e,v:e.v.map(n=>n<10?null:n)}))});
  }
 if(D.pnat){s=sec(p,'나라별 AI 신약 논문');pair(s,'나라별 AI 신약 논문, 최근 1년','편',PM,'pn',roll(D.pnat),[['중국',O],['미국',B],['유럽',G],['인도',V],['한국',Y]]);
  if(D.pland){card(s,'나라별 의학 논문에서 AI를 말한 비율','단위: %',PM,{x:D.pland.x,def:18,defm:11,f:one,h:460,hm:440,s:pick(D.pland,{'한국':Y,'중국':O,'인도':V,'미국':B,'유럽':G,'일본':P})});}}}
/* 신약 연구에서 중국이 차지하는 비중 */
function cnShare(p){if(!D.pcn)return;const s=sec(p,'신약 연구에서 중국의 비중'),c={'중국':O,'미국':B,'유럽':G,'인도':V,'일본':P,'한국':Y},o={def:20,defm:11,...PC,h:440,hm:420};
 card(s,'나라별 신약 연구 논문 비중','단위: %',PM,{...o,x:D.pcn.x,s:pick(D.pcn,c)});
 if(D.pcntop){card(s,'나라별 네이처·사이언스·셀 논문 비중','단위: %',PM,{...o,x:D.pcntop.x,s:pick(D.pcntop,{'미국':B,'유럽':G,'중국':O})})}
 }
/* 1상부터 시작한 지 3년이 지난 AI 신약 가운데 3년 안에 2상으로 넘어간 것: [모두, 넘어간 것, 비율, 보통 새 약의 비율] */
/* AI 신약 회사 탭 아래쪽: 주가, 번 돈과 쓴 돈, 중국 회사 */
function aiMoney(p){let s;const us='미국 증권거래위원회 공시';
 if(D.aistk){const A=D.aistk,a=A.v['AI 신약 회사'],b=A.v['중소 바이오'],C=Object.entries(A.c).sort((u,v)=>v[1]-u[1]);s=sec(p,'AI 신약 회사 주가');
  card(s,'AI 신약 회사 주가','단위: 21년 12월=100','미국 증권거래위원회 펀드 보고서',{x:A.x,def:20,defm:11,f:int,h:440,hm:420,ev:[[A.x.indexOf('2Q26'),'앱사이·앱셀레라 임상 결과']],s:[{n:`AI 신약 회사 ${C.length}곳`,c:Y,v:a},{n:'중소 바이오',c:B,v:b}]});
  }
 if(D.aibio){const A=D.aibio;s=sec(p,'AI 신약 회사가 번 돈과 쓴 돈');card(s,`AI 신약 회사 ${A.who.length}곳 합계, 최근 1년`,'단위: mil USD',us,{x:A.x,def:20,defm:11,u:' mil USD',f:int,wide:1,h:440,hm:420,s:pick(A,{'매출':G,'연구개발비':B,'영업손실':P})});
  if(D.aird)card(s,'회사별 연구개발비','단위: mil USD',us,{x:D.aird.x,def:16,defm:10,u:' mil USD',f:int,h:460,hm:440,s:pick(D.aird,{'리커전':O,'제너레이트':T,'앱셀레라':G,'슈뢰딩거':B,'아이앰빅':V,'앱사이':P})});
  if(D.aish){const v=D.aish.v['AI 신약회사 몫'],w=D.aish.v['21년까지 상장한 네 곳만'];card(s,'제약·바이오 연구개발비에서 AI 신약 회사가 차지하는 몫','단위: %',us,{x:D.aish.x,def:20,defm:11,u:'%',f:one,zero:1,h:400,hm:360,names:!!w,s:[{n:'AI 신약 회사 모두',c:B,v},...(w?[{n:'21년까지 상장한 네 곳',c:O,v:w}]:[])]});
   }}
 const H=D.f_cnh;if(H?.v['인실리코']){s=sec(p,'중국 AI 신약 회사');const i0=H.x.indexOf('1H22'),cut=o=>Object.fromEntries(Object.entries(o).map(([n,v])=>[n,v.slice(i0)])),A={x:H.x.slice(i0),v:cut(H.v),y:cut(H.y),o:cut(H.o)};
  pair(s,'중국 AI 신약 회사 매출','mil USD','홍콩 거래소 공시','xt',A,[['인실리코',B],['엑스탈파이',O]],{f:one,all:{def:12,defm:9,h:420,hm:380}});
  }
 if(D.kdrug){const R_=roll(D.kdrug),N=['프로티나','신테카바이오','온코크로스'],t=o=>N.reduce((a,n)=>a+(o[n]?.at(-1)||0),0),a=t(R_.v);s=sec(p,'국내 AI 신약 회사');
  card(s,'국내 AI 신약 회사 매출, 최근 1년','단위: 억원','금융감독원 공시',{x:R_.x,def:16,defm:9,u:'억원',f:one,zero:1,h:420,hm:380,s:pick(R_,{'프로티나':B,'신테카바이오':O,'온코크로스':G})});
  }}

/* 투자금: 주가와 펀드, 상장과 증자, 인수, 남은 현금 */
function stockT(p){const src='미국 증권거래위원회 펀드 보고서',A=D.fund,N={'중소 바이오':Y,'큰 바이오':B,'제약사':O,'미국 500대 기업':GY},g=(n,k)=>{const v=A.v[n];return Math.round((v.at(-1)/v.at(-1-k)-1)*100)};let s=sec(p,'바이오 주가');
 card(s,'바이오 주가와 미국 주식','단위: 2019년 6월=100',src,{x:A.x,def:20,defm:11,f:int,h:440,hm:440,s:pick(A,N)});
 s=sec(p,'바이오 펀드에 들어온 돈');card(s,'바이오 펀드에 들어온 돈에서 나간 돈을 뺀 값','단위: mil USD',src,{x:D.flow.x,def:20,defm:11,all:1,bar:1,f:int,h:420,hm:380,s:[{n:'새로 들어온 돈',c:G,v:D.flow.v['새로 들어온 돈']}]});
 }
function ipoT(p){const src='미국 증권거래위원회 공시',x=D.ipov.x,A=D.ipov.v,N=x.map((_,i)=>Object.values(D.ipon.v).reduce((a,v)=>a+v[i],0));let s=sec(p,'바이오 상장과 증자');
 pair(s,'미국 증시에서 바이오가 모은 돈, 최근 1년','bil USD',src,'ip',roll({x,v:{...A,'전체':x.map((_,i)=>Object.values(A).reduce((a,v)=>a+v[i],0))}}),[['전체',Y],['상장사 증자',B],['새로 상장',O]],{f:sm,min:1});
 card(s,'새로 상장한 바이오 회사','단위: 곳',src,{grp:'ip2',x,def:40,defm:14,all:1,bar:1,u:'곳',f:int,h:340,hm:290,s:[{n:'회사 수',c:O,v:N}]});
 }
function maT(p){const src='미국 증권거래위원회 공시',x=D.mav.x.slice(3),v=sum1(D.mav.v['인수 금액']).slice(3),n=sum1(D.man.v['10억 달러 넘는 인수']).slice(3),s=sec(p,'바이오 회사 인수');
 duo(s,'상장 바이오를 사들인 금액, 최근 1년','bil USD',src,'ma',v,yoy(v,4),{x});
 card(s,'10억 달러 넘는 인수, 최근 1년','단위: 건',src,{grp:'ma',x,def:40,defm:14,all:1,bar:1,u:'건',f:int,h:340,hm:290,s:[{n:'건수',c:O,v:n}]});
 }
function runT(p){const src='미국 증권거래위원회 공시',o={def:20,defm:12},m=D.runm.v['버틸 수 있는 달'];let s=sec(p,'적자 바이오가 버틸 수 있는 시간');
 card(s,'가진 돈으로 버틸 수 있는 시간','단위: 달',src,{...o,x:D.runm.x,u:'달',f:int,h:420,hm:360,names:false,s:[{n:'버틸 수 있는 달',c:Y,v:m}]});
 if(D.runs)card(s,'남은 돈이 넉넉한 회사와 모자란 회사','단위: %',src,{...o,x:D.runs.x,...PC,h:440,hm:420,s:pick(D.runs,{'1년치가 안 남은 회사':P,'2년치 넘게 남은 회사':G})});
 if(D.lay){const v=Object.values(D.lay.v)[0];s=sec(p,'구조조정을 알린 바이오 회사');card(s,'구조조정을 알린 바이오 회사','단위: 곳',src,{x:D.lay.x,def:40,defm:14,all:1,bar:1,u:'곳',f:int,h:360,hm:300,s:[{n:'회사 수',c:P,v}]});
  s=sec(p,'중소 바이오가 가진 돈')}
 if(D.runt){const v=Object.values(D.runt.v)[0];duo(s,'중소 바이오가 가진 현금과 채권','bil USD',src,'rt',v,yoy(v,4),{x:D.runt.x});}
 if(D.runn){s=sec(p,'상장 바이오 회사 수');card(s,'미국에 상장한 제약·바이오 회사','단위: 곳',src,{...o,x:D.runn.x,def:35,u:'곳',f:int,h:420,hm:360,names:false,s:[{n:'회사 수',c:B,v:Object.values(D.runn.v)[0]}]});
  }
 }

/* 무료 열쇠로 받는 자료(keyed.json, keyed.py 가 매일 갱신)의 화면. 자료가 있는 칸만 나타난다. 차트 부품은 index.html 것을 그대로 쓴다 */
let DK=null;
const kS=(v,c,f=a=>a,ns=Object.keys(c).filter(n=>v[n]))=>ns.filter(n=>v[n]).map(n=>({n:c[n].n||n,c:c[n].c||c[n],v:f(v[n])}));
const kTok=v=>v>=9.95?String(Math.round(v)):v>=.0995?v.toFixed(1):v.toFixed(2);
const kPlot={
aiu(p){const o=DK.openrouter,r=DK.radar,ps=[B,O,G,V,P,T,K,Y,'#9FB4C7'];
 if(o){const s='오픈라우터',x=o.x.map(mon),n=x.length-1,ld=new Date(+o.x[n].slice(0,4),+o.x[n].slice(5),0).getDate(),part=+o.part.slice(8)<ld?n:-1,w={grp:'or',def:24,x,all:1},c={'앤트로픽':O,'오픈AI':B,'구글':G,'딥시크':P,'xAI':V,'알리바바':'#D8B4FE','문샷':K,'지푸':Y,'메타':T,'텐센트':'#7F9BFF','엔비디아':'#B7D36B','미니맥스':'#9FB4C7','샤오미':'#C98F8F'},sh=v=>v.map((a,i)=>a==null?null:a/o.tot[i]*100),
  top=Object.keys(o.v).filter(k=>c[k]).sort((a,b)=>(o.v[b].at(-1)||0)-(o.v[a].at(-1)||0)).slice(0,8),cc=Object.fromEntries(top.map(k=>[k,c[k]]));
  card(p,'AI 모델 일평균 토큰 사용량','단위: 조 개',s,{...w,bar:1,part,u:'조 개',f:kTok,h:380,hm:320,s:[{n:'토큰 사용량',c:B,v:o.tot}]});
  /* 1년 새 수십 배로 는 동안에는 % 가 뜻이 없어 숨긴다 */
  if(Math.abs(yoy(o.tot,12).at(-1))<=300)card(p,'AI 모델 일평균 토큰 사용량 YoY','단위: %',s,{...w,f:pct,h:300,hm:260,names:false,s:[{n:'YoY',c:B,v:yoy(o.tot,12)}]});
  note(p,'AI 모델이 하루에 읽고 쓴 글자 조각(토큰)의 수','여러 회사 AI 모델을 한 곳에서 골라 쓰게 해 주는 오픈라우터의 공식 자료','AI를 실제로 얼마나 쓰는지. 개발자가 많이 쓰는 곳이라 챗GPT 앱 같은 직접 이용은 들어 있지 않음');
  card(p,'회사별 토큰 점유율','단위: %',s+', 비중은 자체 계산',{...w,grp:'or2',def:13,f:pct,h:560,hm:560,off:top.slice(5),s:kS(o.v,cc,sh)});
  card(p,'미국 모델과 중국 모델 비중','단위: %',s+', 비중은 자체 계산',{...w,f:pct,h:420,hm:380,s:[{n:'미국 모델',c:B,v:sh(o.us)},{n:'중국 모델',c:P,v:sh(o.cn)}]});
  note(p,'오픈라우터 전체 토큰 가운데 회사별, 나라별 몫','날마다 가장 많이 쓴 모델 50개를 회사별로 더함. 나머지는 전체에만 들어감','개발자가 어느 회사로 옮겨 가는지. 무료로 풀린 모델은 잠깐 크게 튀었다가 빠지기도 함');
  const wk=o.wx.map(t=>{const d=new Date(t+'T00:00:00Z');d.setUTCDate(d.getUTCDate()+6);return String(d.getUTCFullYear()).slice(2)+'.'+String(d.getUTCMonth()+1).padStart(2,'0')+'.'+String(d.getUTCDate()).padStart(2,'0')}),m=Object.keys(o.model);
  card(p,'요즘 많이 쓰는 AI 모델의 일평균 토큰 사용량','단위: 조 개',s,{x:wk,all:1,def:12,defm:9,u:'조 개',f:kTok,h:640,hm:640,off:m.slice(4),s:m.map((n,i)=>({n,c:ps[i],v:o.model[n]}))});
  note(p,'최근 네 주 동안 많이 쓴 모델 여덟 개의 토큰 사용량','오픈라우터 공식 자료. 날짜는 그 주의 마지막 날','새 모델이 나온 뒤 개발자가 얼마나 빨리 갈아타는지')}
 if(r){const s='클라우드플레어 레이더',X=g=>({x:g.x.map(mon),all:1,def:24});
  card(p,'AI 봇이 웹사이트에 접속한 양','단위: 지수, '+mon(r.bots.x[0])+' = 100',s,{...X(r.bots),bar:1,f:int,wide:Math.max(...r.bots.v)>=1e3,h:360,hm:310,s:[{n:'AI 봇 접속량',c:B,v:r.bots.v}]});
  const who=Object.entries(r.who.v).sort((a,b)=>b[1].at(-1)-a[1].at(-1)).filter(([n])=>n!='그 밖').slice(0,7);
  card(p,'어느 회사 AI 봇이 많이 오나','단위: %',s,{...X(r.who),def:13,f:pct,h:560,hm:560,s:who.map(([n,v],i)=>({n,c:ps[i],v}))});
  card(p,'AI 봇이 접속하는 까닭','단위: %',s,{...X(r.why),def:13,f:pct,h:460,hm:440,s:Object.entries(r.why.v).map(([n,v],i)=>({n,c:ps[i],v}))});
  note(p,'AI 회사가 글을 모으거나 답을 찾으려고 보낸 자동 접속의 양과 구성','세계 웹사이트 상당수가 거쳐 가는 클라우드플레어의 집계','학습용이 줄고 검색·이용자 요청이 늘면 AI를 만드는 단계에서 쓰는 단계로 넘어간다는 뜻');
  const rk=Object.entries(r.rank.v).filter(([,v])=>v.at(-1)!=null).sort((a,b)=>a[1].at(-1)-b[1].at(-1)).slice(0,8);
  card(p,'생성형 AI 서비스 접속 순위','단위: 위',s,{...X(r.rank),def:13,f:v=>Math.round(-v)+'위',tick:v=>v<0&&v%1==0?-v:'',h:560,hm:560,s:rk.map(([n,v],i)=>({n,c:ps[i],v:v.map(a=>a==null?null:-a)}))});
  note(p,'챗GPT 같은 AI 서비스에 사람들이 접속한 순서','클라우드플레어의 주소 조회 기록으로 매긴 순위. 접속자 수는 공개하지 않음','누가 치고 올라오는지')}
 foot(p,[...(o?[['오픈라우터','25년 1월부터 공개합니다. 회사마다 토큰을 세는 방법이 조금씩 달라 회사끼리 비교는 어림입니다. 회사 이름을 밝히지 않은 시험용 모델은 회사별 차트에 안 나옵니다. 마지막 날짜 '+secDay(o.part)+'.']]:[]),...(r?[['클라우드플레어','실제 접속 수는 공개하지 않아 첫 달을 100으로 놓은 지수로 보여 줍니다.']]:[]),['갱신','매일 아침 확인합니다. 맨 오른쪽 달은 지금까지 모인 날의 평균입니다.'],
  ['출처',[o&&'<a href="https://openrouter.ai/rankings">오픈라우터</a>(CC BY 4.0)',r&&'<a href="https://radar.cloudflare.com/">클라우드플레어 레이더</a>(CC BY-NC 4.0)'].filter(Boolean).join(' · ')]])},
/* 나라별 반도체 생산(world.py). 미국은 industry.json 의 ip 를 같이 쓴다 */
prod(p){const W=DK.world,U=DI?.ip,ends=[...Object.values(W).map(g=>g.x),...(U?[U.x]:[])],z=ends.map(x=>x.at(-1)).sort().at(-1),X=[];
 for(let y=2018,m=1;;){const t=y+'-'+String(m).padStart(2,'0');X.push(t);if(t>=z)break;m<12?m++:(y++,m=1)}
 const al=(g,v)=>X.map(t=>g?.x&&v?v[g.x.indexOf(t)]??null:null),av=v=>X.map((_,i)=>{const q=v.slice(Math.max(0,i-2),i+1);return q.length<3||q.some(a=>a==null)?null:(q[0]+q[1]+q[2])/3}),y4=X.indexOf('2024-01'),ix=v=>{const q=v.slice(y4,y4+12).filter(a=>a!=null),b=q.reduce((a,c)=>a+c,0)/q.length;return v.map(a=>a==null?null:a/b*100)};
 /* 중국은 해마다 조사 대상이 바뀌어 발표된 양끼리 나누면 전년비가 부풀려진다. 최근 열두 달의 양에서 공식 전년비로 거꾸로 이어 간다. 1월은 2월과 같게 둔다 */
 const chain=()=>{if(!W.cn)return X.map(()=>null);const v=al(W.cn,W.cn.v),y=al(W.cn,W.cn.y),o=v.map(()=>null),e=v.findLastIndex(a=>a!=null);for(let i=e;i>=0;i--)o[i]=i>e-12?v[i]:o[i+12]!=null&&y[i+12]!=null?o[i+12]/(1+y[i+12]/100):null;return o.map((a,i)=>X[i].endsWith('-01')?o[i+1]??null:a)};
 const L=[['대만',B,al(W.tw,W.tw?.v['집적회로'])],['중국',P,chain()],['일본',O,al(W.jp,W.jp?.v['생산'])],['싱가포르',G,al(W.sg,W.sg?.v['반도체'])],['미국',V,al(U,U?.v['반도체'])],['유럽',T,al(W.eu,W.eu?.v['전자부품'])],['말레이시아',Y,al(W.my,W.my?.v['전자부품'])]].filter(q=>q[2].some(a=>a!=null)).map(([n,c,v])=>({n,c,v:av(v)})),x=X.map(mon),s0='대만·중국·일본·싱가포르·미국·말레이시아 정부, 유로스타트, 자체 계산',w={grp:'wd',def:13,x,all:1,f:int,h:560,hm:560,off:['유럽','말레이시아']};
 card(p,'나라별 반도체 생산 석 달 평균','단위: 지수, 24년 평균 = 100',s0,{...w,s:L.map(q=>({...q,v:ix(q.v)}))});
 card(p,'나라별 반도체 생산 석 달 평균 YoY','단위: %',s0,{...w,f:pct,s:L.map(q=>({...q,v:yoy(q.v,12)}))});
 note(p,'나라마다 공장에서 만든 반도체의 양. 달마다 들쭉날쭉해 석 달씩 평균함','대만·중국·일본·싱가포르·미국·유럽·말레이시아 정부가 매달 내는 산업 생산 통계','어느 나라 공장이 빨리 늘고 있나. 금액이 아니라 양이라 메모리 값이 오른 효과는 거의 빠짐');
 if(W.cn){const c=W.cn,s='중국 국가통계국',o={grp:'cn',def:24,x:c.x.map(mon),all:1};
  card(p,'중국 반도체 생산량','단위: 억 개',s,{...o,bar:1,f:int,u:'억 개',h:370,hm:320,s:[{n:'집적회로',c:P,v:c.v}]});
  card(p,'중국 반도체 생산량 YoY','단위: %',s,{...o,f:pct,h:320,hm:280,names:false,s:[{n:'YoY',c:P,v:c.y}]});
  note(p,'중국 공장에서 만든 집적회로의 개수','중국 국가통계국 월간 발표. 1~2월은 묶어서 발표해 2월 자리에 한 달 평균을 둠','중국 반도체 자립 속도. 값싼 구형 칩이 많아 개수가 곧 금액은 아님')}
 if(W.tw){const s='대만 경제부',o={grp:'twp',def:24,x:W.tw.x.map(mon),all:1,f:int,h:460,hm:440},c={'집적회로':{n:'반도체 제조',c:B},'패키징·테스트':G,'반도체 장비':O};
  card(p,'대만 반도체 생산','단위: 지수, 21년 = 100',s,{...o,s:kS(W.tw.v,c)});
  card(p,'대만 반도체 생산 YoY','단위: %',s,{...o,f:pct,s:kS(W.tw.v,c,v=>yoy(v,12))});
  note(p,'티에스엠시 같은 반도체 공장, 칩을 포장하고 검사하는 공장, 반도체 장비 공장이 만든 양','대만 경제부 산업 생산 통계. 한 달쯤 뒤에 나옴','AI 칩 생산이 실제로 얼마나 느는지. 월매출과 달리 환율과 값 변화가 빠짐')}
 if(W.jp){const s='일본 경제산업성',v=W.jp.v,o={grp:'jpp',def:24,x:W.jp.x.map(mon),all:1,f:int,h:480,hm:460},c={'생산':B,'출하':G,'재고':O};
  card(p,'일본 반도체 생산·출하·재고','단위: 지수, 20년 = 100',s,{...o,s:kS(v,c)});
  card(p,'일본 반도체 생산·출하·재고 YoY','단위: %',s,{...o,f:pct,s:kS(v,c,a=>yoy(a,12))});
  card(p,'일본 반도체 재고율','단위: 지수, 20년 = 100',s,{...o,h:360,hm:320,names:false,s:[{n:'재고율',c:O,v:v['재고율']}]});
  card(p,'일본 메모리 반도체 생산·재고','단위: 지수, 20년 = 100',s,{...o,h:440,hm:420,s:kS(v,{'메모리 생산':{n:'생산',c:B},'메모리 재고':{n:'재고',c:O}})});
  note(p,'일본 공장이 만들고 내보내고 쌓아 둔 반도체의 양. 재고율은 나간 양에 견준 재고','일본 광공업지수. 반도체 재고까지 매달 공개함','재고율이 내려가면 모자라고 올라가면 남는다는 뜻. 메모리는 키옥시아 낸드와 마이크론 히로시마 디램 공장이 중심');
  card(p,'일본 반도체 제조장비 생산','단위: 지수, 20년 = 100',s,{...o,grp:'jpe',bar:1,h:370,hm:320,s:[{n:'제조장비',c:G,v:v['장비 생산']}]});
  card(p,'일본 반도체 제조장비 생산 YoY','단위: %',s,{...o,grp:'jpe',f:pct,h:320,hm:280,names:false,s:[{n:'YoY',c:G,v:yoy(v['장비 생산'],12)}]});
  note(p,'일본 공장이 만든 반도체 제조장비의 양','일본 광공업지수. 분기 마지막 달에 몰려서 높게 나옴','도쿄일렉트론 같은 장비 회사의 출하 흐름을 실적보다 먼저 봄')}
 foot(p,[['나라별 비교','나라마다 묶는 범위가 조금 다릅니다. 유럽과 말레이시아는 기판 같은 전자부품까지 들어 있고, 미국과 유럽은 계절 영향을 뺀 숫자입니다. 한국은 열쇠 없이 받을 수 있는 공식 숫자가 없어 뺐습니다.',['나라별 반도체']],['중국 전년비','조사하는 공장이 해마다 바뀌어 막대끼리 나눈 값과 공식 전년비가 다릅니다. 차트는 공식 전년비입니다. 23년 6월은 발표문을 찾지 못해 비워 두었습니다.',['중국 반도체']],['갱신','매일 아침 확인합니다. 대부분 한 달 반 뒤에 나오고, 최근 숫자는 나중에 조금 바뀔 수 있습니다.'],
  ['출처','<a href="https://www.stats.gov.cn/sj/zxfb/">중국 국가통계국</a>(www.stats.gov.cn) · <a href="https://data.gov.tw/dataset/6607">대만 경제부</a> · <a href="https://www.e-stat.go.jp/stat-search/files?toukei=00550300">일본 정부통계 창구</a> · <a href="https://data.gov.sg/datasets/d_52926e784b63ebccae2a9819568b2f0e/view">싱가포르 통계청</a> · <a href="https://ec.europa.eu/eurostat/databrowser/view/sts_inpr_m/default/table">유로스타트</a> · <a href="https://open.dosm.gov.my/data-catalogue/ipi_3d">말레이시아 통계청</a>']])}};
/* 어느 탭에 놓을지는 index.html 의 MENU 가 정한다. 자료가 없으면 그 차트만 빠진다 */
function kInit(k){DK=k}
/* 보안 칸의 분기 디도스 차트 바로 아래 */
function kDdos(p){const r=DK?.radar;if(!r?.l7)return;const s='클라우드플레어 레이더',x=r.l7.x.map(mon);
 card(p,'월별 디도스 공격량','단위: 지수, '+mon(r.l7.x[0])+' = 100',s,{x,all:1,def:24,f:int,h:420,hm:380,s:[{n:'웹사이트 공격',c:B,v:r.l7.v},{n:'통신망 공격',c:O,v:r.l3.v}]});
 note(p,'분기 보고서보다 먼저 볼 수 있는 디도스 공격의 양','클라우드플레어 레이더 매일 집계. 실제 건수는 공개하지 않아 첫 달을 100으로 놓음','분기 숫자가 나오기 전에 공격이 느는지 주는지')}

/* 무료 열쇠로 받는 자료(keyed.json, keyed.py 가 매일 갱신)의 화면. 자료가 있는 칸만 나타난다. 차트 부품은 index.html 것을 그대로 쓴다 */
let DK=null;
const kS=(v,c,f=a=>a,ns=Object.keys(c).filter(n=>v[n]))=>ns.filter(n=>v[n]).map(n=>({n:c[n].n||n,c:c[n].c||c[n],v:f(v[n])}));
const kTok=v=>v>=9.95?String(Math.round(v)):v>=.0995?v.toFixed(1):v.toFixed(2);
const kPlot={
aiu(p){const o=DK.openrouter,r=DK.radar,ps=[B,O,G,V,P,T,K,Y,'#9FB4C7'];
 if(o){const s='오픈라우터',x=o.x.map(mon),n=x.length-1,ld=new Date(+o.x[n].slice(0,4),+o.x[n].slice(5),0).getDate(),part=+o.part.slice(8)<ld?n:-1,w={grp:'or',def:24,x,all:1},c={'앤트로픽':O,'오픈AI':B,'구글':G,'딥시크':P,'xAI':V,'알리바바':'#D8B4FE','문샷':K,'지푸':Y,'메타':T,'텐센트':'#7F9BFF','엔비디아':'#B7D36B','미니맥스':'#9FB4C7','샤오미':'#C98F8F'},sh=v=>v.map((a,i)=>a==null?null:a/o.tot[i]*100),
  top=Object.keys(o.v).filter(k=>c[k]).sort((a,b)=>(o.v[b].at(-1)||0)-(o.v[a].at(-1)||0)).slice(0,8),cc=Object.fromEntries(top.map(k=>[k,c[k]]));
  card(p,'AI 모델 토큰 사용량','단위: 조 개, 월별 하루 평균',s,{...w,bar:1,part,u:'조 개',f:kTok,h:380,hm:320,s:[{n:'토큰 사용량',c:B,v:o.tot}]});
  /* 1년 새 수십 배로 는 동안에는 % 가 뜻이 없어 숨긴다 */
  if(Math.abs(yoy(o.tot,12).at(-1))<=300)card(p,'AI 모델 토큰 사용량 YoY','단위: %',s,{...w,f:pct,h:300,hm:260,names:false,s:[{n:'YoY',c:B,v:yoy(o.tot,12)}]});
  note(p,'AI 모델이 하루에 읽고 쓴 글자 조각(토큰)의 수','여러 회사 AI 모델을 한 곳에서 골라 쓰게 해 주는 오픈라우터의 공식 자료','AI를 실제로 얼마나 쓰는지. 개발자가 많이 쓰는 곳이라 챗GPT 앱 같은 직접 이용은 들어 있지 않음');
  card(p,'회사별 토큰 점유율','단위: %, 월별',s+', 비중은 자체 계산',{...w,grp:'or2',def:13,f:pct,h:560,hm:560,off:top.slice(5),s:kS(o.v,cc,sh)});
  card(p,'미국 모델과 중국 모델 비중','단위: %, 월별',s+', 비중은 자체 계산',{...w,f:pct,h:420,hm:380,s:[{n:'미국 모델',c:B,v:sh(o.us)},{n:'중국 모델',c:P,v:sh(o.cn)}]});
  note(p,'오픈라우터 전체 토큰 가운데 회사별, 나라별 몫','날마다 가장 많이 쓴 모델 50개를 회사별로 더함. 나머지는 전체에만 들어감','개발자가 어느 회사로 옮겨 가는지. 무료로 풀린 모델은 잠깐 크게 튀었다가 빠지기도 함');
  const wk=o.wx.map(t=>{const d=new Date(t+'T00:00:00Z');d.setUTCDate(d.getUTCDate()+6);return String(d.getUTCFullYear()).slice(2)+'.'+String(d.getUTCMonth()+1).padStart(2,'0')+'.'+String(d.getUTCDate()).padStart(2,'0')}),m=Object.keys(o.model);
  card(p,'요즘 가장 많이 쓰는 AI 모델','단위: 조 개, 주별 하루 평균',s,{x:wk,all:1,def:12,defm:9,u:'조 개',f:kTok,h:640,hm:640,off:m.slice(4),s:m.map((n,i)=>({n,c:ps[i],v:o.model[n]}))});
  note(p,'최근 네 주 동안 많이 쓴 모델 여덟 개의 토큰 사용량','오픈라우터 공식 자료. 날짜는 그 주의 마지막 날','새 모델이 나온 뒤 개발자가 얼마나 빨리 갈아타는지')}
 if(r){const s='클라우드플레어 레이더',X=g=>({x:g.x.map(mon),all:1,def:24});
  card(p,'AI 봇이 웹사이트에 접속한 양','단위: 지수, '+mon(r.bots.x[0])+' = 100',s,{...X(r.bots),bar:1,f:int,wide:Math.max(...r.bots.v)>=1e3,h:360,hm:310,s:[{n:'AI 봇 접속량',c:B,v:r.bots.v}]});
  const who=Object.entries(r.who.v).sort((a,b)=>b[1].at(-1)-a[1].at(-1)).filter(([n])=>n!='그 밖').slice(0,7);
  card(p,'어느 회사 AI 봇이 많이 오나','단위: %, 월별',s,{...X(r.who),def:13,f:pct,h:560,hm:560,s:who.map(([n,v],i)=>({n,c:ps[i],v}))});
  card(p,'AI 봇이 접속하는 까닭','단위: %, 월별',s,{...X(r.why),def:13,f:pct,h:460,hm:440,s:Object.entries(r.why.v).map(([n,v],i)=>({n,c:ps[i],v}))});
  note(p,'AI 회사가 글을 모으거나 답을 찾으려고 보낸 자동 접속의 양과 구성','세계 웹사이트 상당수가 거쳐 가는 클라우드플레어의 집계','학습용이 줄고 검색·이용자 요청이 늘면 AI를 만드는 단계에서 쓰는 단계로 넘어간다는 뜻');
  const rk=Object.entries(r.rank.v).filter(([,v])=>v.at(-1)!=null).sort((a,b)=>a[1].at(-1)-b[1].at(-1)).slice(0,8);
  card(p,'생성형 AI 서비스 접속 순위','단위: 위, 월별',s,{...X(r.rank),def:13,f:v=>Math.round(-v)+'위',tick:v=>v<0&&v%1==0?-v:'',h:560,hm:560,s:rk.map(([n,v],i)=>({n,c:ps[i],v:v.map(a=>a==null?null:-a)}))});
  note(p,'챗GPT 같은 AI 서비스에 사람들이 접속한 순서','클라우드플레어의 주소 조회 기록으로 매긴 순위. 접속자 수는 공개하지 않음','누가 치고 올라오는지')}
 foot(p,[...(o?[['오픈라우터','25년 1월부터 공개합니다. 회사마다 토큰을 세는 방법이 조금씩 달라 회사끼리 비교는 어림입니다. 회사 이름을 밝히지 않은 시험용 모델은 회사별 차트에 안 나옵니다. 마지막 날짜 '+secDay(o.part)+'.']]:[]),...(r?[['클라우드플레어','실제 접속 수는 공개하지 않아 첫 달을 100으로 놓은 지수로 보여 줍니다.']]:[]),['갱신','매일 아침 확인합니다. 맨 오른쪽 달은 지금까지 모인 날의 평균입니다.'],
  ['출처',[o&&'<a href="https://openrouter.ai/rankings">오픈라우터</a>(CC BY 4.0)',r&&'<a href="https://radar.cloudflare.com/">클라우드플레어 레이더</a>(CC BY-NC 4.0)'].filter(Boolean).join(' · ')]])},
prod(p){const a=DK.kosis.prod,b=DK.kosis.cap,s='국가데이터처',v=a.v,x=a.x.map(mon),w={grp:'kp',def:24,x,all:1},c={'생산':B,'출하':G,'재고':O},sa=n=>v[n+'sa']||v[n],y=Object.keys(c).map(n=>({n,c:c[n],v:yoy(v[n],12)})),i0=a.x.indexOf('2020-01'),q=a.x.map((_,i)=>sa('재고')[i]!=null&&sa('출하')[i]?sa('재고')[i]/sa('출하')[i]*100:null);
 card(p,'한국 반도체 생산·출하·재고','단위: 지수, 20년 = 100',s,{...w,f:int,h:500,hm:480,s:Object.keys(c).map(n=>({n,c:c[n],v:sa(n)}))});
 card(p,'한국 반도체 생산·출하·재고 YoY','단위: %',s,{...w,f:pct,h:500,hm:480,s:y});
 note(p,'한국 공장에서 만든 반도체, 공장 밖으로 나간 반도체, 공장에 쌓인 반도체의 양','국가데이터처(옛 통계청) 산업활동동향. 매달 말에 전달 숫자가 나옴','재고가 줄고 출하가 늘면 업황이 좋아지는 때, 재고가 출하보다 빨리 늘면 꺾이는 때. 금액이 아니라 양이라 값 변화와 나눠 볼 수 있음');
 card(p,'한국 반도체 재고율','단위: 지수, 20년 = 100',s+', 재고를 출하로 나눠 자체 계산',{...w,f:int,h:380,hm:340,names:false,s:[{n:'재고율',c:O,v:q}]});
 note(p,'나간 양에 견줘 공장에 쌓인 양이 얼마나 되는지','재고지수를 출하지수로 나눈 값','메모리 업황을 볼 때 가장 많이 쓰는 숫자. 내려가면 모자라고 올라가면 남는다는 뜻');
 if(Object.keys(b.v).length){card(p,'한국 반도체 공장 가동률과 생산능력','단위: 지수, 20년 = 100',s,{x:b.x.map(mon),all:1,def:24,f:int,h:440,hm:400,s:kS(b.v,{'생산능력':B,'가동률':O})});
 note(p,'공장이 만들 수 있는 양과, 그 가운데 실제로 돌린 정도','국가데이터처 제조업 생산능력과 가동률 조사','생산능력이 늘면 새 공장이나 장비가 들어갔다는 뜻, 가동률이 떨어지면 감산')}
 foot(p,[['지수','20년 평균을 100으로 놓은 숫자입니다. 생산·출하·재고 차트는 명절과 계절 영향을 뺀 값이고, YoY는 빼지 않은 값으로 계산했습니다.'],['갱신','매일 아침 확인합니다. 최근 두 달은 잠정치라 바뀔 수 있습니다.'],['출처','<a href="https://kosis.kr/statHtml/statHtml.do?orgId=101&tblId=DT_1F02001">국가데이터처 국가통계포털</a>']])}};
/* 자료가 있을 때만 칸을 만든다 */
function kInit(k){DK=k;if(!k)return;
 const add=(id,L,n,t,par)=>{L.push([id,n]);SUB[id]=par;TABS[id]=[t,p=>{secTop(p,id,1,L);kPlot[id](p)}]};
 if(k.openrouter||k.radar)add('aiu',AIS,'모델 사용량'+(k.radar?'·AI 봇':''),'AI 산업','ail');
 if(k.kosis)add('prod',XS,'한국 생산·재고','반도체 수출입','export')}
/* 보안 칸의 분기 디도스 차트 바로 아래 */
function kDdos(p){const r=DK?.radar;if(!r?.l7)return;const s='클라우드플레어 레이더',x=r.l7.x.map(mon);
 card(p,'디도스 공격량, 월별','단위: 지수, '+mon(r.l7.x[0])+' = 100',s,{x,all:1,def:24,f:int,h:420,hm:380,s:[{n:'웹사이트 공격',c:B,v:r.l7.v},{n:'통신망 공격',c:O,v:r.l3.v}]});
 note(p,'분기 보고서보다 먼저 볼 수 있는 디도스 공격의 양','클라우드플레어 레이더 매일 집계. 실제 건수는 공개하지 않아 첫 달을 100으로 놓음','분기 숫자가 나오기 전에 공격이 느는지 주는지')}

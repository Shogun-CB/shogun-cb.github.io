/* 회사가 밝힌 다음 분기 전망(가이던스)을 실제 실적 뒤에 잇는다. guide.json 은 guide.py 가 하루 네 번 갱신한다.
   실제 값이 있는 마지막 분기 뒤만 채우고, 채운 선에는 fc(전망이 시작되는 자리)를 적어 둔다. 차트는 fc 가 있는 선을 점선·속 빈 점·옅은 막대로 그린다.
   실적이 들어오면 그 분기는 저절로 실제 값이 된다. 새 회사를 넣으려면 guide.py 의 표에 더하고, 새 자료 묶음이면 아래 gApply 에 한 줄 더한다 */
let GD=null;
const gNo=q=>q.slice(2)*4+ +q[0],gNext=q=>q[0]=='4'?'1Q'+String(+q.slice(2)+1).padStart(2,'0'):+q[0]+1+q.slice(1),gLast=v=>v.findLastIndex(a=>a!=null);
/* 값을 바꿔도 전망 표시는 남긴다 */
const gKeep=(r,v,d=0)=>v.fc==null?r:Object.assign(r,{fc:v.fc-d});
const gFill=(x,v,g)=>{const e=gLast(v),r=x.map((_,i)=>v[i]??null);if(g)x.forEach((q,i)=>{if(i>e&&g[q]!=null){r[i]=g[q];r.fc??=i}});return r};
/* 가이던스가 있는 분기까지 날짜를 늘린다. w: [선 묶음, 가이던스 묶음] 여러 개 */
const gLong=(x,...w)=>{let m=gNo(x.at(-1));w.forEach(([s,g])=>{for(const n in s)if(g?.[n]){const e=gLast(s[n]),k=e<0?0:gNo(x[e]);for(const q in g[n])if(gNo(q)>k)m=Math.max(m,gNo(q))}});const r=[...x];while(gNo(r.at(-1))<m)r.push(gNext(r.at(-1)));return r};
const gAll=(x,s,g)=>Object.fromEntries(Object.entries(s).map(([n,v])=>[n,gFill(x,v,g?.[n])]));
/* 화면이 쓸 복사본을 만든다. 받은 자료는 그대로 둔다 */
function gApply(D,S,I){if(!GD)return[D,S,I];const g=GD,E=(o,k,w,no)=>{const x=gLong(o.x,[no?Object.fromEntries(Object.entries(o[k]).filter(([n])=>n!=no)):o[k],w]);return{...o,x,[k]:gAll(x,o[k],w)}};
 D={...D,capex:E(D.capex,'s',g.capex),rev:E(D.rev,'s',g.rev)};
 if(S?.stocks){const o=S.stocks,x=gLong(o.x,[o.rev,g.rev],[o.rpo,g.rpo]);S={...S,act:o,stocks:{...o,x,rev:gAll(x,o.rev,g.rev),rpo:gAll(x,o.rpo,g.rpo)}}}
 if(S?.arr){const o=S.arr,x=gLong(o.x,[o.v,g.arr]),v=gAll(x,o.v,g.arr),c=v['크라우드스트라이크'],at=f=>Object.fromEntries(x.map((q,i)=>[q,f(i)])),y={};
  for(const n in o.y)y[n]=gFill(x,o.y[n],v[n]?.fc!=null&&at(i=>i>=v[n].fc&&v[n][i]!=null&&v[n][i-4]>0?(v[n][i]/v[n][i-4]-1)*100:null));
  S={...S,arr:{...o,x,v,y,n:gFill(x,o.n,c?.fc!=null&&at(i=>i>=c.fc&&c[i]!=null&&c[i-1]!=null?c[i]-c[i-1]:null))}}}
 if(I){I={...I};['opt','sto','soft','pow','sek'].forEach(k=>I[k]&&(I[k]=E(I[k],'v',g.rev,'어도비'))); /* 어도비는 혼자 한 분기 앞서고 처음엔 꺼 둔 선이라, 빈 칸이 생기지 않게 날짜를 늘리지 않는다 */if(I.fbil)I.fbil=E(I.fbil,'v',{'청구액':I.fbil.g,'매출':g.rev?.['포티넷']});if(I.dc)I.dc=E(I.dc,'v',g.ai);if(I.dell)I.dell=E(I.dell,'v',{'AI 서버':g.dell?.['델 AI 서버']});if(I.cloud)I.cloud=E(I.cloud,'y',{'마이크로소프트 애저':g.azure?.['마이크로소프트']})}
 return[D,S,I]}
/* 모든 회사 값이 있는 분기만 더한다. 한 곳이라도 전망이면 그 분기부터 전망이다 */
const gSum=(x,s)=>{const ks=Object.keys(s),v=x.map((_,i)=>ks.some(k=>s[k][i]==null)?null:ks.reduce((a,k)=>a+s[k][i],0)),n=gLast(v)+1,r=v.slice(0,n),f=Math.min(...ks.map(k=>s[k].fc??n));if(f<n)r.fc=f;return[x.slice(0,n),r]};
/* 페이지 맨 아래 설명. on: 이 탭에 가이던스가 그려진 차트들({s 자료, gn 가이던스가 있는 선 이름}) */
const gFoot=on=>{const has=(...n)=>on.some(c=>n.some(k=>c.gn.includes(k))),s=k=>on.some(c=>c.s==k),t=[];
 if(s('capex'))t.push('아마존·구글·메타·오라클의 설비투자는 연간 가이던스에서 이미 나온 분기를 뺀 자체 계산이고, 남은 분기가 하나일 때만 그립니다. 회사가 말하는 설비투자에는 리스가 들어 있거나(마이크로소프트·메타) 돌려받은 돈이 빠져 있어(아마존), 가장 최근 실적의 비율로 차트 기준에 맞췄습니다. 금액을 "넘는다"고만 말하면 그 금액을 그대로 썼습니다.');
 if(has('스노우플레이크','서비스나우'))t.push('스노우플레이크와 서비스나우는 구독 매출만 전망해서, 가장 최근 분기의 구독 비중으로 전체 매출을 계산했습니다.');
 if(has('GE버노바','콴타서비스'))t.push('GE버노바와 콴타서비스는 연간 매출 가이던스에서 이미 나온 분기를 뺀 자체 계산입니다.');
 if(has('AI 서버'))t.push('델 AI 서버는 연간 가이던스에서 이미 나온 분기를 뺀 자체 계산입니다.');
 if(on.some(c=>c.s=='chip'&&/이익률/.test(c.t)))t.push('영업이익률은 회사가 밝힌 매출, 매출총이익률, 영업비용 전망으로 계산했습니다.');
 if(has('애저'))t.push('애저 성장률 가이던스는 환율 영향을 뺀 숫자입니다.');
 return[['가이던스','속이 빈 점과 옅은 막대는 회사가 직접 밝힌 전망입니다. 증권사 컨센서스가 아닙니다. 범위로 말하면 가운데 값을 썼습니다. 실적이 나오면 실제 값으로 바뀝니다. 선이 먼저 끝나는 회사는 그 숫자의 가이던스를 내지 않은 곳입니다.'],
  ...(t.length?[['가이던스 계산',t.join(' ')]]:[]),
  ...(s('capex')||has('애저')?[['출처','<a href="https://www.microsoft.com/en-us/investor/default">마이크로소프트</a>'+(s('capex')?' · <a href="https://abc.xyz/investor/">알파벳</a>':'')+'(가이던스)']]:[])]};

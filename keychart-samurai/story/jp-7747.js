PG['jp:7747']=A=>{
const{S,c,o}=A,sec=(t,b)=>`<div class="sec">${t}</div>`+b,box=(h,u,b)=>`<section><h2>${h}${u?` <small>(${u})</small>`:''}</h2>${b}</section>`,who=L=>`<div class="who">${L.map(w=>`<div style="--c:${w[1]}"><b>${w[0]}</b><i>${w[2]}</i>${w.slice(3).map(p=>`<p>${p}</p>`).join('')}</div>`).join('')}</div>`,nt=t=>`<div class="nt">${t}</div>`,num=(v,n=0)=>(+v).toLocaleString('en-US',{maximumFractionDigits:n});
 /* 키차트: 나라별 최근 1년 매출. 4분기 간격 */
 const K=[['일본','jp',BL],['미국','us',YL],['유럽','eu',PU],['중국','cn',OR],['그 밖','ot',GR]].map(k=>[k[0],t4(A.cv(S[k[1]])),k[2]]),U=A.u(K[3][1]),e=A.li(K[0][1]),a0=e-36,I=[];for(let i=a0;i<=e;i+=4)I.push(i);
 const fm=v=>num(v/U[0],v/U[0]<10?1:0);
 const LN=' class="ln"';
 const LC=(W,lab,Q,o)=>{const m=W<500,h=m?(o.hm||270):(o.h||330),z=m?12:16,rm=m?(o.rm||84):(o.r||150),l=m?16:26,n=lab.length,x=i=>l+i*(W-l-rm)/(n-1),av=Q.flatMap(q=>q[2]).filter(v=>!N0(v)),hi=Math.max(...av,o.hi??-1e18),lo=Math.min(...av,o.lo??0),y=sc(lo,hi,30,h-32),F=o.f,B=[],E=[];let s=o.bg?o.bg(x,y,m):'';
  if(o.zero!=null)s+=HL(l-6,y(o.zero),W-rm+8,y(o.zero),'#8A97A3',1.5,'5 5');
  const st=Math.max(1,Math.ceil(n*(m?38:46)/(W-l-rm)));lab.forEach((t,i)=>{if((n-1-i)%st==0)s+=T(x(i),h-6,t,z-(m?1:0),i==n-1?YL:'#fff','middle',700)});
  Q.forEach(([nm,c,V,op={}])=>{const I=V.map((v,i)=>i).filter(i=>!N0(V[i])),e=I.at(-1);s+=PT(I.map((i,j)=>(j?'L':'M')+x(i)+' '+y(V[i])).join(''),c,m?3:4.5);
   I.forEach(i=>{const est=op.est===i;s+=`<circle cx="${x(i)}" cy="${y(V[i])}" r="${m?(n>12?2.5:4):(n>16?4:6)}" fill="${est?'#0f1419':c}" stroke="${c}" stroke-width="2"${dt(lab[i]+(est?' 전망':'')+row(nm,F(V[i])+(o.u||''),c))}/>`;const lb=op.lb&&op.lb.find(p=>p[0]==i);if(op.lb?lb:i!=e&&!(op.s0&&i==I[0])&&(e-i)%(st>1&&m?st:Math.max(1,Math.ceil(n*30/(W-l-rm))))==0){const p=V[i-1],q=V[i+1];B.push({x:x(i)+(op.dx||0)*(m?.6:1),y:y(V[i]),t:F(V[i]),c,dn:lb?lb[1]:op.dn||(!N0(p)&&!N0(q)&&V[i]<=q&&V[i]<=p)})}});if(op.left)s+=T(x(e)-10,y(V[e])-z*1.5,nm+' '+F(V[e]),z+1,c,'end');else E.push([x(e),y(V[e]),nm,F(V[e]),c,0,op.dy])});
  E.sort((a,b)=>a[1]-b[1]);const gp=z*2.7;E.forEach((p,i)=>{p[5]=Math.max(p[1]-z*.2,i?E[i-1][5]+gp:z+4)+(p[6]||0)});let ov=(E.at(-1)[5]+z*1.4)-(h-30);if(ov>0)for(let i=E.length-1;i>=0;i--){E[i][5]-=ov;ov=i?Math.max(0,E[i-1][5]+gp-E[i][5]):0}
  E.forEach(p=>s+=T(p[0]+(m?8:12),p[5],p[2],z,p[4],'start')+T(p[0]+(m?8:12),p[5]+z*1.2,p[3],z+3,p[4],'start'));
  return{s:s+labs(B.sort((a,b)=>a.x-b.x),m?11.5:15,7),h}};
 const riv=A.put(W=>LC(W,I.map(ql),K.map((k,j)=>[k[0],k[2],I.map(i=>k[1][i]/U[0]),{lb:[[[0,1],[2,0],[4,0],[6,1]],[[5,1],[8,1]],[[0,0],[2,0],[5,0],[6,0]],[[0,1],[7,0],[8,0]],[[2,1],[5,1],[6,1],[7,1]]][j]}]),{f:v=>num(v,v<10?1:0),u:' '+U[1],h:370,hm:340}));
 /* 연구비와 영업이익: 같은 바닥의 두 선 */
 const OP=t4(A.cv(S.op)),DV=t4(A.cv(S.dev)),V=A.u(OP),e2=A.li(OP),fly=A.qt({n:e2+1,a0:qi('4Q16'),lg:[],draw:(a,b,W)=>{const m=W<500,R0=m?66:110,g=grd(W-R0,a,b),h=m?270:320,y=sc(0,Math.max(...cut(OP,g)),30,h-6),z=m?12:16,st=Math.max(1,Math.ceil(z*1.7/g.sw)),X=W-R0+(m?4:8),fm=v=>num(v/V[0]);let s=HL(6,y(0),W-R0,y(0),'#8A97A3',1.5),t='';[['영업이익',OP,YL,DV],['연구비',DV,BL,OP]].forEach(([n,Q,c,Z])=>{let d='',l=0;for(let i=a;i<=b;i++){if(N0(Q[i])){l=0;continue}d+=(l?'L':'M')+g.x(i)+' '+y(Q[i]);l=1;t+=`<circle cx="${g.x(i)}" cy="${y(Q[i])}" r="${m?2.5:4}" fill="${c}"/>`;if(i<b&&(b-i)%st==0)t+=T(g.x(i),y(Q[i])+(Q[i]>=Z[i]?-10:z+9),fm(Q[i]),z,c,'middle',800,' class="ln"')}s+=PT(d,c,m?3:4.5)+T(X,y(Q[b])-2,n,m?14:20,c,'start')+T(X,y(Q[b])+(m?16:23),fm(Q[b]),m?17:23,c,'start')});return{s:s+t,h,R:R0,tip:i=>ql(i)+' 최근 1년'+row('영업이익',num(OP[i]/V[0],1)+' '+V[1],YL)+row('연구비',num(DV[i]/V[0],1)+' '+V[1],BL)}}});
 /* 상대 회사 심장혈관 매출 대비 아사히 전체 매출 % */
 const RV=S.rev,ab=[2892,2929,2850,2339,2654,2483,2681,2837,2995].map((v,j)=>{let t=0;for(let q=0;q<4;q++){const i=(1+j)*4+q;t+=RV[i]/S.fxq[i]}return[2017+j,t/1e6/v*100]}),te=[324,328.5,350.6,328.5,397.1,480.6,555.7,624.4,676.4].map((v,j)=>{let t=0;for(let q=0;q<4;q++)t+=RV[(1+j)*4+1+q];return[2018+j,t/1e9/v*100]});
 const jy=Array.from({length:10},(_,i)=>2017+i),jar=A.put(W=>LC(W,jy.map(String),[['애보트 대비',GN,jy.map(y=>(ab.find(p=>p[0]==y)||[])[1]??null)],['테루모 대비',PU,jy.map(y=>(te.find(p=>p[0]==y)||[])[1]??null),{dn:1}]],{f:v=>pc(v)+'%',h:310,hm:270,rm:92,lo:10}));
 return sec('막힌 심장혈관을 처음 지나가는 철사',A.old('biz','막힌 심장혈관을 뚫는 가는 철사 회사'))
 +sec('심장이 65%, 뇌와 다리 혈관이 뒤따름',A.old('brk'))
 +sec('9년 만에 꼴찌에서 최대 시장이 된 중국',A.key('나라별 의료기기 매출, 최근 1년',U[1],riv,'중국 값 인하가 철사까지 오면 가장 큰 시장부터 감소'))
 +sec('연구비 2.4배로 늘리고 이익은 4.9배',box('영업이익과 연구비, 최근 1년',V[1],fly))
 +sec('큰 경쟁사보다 빠르게 커진 몸집',box('경쟁사 혈관 매출 대비 아사히인텍 전체 매출','%',jar+nt('애보트는 달러 연간, 테루모는 엔 3월 결산 기준'))+box('같은 시술에 재료를 파는 회사','',who([['애보트',GN,'미국 의료기기·진단 회사','혈관 사업 2025년 매출 3.0 bil USD','2018년까지 미국에서 아사히 철사를 대신 팔던 곳, 지금은 자기 철사와 스텐트를 함께 판매'],['테루모',PU,'일본 의료기기 회사','심장혈관 매출 676 bil JPY (2026년 3월 결산)','손목 시술 기구 강자, 일본에서 철사로 맞붙음']])))
 +sec('4Q26 예상 15%, 엔저 덕은 축소',A.old('now','매출 YoY와 4Q26 증권사 예상'))
 +sec('이익 전망 상향마다 오른 주가',A.old('price','주가·영업이익·PER'))
 +A.why()};

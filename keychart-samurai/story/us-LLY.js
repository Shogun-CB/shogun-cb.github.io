PG['us:LLY']=A=>{const{S,o}=A,sec=(t,b)=>`<div class="sec">${t}</div>`+b,box=(h,u,b)=>`<section><h2>${h}${u?` <small>(${u})</small>`:''}</h2>${b}</section>`;
 /* 미국 판매량과 약값, 둘을 더하면 미국 매출 증가율 */
 const n1=A.li(S.vol)+1,road=A.qt({n:n1,a0:10,lg:[['판매량 YoY',BL],['약값 YoY',OR],['둘을 더한 미국 매출 YoY',YL]],draw:(a,b,W,off)=>{a=Math.max(a,10);const g=grd(W,a,b),m=g.m,h=m?330:360,z=m?11.5:16,vs=!off.has('판매량 YoY'),ps=!off.has('약값 YoY'),ns=!off.has('둘을 더한 미국 매출 YoY'),y=sc(-20,62,m?24:30,h-6);let s=HL(8,y(0),W-8,y(0),'#8A97A3',2),d='';
  for(let i=a;i<=b;i++){const v=S.vol[i],p=S.pri[i],x=g.x(i),w=g.sw*.84;let up=0,dn=0;for(const[q,c,on]of[[v,BL,vs],[p,OR,ps]]){if(!on||!q)continue;const y0=q>0?up:dn,y1=y0+q;q>0?up=y1:dn=y1;const Y=Math.min(y(y0),y(y1)),H=Math.abs(y(y1)-y(y0));s+=HB(i,x-w/2,Y,w,H,c);if(i==28&&c==OR||m&&(i==27||i==28))continue;const t=pc(q)+(m?'':'%'),zz=Math.min(z,g.sw*(m?.5:.42));if(i<25&&ns&&Math.abs((H<=zz+2?(q>0?Y-5:Y+H+zz+2):c==BL&&Math.abs(y(v+p)-(Y+H/2))<zz+4?y(q>0?q*.28:q*.75)+zz*.36:Y+H/2+zz*.36)-zz*.36-y(v+p))<zz*.5+(m?6:10))continue;if(q==-10)s+=i==27?T(x,Y+H+zz+4,t,zz,c):T(x-g.sw*.12,Y+zz+2,t,zz*.9,INK);else if(H>zz+2&&!(c==BL&&Math.abs(y(v+p)-(Y+H/2))<zz+4&&ns))s+=T(x,Y+H/2+zz*.36,t,zz,INK);else if(H<=zz+2)s+=T(x,q>0?Y-5:Y+H+zz+2,t,zz,c,'middle',800,' class="ln"');else s+=T(x,c==BL?y(q>0?q*.28:q*.75)+zz*.36:Y+H/2,t,zz,INK)}
   if(ns)d+=(d?'L':'M')+x+' '+y(v+p)}
  if(ns){s+=PT(d,BG,8)+PT(d,YL,4);for(let i=a;i<=b;i++){const v=S.vol[i]+S.pri[i],l=i==n1-1;s+=`<circle cx="${g.x(i)}" cy="${y(v)}" r="${l?(m?6:9):m?3.5:5.5}" fill="${YL}" stroke="${BG}" stroke-width="1.5"/>`;if(l||m&&(b-i)%4==0||!m&&(b-i)%2==0)s+=T(l?Math.min(W-18,g.x(i)):g.x(i),y(v)-(m?11:15),pc(v)+'%',l?z+5:z+1,YL,'middle',800,' class="ln"')}}
  return{s,h,tip:i=>i<10?'':ql(i)+`<br>판매량 ${SG(S.vol[i])}<br>약값 ${SG(S.pri[i])}<br>미국 매출 ${SG(S.vol[i]+S.pri[i])}`}}});
 const LN=' class="ln"';
 /* 선 차트: 점마다 값, 선 끝에 이름과 지금 값 */
 const LC=(W,lab,Q,o)=>{const m=W<500,h=m?(o.hm||270):(o.h||330),z=m?12:16,rm=m?(o.rm||84):(o.r||150),l=m?16:26,n=lab.length,x=i=>l+i*(W-l-rm)/(n-1),av=Q.flatMap(q=>q[2]).filter(v=>!N0(v)),hi=Math.max(...av,o.hi??-1e18),lo=Math.min(...av,o.lo??0),y=sc(lo,hi,30,h-32),F=o.f,B=[],E=[];let s=o.bg?o.bg(x,y,m):'';
  if(o.zero!=null)s+=HL(l-6,y(o.zero),W-rm+8,y(o.zero),'#8A97A3',1.5,'5 5');
  const st=Math.max(1,Math.ceil(n*(m?38:46)/(W-l-rm)));lab.forEach((t,i)=>{if((n-1-i)%st==0)s+=T(x(i),h-6,t,z-(m?1:0),i==n-1?YL:'#fff','middle',700)});
  Q.forEach(([nm,c,V,op={}])=>{const I=V.map((v,i)=>i).filter(i=>!N0(V[i])),e=I.at(-1);s+=PT(I.map((i,j)=>(j?'L':'M')+x(i)+' '+y(V[i])).join(''),c,m?3:4.5);
   I.forEach(i=>{const est=op.est===i;s+=`<circle cx="${x(i)}" cy="${y(V[i])}" r="${m?(n>12?2.5:4):(n>16?4:6)}" fill="${est?'#0f1419':c}" stroke="${c}" stroke-width="2"${dt(lab[i]+(est?' 전망':'')+row(nm,F(V[i])+(o.u||''),c))}/>`;const lb=op.lb&&op.lb.find(p=>p[0]==i);if(op.lb?lb:i!=e&&!(op.s0&&i==I[0])&&(e-i)%(st>1&&m?st:Math.max(1,Math.ceil(n*30/(W-l-rm))))==0){const p=V[i-1],q=V[i+1];B.push({x:x(i)+(op.dx||0)*(m?.6:1),y:y(V[i]),t:F(V[i]),c,dn:lb?lb[1]:op.dn||(!N0(p)&&!N0(q)&&V[i]<=q&&V[i]<=p)})}});if(op.left)s+=T(x(e)-10,y(V[e])-z*1.5,nm+' '+F(V[e]),z+1,c,'end');else E.push([x(e),y(V[e]),nm,F(V[e]),c,0,op.dy])});
  E.sort((a,b)=>a[1]-b[1]);const gp=z*2.7;E.forEach((p,i)=>{p[5]=Math.max(p[1]-z*.2,i?E[i-1][5]+gp:z+4)+(p[6]||0)});let ov=(E.at(-1)[5]+z*1.4)-(h-30);if(ov>0)for(let i=E.length-1;i>=0;i--){E[i][5]-=ov;ov=i?Math.max(0,E[i-1][5]+gp-E[i][5]):0}
  E.forEach(p=>s+=T(p[0]+(m?8:12),p[5],p[2],z,p[4],'start')+T(p[0]+(m?8:12),p[5]+z*1.2,p[3],z+3,p[4],'start'));
  return{s:s+labs(B.sort((a,b)=>a.x-b.x),m?11.5:15,7),h}};
 /* 같은 바닥에서 시작하는 나란한 막대 */
 const GB=(lab,Q,o)=>A.put(W=>{const m=W<500,h=m?o.hm||270:o.h||330,n=lab.length,g=W/n,b0=h-(m?26:34),y=sc(0,Math.max(...Q.flatMap(q=>q[2]).filter(v=>!N0(v))),m?24:32,b0),bw=g*.84/Q.length,z=m?12.5:18;let s=HL(4,b0,W-4,b0,'#8A97A3',1.5);lab.forEach((t,i)=>{Q.forEach(([nm,c,V],k)=>{const v=V[i];if(N0(v))return;const x=g*i+g*.08+bw*k;s+=R(x+1,y(v),bw-2,b0-y(v),c,dt(t+row(nm,o.f(v)+(o.u||''),c)))+T(x+bw/2,y(v)-6,o.f(v),Math.min(z,bw/o.f(v).length/.56),c)});s+=T(g*(i+.5),h-6,t,m?12:17,i==n-1?YL:'#fff','middle',700)});return{s,h}},Q.length>1&&Q.map(q=>[q[0],q[1]]));
 /* 비만·당뇨 주사 분기 매출, 달력 날짜 */
 const wk=Array.from({length:22},(_,i)=>qi('2Q21')+i),G=[['마운자로',OR,wk.map(i=>N0(S.mou[i])?null:S.mou[i]/1e9),{lb:[8,10,12,14,16,18,20].map(i=>[i,0])}],['젭바운드',YL,wk.map(i=>S.zepb[i]??null),{lb:[[11,1],[13,1],[16,0],[18,0],[20,0]]}],['위고비',BL,wk.map(i=>S.weg[i]??null),{lb:[[4,0],[8,1],[16,1],[18,1],[20,1]]}]],age=A.put(W=>LC(W,wk.map(ql),G,{f:v=>v.toFixed(1),u:' bil USD',h:370,hm:320}));
 /* 먹는 약 주간 처방 */
 const M=['26.04','26.05','26.06','26.07','26.08','26.09','26.10','26.11','26.12'].slice(3),F=[2.7,4,5.3,6.1,6.7,6.9],Wg=[16.3,17.4,17.8,17.9,17.4,18.6];
 const pill=GB(M,[['위고비 알약',BL,Wg],['파운다요',YL,F]],{f:v=>f(v),u:'만 건',h:320});
 const rwc=(c,n,a,b)=>`<div style="display:grid;grid-template-columns:25% 1fr;gap:14px;align-items:center;border-top:1px solid #2a3540;padding:13px 0;word-break:keep-all"><b style="color:${c};font-size:clamp(18px,2.2vw,24px);line-height:1.25">${n}</b><span style="font-size:clamp(16px,1.8vw,19px);font-weight:700;line-height:1.4">${a}<br>${b}</span></div>`;
 /* 분기 매출·재고(mil USD)와 재고 개월수 = 재고 ÷ 분기 매출원가 × 3 */
 const vR=[4865,5405,5192,5760,5228,5824,5658,3263,4964,5585,5307,5638,5092,5637,5477,6114,5860,5499,5741,7440,6806,6740,6773,8000,7810,6488,6942,7302,6960,8312,9499,9353,8768,11303,11439,13533,12729,15558,17601,19292,19799,22974,24397].map(v=>N0(v)?null:v*1e6),vI=[3740,3760,3881,3562,4035,4346,4407,4458,4631,4156,4118,3098,3055,3181,3101,3191,3102,3314,3555,3980,3661,3825,3907,3886,3893,3899,3831,4310,4545,4799,4901,5773,6102,6482,7460,7589,9311,11014,12180,13744,14529,16793,18194].map(v=>N0(v)?null:v*1e6),vM=[8.5,7.7,8.3,7.0,9.0,8.3,8.3,-229.8,11.9,10.1,10.7,8.2,8.0,8.5,7.9,7.5,7.7,8.1,8.0,6.9,5.8,5.9,8.2,5.7,5.6,8.2,7.3,8.4,8.4,8.0,7.9,9.7,10.9,9.0,10.3,9.5,12.6,13.5,12.1,12.2,12.2,15.4,13.9],stk=A.inv({rv:vR,inv:vI,mo:vM,a0:qi('1Q18'),hot:i=>i>=36});
 return sec('당뇨약에서 비만약 1위로',A.old('biz','비만과 당뇨를 치료하는 주사와 알약을 파는 회사'))
 +sec(`매출의 ${pc(S.two.at(-1)??66)}%가 한 성분의 두 주사`,A.old('brk'))
 +sec('약값 7% 내려도 판매량은 41% 증가',A.key('미국 판매량과 약값 YoY, 분기','%',road,'판매량 증가가 약값 하락보다 작아지면 성장 근거 소멸'))
 +sec('2년 반 늦은 젭바운드, 2Q25에 위고비 추월',box('비만·당뇨 주사 분기 매출','bil USD',age)
  +box('비만약 경쟁사','',rwc(BL,'노보 노디스크','덴마크, 위고비와 오젬픽. 비만약 3Q26 26 bil 덴마크 크로네','같은 환자의 첫 약을 두고 정면 경쟁. 2027년 정가 최대 50% 인하')+rwc(PU,'화이자','미국, 월 1회 비만 주사 3상. 2025년 멧세라 인수로 진입','28주 감량 10~12%. 매주 맞는 불편을 겨냥, 결과는 2028년')+rwc(GN,'이노벤트','중국, 마즈두타이드 판매. 2025년 매출 13 bil 위안','중국 현지 판매망으로 마운자로와 같은 환자 공략')))
 +sec(`먹는 약은 노보가 ${(18.6/6.9).toFixed(1)}배 앞섬`,box('먹는 비만약 미국 주간 처방, 월평균','만 건',pill))
 +sec('재고 YoY 49%, 매출 39%보다 빠름',box('분기 매출과 재고, 재고 개월수',A.u(A.cv(vR))[1]+', 막대는 개월수',stk+'<div class="nt">회사 설명은 파운다요의 40개국 출시 대비 재고. 매출원가 기준</div>'))
 +sec('성장 정점은 1Q26, 4Q26은 28% 예상',A.old('now','4Q26 매출 성장 예상과 회사 전망'))
 +sec('이익이 끌어올린 주가, PER은 2024년보다 낮음',A.old('price','주가·영업이익·PER'))
 +sec('2018년엔 당뇨, 지금은 비만 질문이 최다',A.ask())
 +A.why()};

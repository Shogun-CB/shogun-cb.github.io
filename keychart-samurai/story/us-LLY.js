PG['us:LLY']=A=>{const{S,o}=A,sec=(t,b)=>`<div class="sec">${t}</div>`+b,box=(h,u,b)=>`<section><h2>${h}${u?` <small>(${u})</small>`:''}</h2>${b}</section>`;
 /* 미국 판매량과 약값, 둘을 더하면 미국 매출 증가율 */
 const n1=A.li(S.vol)+1,road=A.qt({n:n1,a0:25,lg:[['판매량 YoY',BL],['약값 YoY',OR],['둘을 더한 미국 매출 YoY',YL]],draw:(a,b,W,off)=>{a=Math.max(a,25);const g=grd(W,a,b),m=g.m,h=m?330:360,z=m?11.5:16,vs=!off.has('판매량 YoY'),ps=!off.has('약값 YoY'),ns=!off.has('둘을 더한 미국 매출 YoY'),y=sc(-20,62,m?24:30,h-6);let s=HL(8,y(0),W-8,y(0),'#8A97A3',2),d='';
  for(let i=a;i<=b;i++){const v=S.vol[i],p=S.pri[i],x=g.x(i),w=g.sw*.84;let up=0,dn=0;for(const[q,c,on]of[[v,BL,vs],[p,OR,ps]]){if(!on||!q)continue;const y0=q>0?up:dn,y1=y0+q;q>0?up=y1:dn=y1;const Y=Math.min(y(y0),y(y1)),H=Math.abs(y(y1)-y(y0));s+=HB(i,x-w/2,Y,w,H,c);if(i==28&&c==OR||m&&(i==27||i==28))continue;const t=pc(q)+(m?'':'%'),zz=Math.min(z,g.sw*(m?.5:.42));if(q==-10)s+=i==27?T(x,Y+H+zz+4,t,zz,c):T(x-g.sw*.12,Y+zz+2,t,zz*.9,INK);else if(H>zz+2&&!(c==BL&&Math.abs(y(v+p)-(Y+H/2))<zz+4&&ns))s+=T(x,Y+H/2+zz*.36,t,zz,INK);else if(H<=zz+2)s+=T(x,q>0?Y-5:Y+H+zz+2,t,zz,c,'middle',800,' class="ln"');else s+=T(x,c==BL?y(q>0?q*.28:q*.75)+zz*.36:Y+H/2,t,zz,INK)}
   if(ns)d+=(d?'L':'M')+x+' '+y(v+p)}
  if(ns){s+=PT(d,BG,8)+PT(d,YL,4);for(let i=a;i<=b;i++){const v=S.vol[i]+S.pri[i],l=i==n1-1;s+=`<circle cx="${g.x(i)}" cy="${y(v)}" r="${l?(m?6:9):m?3.5:5.5}" fill="${YL}" stroke="${BG}" stroke-width="1.5"/>`;if(l||m&&(b-i)%4==0||!m&&(b-i)%2==0)s+=T(l?Math.min(W-18,g.x(i)):g.x(i),y(v)-(m?11:15),pc(v)+'%',l?z+5:z+1,YL,'middle',800,' class="ln"')}}
  return{s,h,tip:i=>i<25?'':ql(i)+`<br>판매량 ${SG(S.vol[i])}<br>약값 ${SG(S.pri[i])}<br>미국 매출 ${SG(S.vol[i]+S.pri[i])}`}}});
 /* 첫 매출 분기를 1로 맞춰 겹침 */
 const st=(V,k)=>{const a=V.findIndex(v=>!N0(v)&&v>0);return V.slice(a).filter(v=>!N0(v)).map(v=>v/k)},G=[['마운자로',st(S.mou,1e9),OR],['젭바운드',st(S.zepb,1),YL],['위고비',st(S.weg,1),BL]],w12=G[1][1].length,xN=G[1][1][w12-1]/G[2][1][w12-1];
 const age=A.put((W,off)=>{const m=W<500,h=m?320:390,mx=Math.max(...G.map(g=>g[1].length)),r=m?74:118,x=i=>14+i*(W-r-14)/(mx-1),y=sc(0,11,24,h-(m?30:36)),z=m?12.5:17;let s=`<line x1="${x(w12-1)}" x2="${x(w12-1)}" y1="10" y2="${h-(m?26:32)}" stroke="#6b7a88" stroke-dasharray="5 5"/>`;
  for(const[n,V,c]of G){if(off.has(n))continue;s+=PT(V.map((v,i)=>(i?'L':'M')+x(i)+' '+y(v)).join(''),c,n=='젭바운드'?5:3.5);V.forEach((v,i)=>{const l=i==V.length-1;s+=`<circle cx="${x(i)}" cy="${y(v)}" r="${m?3:5}" fill="${c}" data-t="${n} ${i+1}번째 분기<br>${f(v)} bil USD"/>`;if(!l&&(i==w12-1||i%4==3)&&i!=11||i==11&&!l)s+=n=='위고비'&&i==3?'':T(x(i)+(n=='위고비'?0:n=='마운자로'&&i<14?5:-4),y(v)+(n=='위고비'?z+7:n=='마운자로'&&i<14?z+3:-10),f(v),z,c,n=='위고비'?'middle':n=='마운자로'&&i<14?'start':'end',800,' class="ln"');if(l)s+=T(x(i)+(m?7:11),y(v)+(n=='위고비'?-2:5),n+' '+f(v),m?14:20,c,'start',800,' class="ln"')})}
  for(const q of[1,5,9,12,17,22])s+=T(q==1?(m?22:34):x(q-1),h-6,q+'번째',m?11.5:16,q==w12?YL:'#fff','middle',700);return{s,h}},G.map(g=>[g[0],g[2]]));
 /* 먹는 약 주간 처방 */
 const M=['26.04','26.05','26.06','26.07','26.08','26.09','26.10','26.11','26.12'].slice(3),F=[2.7,4,5.3,6.1,6.7,6.9],Wg=[16.3,17.4,17.8,17.9,17.4,18.6];
 const pill=A.put(W=>{const m=W<500,h=m?270:320,n=M.length,w=(W-10)/n,y=sc(0,20,34,h-32),z=m?14:20;let s='';M.forEach((q,i)=>{const X=5+w*(i+.5),a=F[i],b=Wg[i];if(b)s+=R(X-w*.42,y(b),w*.84,y(0)-y(b),BL,` opacity=".85" data-t="${q} 위고비 알약<br>주 ${f(b)}만 건"`)+T(X,y(b)-8,f(b),z,BL);s+=R(X-w*.26,y(a),w*.52,y(0)-y(a),YL,` data-t="${q} 파운다요<br>주 ${f(a)}만 건"`)+T(X,y(a)+(b?z+4:-8)+(a<3&&b?-z-10:0),f(a),z-1,a<3?YL:INK)+T(X,h-7,q,m?12:17,'#fff','middle',700)});return{s,h}},[['위고비 알약',BL],['파운다요',YL]]);
 const row=(c,n,a,b)=>`<div style="display:grid;grid-template-columns:25% 1fr;gap:14px;align-items:center;border-top:1px solid #2a3540;padding:13px 0;word-break:keep-all"><b style="color:${c};font-size:clamp(18px,2.2vw,24px);line-height:1.25">${n}</b><span style="font-size:clamp(16px,1.8vw,19px);font-weight:700;line-height:1.4">${a}<br>${b}</span></div>`;
 return sec('당뇨약에서 비만약 1위로',A.old('biz','비만과 당뇨를 치료하는 주사와 알약을 파는 회사'))
 +sec(`매출의 ${pc(S.two.at(-1)??66)}%가 한 성분의 두 주사`,A.old('brk'))
 +sec('약값 7% 내려도 판매량은 41% 증가',A.key('미국 판매량과 약값 YoY, 분기','%',road,'판매량 증가가 약값 하락보다 작아지면 성장 근거 소멸'))
 +sec(`젭바운드 3년 차, 같은 때 위고비의 ${pc(xN)}배`,box('비만·당뇨 주사 분기 매출, 출시 뒤 몇 번째 분기인지로 비교','bil USD',age)
  +box('비만약 경쟁사','',row(BL,'노보 노디스크','덴마크, 위고비와 오젬픽. 비만약 3Q26 26 bil 덴마크 크로네','같은 환자의 첫 약을 두고 정면 경쟁. 2027년 정가 최대 50% 인하')+row(PU,'화이자','미국, 월 1회 비만 주사 3상. 2025년 멧세라 인수로 진입','28주 감량 10~12%. 매주 맞는 불편을 겨냥, 결과는 2028년')+row(GN,'이노벤트','중국, 마즈두타이드 판매. 2025년 매출 13 bil 위안','중국 현지 판매망으로 마운자로와 같은 환자 공략')))
 +sec(`먹는 약은 노보가 ${(18.6/6.9).toFixed(1)}배 앞섬`,box('먹는 비만약 미국 주간 처방, 월평균','만 건',pill))
 +sec('성장 정점은 1Q26, 4Q26은 28% 예상',A.old('now','4Q26 매출 성장 예상과 회사 전망'))
 +sec('이익이 끌어올린 주가, PER은 2024년보다 낮음',A.old('price','주가·영업이익·PER'))
 +sec('2018년엔 당뇨, 지금은 비만 질문이 최다',A.ask())
 +A.why()};

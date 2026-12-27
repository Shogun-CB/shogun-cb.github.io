PG['us:GRMN']=A=>{const{S}=A,sec=(t,b)=>`<div class="sec">${t}</div>`+b,box=(h,u,b)=>`<section><h2>${h}${u?` <small>(${u})</small>`:''}</h2>${b}</section>`,cards=w=>box('경쟁사 규모와 겹치는 곳','',`<div class="who" style="grid-template-columns:repeat(auto-fit,minmax(230px,1fr));margin-top:4px">${w.map(q=>`<div style="--c:${q[1]};grid-column:auto"><b>${q[0]}</b><i>${q[2]}</i><p>${q[3]}</p><p>${q[4]}</p></div>`).join('')}</div>`);
 /* 재고: 분기 말 잔액 / 그 분기 매출원가 × 3 */
 const IV=[null,null,null,null,533151000,525167000,575335000,517644000,547412000,501490000,556640000,561840000,598387000,648140000,749825000,752908000,790180000,813243000,821377000,762100000,837900000,938600000,1113500000,1227600000,1339500000,1454900000,1533300000,1515000000,1479000000,1402200000,1439900000,1346000000,1302200000,1319600000,1505500000,1474000000,1582000000,1788000000,1887900000,1772300000,1850300000,1966100000,2251700000],IM=[null,null,null,null,5.952,4.536,5.502,3.943,5.776,4.053,5.072,4.402,5.711,5.124,6.131,4.881,6.789,6.883,5.585,4.08,5.835,5.156,6.735,5.945,7.876,8.525,9.789,8.096,8.971,7.493,7.868,6.53,6.741,6.149,7.119,5.955,7.295,7.175,7.818,6.135,7.805,7.76,9.275];
 /* 분기 날짜 축을 나눠 쓰는 칸: [이름,색,값,글자,'bar'|'line'] 모두 위로 자람 */
 const qp=(n,a0,P,o={})=>A.qt({n,a0,draw:(a,b,W)=>{const g=grd(W,a,b),m=g.m,z=m?14:19,lz=m?12:15;let s='',y0=0;const YE={},mk=(o.mk||[]).filter(q=>q[0]>=a&&q[0]<=b);
  if(mk.length)y0=m?20:28;
  P.forEach(([nm,c,V,F,ty],k)=>{const ph=m?(o.hm||[120])[k]||120:(o.h||[150])[k]||150;let tp=y0+lz*1.8;if(nm){s+=T(2,y0+z,nm,z,c,'start');tp=y0+z+lz*2}const bt=tp+ph,v=cut(V,g),mx=Math.max(...v),mn=Math.min(...v),neg=mn<0,y=ty=='bar'?sc(Math.min(0,mn),Math.max(0,mx),tp,bt-(neg?lz+4:0)):sc(mn,mx,tp,bt-lz-6);
   if(ty=='bar'){const tw=Math.max(...v.map(u=>tw0(F(u),1))),ev=m?Math.max(1,Math.ceil(tw*10.5/g.sw)):1,top=i=>{let q=y(V[i]);if(ev>1&&V[i]>=0)for(const j of[i-1,i+1])if(j>=a&&j<=b&&!N0(V[j]))q=Math.min(q,y(V[j]));return q};for(let i=a;i<=b;i++){const u=V[i];if(N0(u))continue;const t=F(u),H=Math.abs(y(u)-y(0));if(!k)YE[i]=top(i)-lz-10;s+=HB(i,g.x(i)-g.sw*.42,Math.min(y(u),y(0)),g.sw*.84,Math.max(1,H),i==b?YL:c)+((b-i)%ev?'':T(g.x(i),u<0?y(u)+lz+3:(i==b?y(u):top(i))-6,t,i==b?lz:m?Math.min(lz,g.sw*ev*.98/tw0(t,1)):szq(g,i,t,g.sw*.98,lz),i==b?YL:c))}s+=HL(8,y(0),W-8,y(0),'#4a5b69')}
   else{if(neg&&mx>0)s+=HL(8,y(0),W-8,y(0),'#5b6b78',1.5,'5 6');s+=all(ln(V,y,c,g,F,{sz:lz,w:m?3.5:4.5}))}
   y0=bt+(m?14:18)});
  let pre='';for(const q of mk)pre+=HL(g.x(q[0]),m?20:28,g.x(q[0]),YE[q[0]]||y0-(m?14:18),q[2]||'#5b6b78',2,'4 5');for(const q of mk){const w=tw0(q[1],m?12:17)/2;s+=T(Math.max(w+2,Math.min(W-w-2,g.x(q[0]))),m?14:20,q[1],m?12:17,q[2]||'#fff','middle',800,' class="ln"')}
  return{s:pre+s,h:y0-(m?8:10),tip:i=>ql(i)+P.map(p=>N0(p[2][i])?'':row(p[5]||p[0],p[3](p[2][i]),p[1])).join('')}}});
 /* 분기 날짜 축 위 여러 선, 오른쪽 끝에 이름과 지금 값 */
 const qlines=(n,a0,L,F,o={})=>A.qt({n,a0,draw:(a,b,W)=>{const m=W<500,R0=m?o.rm||86:o.r||170,g=grd(W-R0,a,b),z=m?12:15,Z=m?14:19,h=m?o.hm||310:o.h||370,al=L.flatMap(l=>cut(l[1],g)),lo=Math.min(...al),hi=Math.max(...al),y=sc(o.lo??lo,hi,z*2,h-z-8),q=L.map(l=>ln(l[1],y,l[2],g,F,{sz:z,w:l[2]==YL?(m?4:5.5):(m?3:4)})),xe=g.x(b);q.forEach(k=>k.L=k.L.filter(p=>p.x<xe-g.sw*.3-10&&!(Math.round((xe-p.x)/g.sw)%((m&&o.evm)||o.ev||1))));let s=(lo<0?HL(8,y(0),W-R0,y(0),'#5b6b78',1.5,'5 6'):'')+all(...q);
  const E=L.map(l=>[y(l[1][b])+Z*.35,l]).sort((p,r)=>p[0]-r[0]),gp=Z+4;for(let i=1;i<E.length;i++)E[i][0]=Math.max(E[i][0],E[i-1][0]+gp);const ov=E.at(-1)[0]-(h-4);if(ov>0){E.at(-1)[0]-=ov;for(let i=E.length-2;i>=0;i--)E[i][0]=Math.min(E[i][0],E[i+1][0]-gp)}
  E.forEach(([Y,l])=>{const t=(m&&l[3]||l[0])+' '+F(l[1][b]);s+=T(xe+(m?8:12),Y,t,Math.min(Z,(R0-(m?0:4))/tw0(t,1)),l[2],'start',800,' class="ln"')});
  return{s,h,R:R0,tip:i=>ql(i)+L.map(l=>N0(l[1][i])?'':row(l[0],F(l[1][i])+(o.u?' '+o.u:''),l[2])).join('')}}});
 /* 아웃도어 매출 YoY. 2017·2022년은 사업 구분을 바꾸기 전 기준끼리 비교한 값 */
 const OY=[...S.outy];[[4,20],[5,46],[6,31],[24,50],[25,18],[26,5],[27,3]].forEach(q=>OY[q[0]]=q[1]);
 const cyc=qp(A.li(S.outy)+1,4,[['',YL,OY,v=>pct(v).replace('+',''),'line','아웃도어 매출 YoY']],{h:[290],hm:[230],mk:[[4,'피닉스5'],[14,'피닉스6'],[24,'피닉스7'],[34,'피닉스8'],[42,'피닉스9',YL]]});
 const e=A.li(S.fitm),heat=qlines(e+1,11,[['아웃도어',S.outm,YL],['피트니스',S.fitm,OR],['항공',S.avim,BL],['선박',S.marm,GN]],v=>pct(v).replace('+',''),{r:160,rm:100,h:390,ev:2});
 /* 2021=100 */
 const AP=[38.4,41.2,39.8,37,35.7,35.6],GF=[3.14,2.88,3.04,3.74,4.41,(S.fitt[e]+S.outt[e])/1e9],ix=V=>V.map(v=>v/V[0]*100),I=[ix(GF),ix(AP)];
 const sci=A.put(W=>{const m=W<500,H=m?310:370,z=m?13:18,rm=m?118:220,x=i=>(m?18:28)+i*(W-rm-(m?18:28))/5,mx=Math.max(...I[0]),y=sc(80,mx,m?26:34,H-36);let s=PT(I[0].map((v,i)=>(i?'L':'M')+x(i)+' '+y(v)).join('')+I[1].map((v,i)=>'L'+x(5-i)+' '+y(I[1][5-i])).join('')+'Z','none',0,YL,0);[[0,YL,'가민 운동·등산 시계',GF],[1,GR,'애플 웨어러블 등',AP]].forEach(([k,c,n,V])=>{s+=PT(I[k].map((v,i)=>(i?'L':'M')+x(i)+' '+y(v)).join(''),c,k?4:7);I[k].forEach((v,i)=>{s+=`<circle cx="${x(i)}" cy="${y(v)}" r="5" fill="${c}"${dt(n+' '+(i==5?'최근 1년':2021+i)+'<br>'+f(V[i],1)+' bil USD<br>2021년=100일 때 '+f(v))}/>`;if(i&&i<5)s+=T(x(i),y(v)+((k==0)==(i>2)?-11:z+10),f(v),z,c,'middle',800,' class="ln"')});s+=T(x(5)+12,y(I[k][5])+2,m?n.split(' ')[0]+' '+f(I[k][5]):n,m?16:19,c,'start')+T(x(5)+12,y(I[k][5])+(m?19:26),m?f(V[5],1)+' bil USD':f(I[k][5])+' ('+f(V[5],1)+' bil USD)',m?13:18,c,'start')});for(let i=0;i<6;i++)s+=T(x(i),H-8,i==5?(m?'최근':'최근 1년'):m?"’"+(21+i):2021+i,m?13:17,'#fff','middle',700);return{s,h:H}});
 return sec('운동·등산 시계가 매출의 62%',A.old('biz','오래가는 운동 시계와 위치 기기를 만드는 회사'))
 +sec('달리기 시계가 등산 시계를 제치고 1위',A.old('brk'))
 +sec('피닉스9 첫 분기 20% 증가, 교체 수요 시작',A.key('아웃도어 매출 YoY와 피닉스 출시 분기','%',cyc,'교체 효과는 보통 서너 분기, 5% 아래로 내려오면 이번 상승도 끝'))
 +sec('피트니스 OPM, 4Q22 9%에서 33%로',box('사업별 OPM, 최근 1년 합','%',heat))
 +sec('재고 9.3개월치, 부품을 미리 사 둔 결과',box('분기 매출과 재고, 재고 개월수',A.u(A.cv(S.rev))[1]+', 막대는 개월수',A.inv({rv:S.rev,inv:IV,mo:IM,a0:4,name:'재고'})+'<div class="nt">회사 설명은 부품 부족 대비와 부품값 상승, 유통사 재고는 3Q26에 감소</div>'))
 +sec('애플 웨어러블은 줄고 가민 시계는 1.6배',box('시계·웨어러블 매출 지수','2021년=100',sci+'<div class="nt">애플은 9월 결산, 이어폰·홈 기기·액세서리까지 합친 매출</div>')+cards([['애플',GR,'미국, 애플워치','웨어러블 등 35.6 bil USD(26.9월 결산)','북미 3Q26 출하 9% 감소, 가민은 24% 증가'],['화웨이',OR,'중국, 값싼 스마트워치','3Q26 세계 스마트워치 출하의 18%','긴 배터리를 더 싸게 팔아 중저가에서 경쟁'],['핏빗·후프',PU,'미국, 화면 없는 건강 밴드','3Q26 출하 110만·70만 대','가민의 새 밴드 서카 40만 대보다 앞섬']]))
 +sec('4Q26도 12% 성장, 새 밴드는 품귀',A.old('now','이번 분기, 4Q26'))
 +sec('9년 새 이익 3배, PER은 27배',A.old('price','주가·영업이익·PER'))
 +A.why()};

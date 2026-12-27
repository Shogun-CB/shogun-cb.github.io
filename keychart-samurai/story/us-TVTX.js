/* 트래비어: 새 환자 등록과 필스파리 순매출, 마일스톤을 빼면 다시 가속 */
PG['us:TVTX']=A=>{const S=A.S,X=A.o.hx,LN=' class="ln"',sec=(t,b)=>`<div class="sec">${t}</div>`+b,box=(h,u,b)=>`<section><h2>${h}${u?` <small>(${u})</small>`:''}</h2>${b}</section>`,who=L=>`<div class="who">${L.map(w=>`<div style="--c:${w[1]}"><b>${w[0]}</b><i>${w[2]}</i><p>${w[3]}</p><p>${w[4]}</p></div>`).join('')}</div>`;
 const mi=v=>N0(v)?null:v/1e6,sg=v=>{const r=Math.round(v);return(r>0?'+':r<0?'−':'')+Math.abs(r)},mn=v=>(v<0?'−':'')+Math.abs(Math.round(v)),dash=(x,y,w,h,c,t='')=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${c}" fill-opacity=".18" stroke="${c}" stroke-width="2.5" stroke-dasharray="7 5"${t}/>`,cir=(x,y,r,c,t='',o)=>`<circle cx="${x}" cy="${y}" r="${r}" fill="${o?'#0f1419':c}"${o?` stroke="${c}" stroke-width="2.5"`:''}${t}/>`;
 const EX=[243.45,256.4];
 /* 매출 나눠 보기 */
 const b0=qi('1Q24'),BK=[['필스파리',YL,'fil'],['티올라',BL,'thi'],['기술료·마일스톤',GR,'lic']],bk=A.put((W,off)=>{const m=W<500,h=m?350:392,n=13,rm=m?58:120,g=(W-rm-4)/n,x=i=>4+g*(i+.5),t=m?18:26,b1=m?206:226,y=sc(0,256.4,t,b1),xb=b1+(m?18:26),yt=xb+(m?38:44),yb=h-(m?16:20),ys=sc(-18,190,yt,yb);let s='';
  for(let i=0;i<n;i++){const k=b0+i,w=g*.82,e=i>10;if(e){const v=EX[i-11];if(!off.size)s+=dash(x(i)-w/2,y(v),w,b1-y(v),YL,dt(ql(k)+' 증권사 예상'+row('회사 매출',pc(v)+' mil USD',YL)))+T(x(i),y(v)-(m?5:7),pc(v),m?11:17,YL)+T(x(i),(y(v)+b1)/2,'예상',m?11:16,YL)}else{let u=b1;BK.forEach(([nm,c,V])=>{const v=mi(S[V][k]);if(off.has(nm)||!v)return;const H=b1-y(v);u-=H;s+=R(x(i)-w/2,u,w,Math.max(1,H-1),c,dt(ql(k)+row(nm,f(v)+' mil USD',c)));if(H>=(m?10:9))s+=T(x(i),u+H/2+(H<14?4:m?4:5.5),pc(v),Math.min(m?11:16,H+1.5),INK)});if(!off.size)s+=T(x(i),u-(m?5:7),pc(mi(S.rev[k])),m?11:17,'#fff')}
   if(!m||i%2==0)s+=T(x(i),xb-(m?4:6),ql(k),m?10.5:15,e?YL:'#fff','middle',700)}
  s+=HL(4,b1,W-rm,b1,'#fff',1.5)+T(6,xb+(m?18:22),'YoY (%)',m?13:18,'#fff','start');
  [['필스파리',YL,'fil',-1],['티올라',BL,'thi',1]].forEach(([nm,c,V,d])=>{const P=[4,5,6,7,8,9,10].map(i=>[i,(S[V][b0+i]/S[V][b0+i-4]-1)*100]);if(off.has(nm))return;s+=PT('M'+P.map(q=>x(q[0])+' '+ys(q[1])).join('L'),c,m?2.8:4);P.forEach(([i,v])=>{s+=cir(x(i),ys(v),m?3:5,c,dt(ql(b0+i)+row(nm+' YoY',pc(v)+'%',c)));if(i<10)s+=T(x(i),ys(v)-(m?7:11),mn(v)+'%',m?11:16.5,c,'middle',800,LN)});const v=P.at(-1)[1];s+=T(x(10)+(m?7:13),ys(v)+(m?4:6),nm+' '+mn(v)+'%',m?12:18,c,'start')});
  return{s,h}},BK);
 /* 영업이익: 일회성 빼기 전과 뺀 뒤 */
 const o0=qi('2Q24'),OP=[...Array(10)].map((_,i)=>{const q=ql(o0+i),r=S.op?mi(S.op[o0+i]):null;return[q,r,r-(X.ms[q]||0)+(X.ipr[q]||0)]}),op=A.put(W=>{const m=W<500,h=m?330:372,n=10,rm=4,g=(W-rm-4)/n,x=i=>4+g*(i+.5),t=m?44:50,b=h-(m?24:30),y=sc(-75,50,t,b-(m?14:18)),z0=y(0);let s=T(6,m?15:20,'막대: 도입금·마일스톤 제외',m?13:18,GN,'start')+T(m?6:W-6,m?32:20,'점: 회사 발표 영업이익',m?13:18,'#fff',m?'start':'end');
  OP.forEach(([q,r,v],i)=>{const w=g*.8,c=v<0?OR:GN,yy=Math.min(z0,y(v)),H=Math.abs(y(v)-z0),df=Math.abs(r-v)>1;s+=R(x(i)-w/2,yy,w,Math.max(2,H),c,dt(q+row('일회성 제외',f(v)+' mil USD',c)+row('회사 발표',f(r)+' mil USD','#fff')));
   s+=T(x(i),v<0?(H>24?(df&&r<0?z0+H-(m?6:9):z0+H/2+6):y(v)+16):y(v)-(m?6:9),(v>0?'+':'')+mn(v),m?12:19,v<0&&H>24?INK:c);
   if(df)s+=(r>v&&r<0?'':HL(x(i),v>0?z0:z0,x(i),y(r),'#fff',2,'3 4'))+cir(x(i),y(r),m?5:7,'#fff')+T(x(i),r>0?y(r)-(m?9:12):r<-20?y(r)+(m?18:26):z0-(m?7:10),(r>0?'+':'')+mn(r),m?12:19,'#fff');
   s+=T(x(i),h-6,q,m?10.5:15,'#fff','middle',700)});
  return{s:s+HL(4,z0,W-4,z0,'#fff',1.5),h}});
 /* 키차트: 위 순매출 선, 아래 새 환자 등록 막대 */
 const EV={'4Q24':['24.09','정식승인'],'4Q25':['25.08','간 검사 완화'],'2Q26':['26.04','FSGS 승인']},key=A.put(W=>{const m=W<500,k0=qi(m?'1Q24':'1Q23'),n=m?11:15,h=m?356:396,g=(W-8)/n,x=i=>4+g*(i+.5),m1=m?122:128,b=h-(m?24:30),y=sc(0,200,m?32:38,m1),yy=sc(0,2012,m1+(m?68:80),b);let s=T(6,m?15:20,'필스파리 순매출 (mil USD)',m?13:18,BL,'start')+T(6,m1+(m?34:42),'새 환자 등록 (건)',m?13:18,YL,'start')+HL(4,m1+14,W-4,m1+14,'#33414d',1);
  const V=[...Array(n)].map((_,i)=>mi(S.fil[k0+i]));s+=PT('M'+V.map((v,i)=>x(i)+' '+y(v)).join('L'),BL,m?3:4.5);
  V.forEach((v,i)=>{const q=ql(k0+i),p=S.psf[k0+i],w=g*.82,c=EV[q]?OR:YL;s+=cir(x(i),y(v),m?3.5:5.5,BL,dt(q+row('순매출',f(v)+' mil USD',BL)))+T(x(i),y(v)-(m?8:12),pc(v),m?12:17.5,BL,'middle',800,LN);
   s+=R(x(i)-w/2,yy(p),w,b-yy(p),c,dt(q+row('새 환자 등록',p.toLocaleString()+'건',c)))+T(x(i),yy(p)-(m?5:8),p.toLocaleString(),m?11.5:p>999?20:17.5,c)+T(x(i),h-6,q,m?(i%2?0.1:10.5):15,'#fff','middle',700);
   if(EV[q]&&!(m&&0)){const a=q=='2Q26'?'end':'middle',xx=q=='2Q26'?x(i)-w/2-(m?3:8):x(i),yv=q=='2Q26'?yy(p)+(m?2:-6):yy(p)-(m?34:46);s+=T(xx,yv,EV[q][0],m?11.5:16,OR,a)+T(xx,yv+(m?13:18),EV[q][1],m?11.5:16,OR,a)}});
  return{s:s+HL(4,b,W-4,b,'#fff',1.5),h}});
 /* 회사 매출 YoY 분해 */
 const r0=qi('1Q25'),MS=q=>X.ms[q]||0,CN=[...Array(7)].map((_,i)=>{const k=r0+i,p=mi(S.rev[k-4]),r=mi(S.rev[k]),a=MS(ql(k)),c=MS(ql(k-4)),d=q=>(mi(S[q][k])-mi(S[q][k-4]))/p*100;return{y:(r/p-1)*100,e:((r-a)/(p-c)-1)*100,p:[d('fil'),d('thi'),(a-c)/p*100,(mi(S.lic[k])-a-mi(S.lic[k-4])+c)/p*100]}}),PN=[['필스파리',YL],['티올라',BL],['마일스톤',PU],['그 밖의 기술료',GR]];
 const RV=mi(S.rev[qi('1Q26')]),rest=((1145.5-256.4)/(mi(S.rev[qi('2Q26')])+mi(S.rev[qi('3Q26')])+243.5)-1)*100,FE=[(243.5/mi(S.rev[qi('4Q25')])-1)*100,(256.4/RV-1)*100,rest];
 const dec=A.put((W,off)=>{const m=W<500,h=m?356:398,n=10,g=(W-8)/n,x=i=>4+g*(i+.5),t=m?52:58,t1=m?136:150,y=sc(36,162,t,t1),b=h-(m?26:32),lo=b-(m?28:34),z0=lo,k=(z0-t1-(m?18:22))/170;let s=T(6,m?14:20,'회사 매출 YoY',m?13:18,'#fff','start')+T(m?110:150,m?14:20,'마일스톤 뺀 YoY',m?13:18,OR,'start')+T(m?W-6:W-6,m?14:20,'예상은 점선',m?13:18,YL,'end');
  const Y=CN.map(c=>c.y),E=CN.map(c=>c.e),z=m?11.5:18;
  s+=PT('M'+Y.map((v,i)=>x(i)+' '+y(v)).join('L'),'#fff',m?2.5:4)+PT('M'+E.map((v,i)=>x(i)+' '+y(v)).join('L'),OR,m?2.8:4.5)+HL(x(6),y(E[6]),x(7),y(FE[0]),YL,m?2.8:4,'6 5')+HL(x(7),y(FE[0]),x(8),y(FE[1]),YL,m?2.8:4,'6 5')+HL(x(8),y(FE[1]),x(9),y(FE[2]),YL,m?2.8:4,'6 5');
  Y.forEach((v,i)=>{const sm=Math.abs(v-E[i])<1,up=v>E[i];if(!sm)s+=cir(x(i),y(v),m?3:5,'#fff')+T(x(i),y(v)+(up?-(m?7:11):(m?15:21)),pc(v)+'%',z,'#fff','middle',800,LN);s+=cir(x(i),y(E[i]),m?3:5,OR)+T(x(i),y(E[i])+((up&&!sm)||i==3?(m?15:21):-(m?7:11)),pc(E[i])+'%',z,OR,'middle',800,LN)});
  FE.forEach((v,j)=>{s+=cir(x(7+j),y(v),m?3.5:5.5,YL,dt((j<2?ql(r0+7+j):'2Q~4Q27')+row('증권사 예상 YoY',pc(v)+'%',YL)),1)+T(x(7+j),y(v)+(j==2?(m?18:26):-(m?8:12)),pc(v)+'%',z,YL)});
  CN.forEach((c,i)=>{let u=z0,d=z0;const w=g*.8;c.p.forEach((v,j)=>{if(off.has(PN[j][0]))return;const H=Math.abs(v)*k,q=v>=0?(u-=H):(d+=H)-H,cl=PN[j][1];s+=R(x(i)-w/2,q,w,Math.max(1,H-1),cl,dt(ql(r0+i)+row(PN[j][0],sg(v)+'%p',cl)));if(H>=(m?9:10))s+=T(x(i),q+H/2+(H<14?4:m?4.5:6),sg(v),Math.min(m?11.5:17,H+1),INK)});s+=T(x(i),h-7,ql(r0+i),m?10.5:15,'#fff','middle',700)});
  s+=HL(4,z0,W-4,z0,'#8A97A3',1.5);
  const ax=x(7)-g*.4,bx=x(9)+g*.45;s+=dash(ax,z0-(m?88:104),bx-ax,m?84:98,YL);(m?['2027년 성장 원천','FSGS 네 분기','모두 판매']:['2027년 성장 원천','FSGS 적응증','네 분기 모두 판매']).forEach((q,j)=>s+=T((ax+bx)/2,z0-(m?64:72)+j*(m?20:27),q,m?12:18,j==1?YL:'#fff'));
  s+=T(x(7),h-7,'4Q26',m?10.5:15,YL,'middle',700)+T(x(8),h-7,'1Q27',m?10.5:15,YL,'middle',700)+T(x(9),h-7,m?'2~4Q':'2Q~4Q27',m?10.5:15,YL,'middle',700);
  return{s,h}},PN);
 /* IgAN 약 분기 매출 */
 const c0=qi('1Q25'),AR=o=>[...Array(7)].map((_,i)=>o[ql(c0+i)]??null),V4=[['파브할타',BL,AR(X.fab)],['필스파리',YL,[...Array(7)].map((_,i)=>mi(S.fil[c0+i]))],['보이잭트',GN,AR(X.voy)],['트루타크나',PU,AR(X.tru)]],mk=A.put((W,off)=>{const m=W<500,h=m?340:380,rm=m?76:150,g=(W-rm-6)/7,x=i=>6+g*(i+.5),b=h-(m?24:30),y=sc(0,240,m?28:34,b-(m?8:10)),z=m?12:18;let s='';
  V4.forEach(([nm,c,V],j)=>{if(off.has(nm))return;const P=V.map((v,i)=>[i,v]).filter(p=>!N0(p[1]));if(P.length>1)s+=PT('M'+P.map(p=>x(p[0])+' '+y(p[1])).join('L'),c,j==1?(m?4:6):(m?2.8:4));P.forEach(([i,v])=>{s+=cir(x(i),y(v),m?3.5:5.5,c,dt(ql(c0+i)+row(nm,pc(v)+' mil USD',c)));if(i<6)s+=T(x(i)-(i>3?(m?5:9):0),y(v)-(m?9:13),pc(v),z,c,'middle',800,LN)});const v=V[6];s+=T(x(6)+(m?9:14),y(v)-(m?2:3),nm,m?13:18,c,'start')+T(x(6)+(m?9:14),y(v)+(m?13:19),pc(v),m?14:21,c,'start')});
  for(let i=0;i<7;i++)s+=T(x(i),h-6,ql(c0+i),m?11:15,'#fff','middle',700);
  return{s:s+HL(4,b,W-rm,b,'#fff',1.5),h}});
 /* 일정 */
 const D8=(a,mo=1,d=1)=>a+(mo-1)/12+(d-1)/365,now=D8(2026,12,27),RD='#FF6B5B',tl=A.put(W=>{const m=W<500,h=m?356:396,l=m?6:200,rm=m?8:14,a=2026.95,e=2038.4,x=v=>l+(v-a)/(e-a)*(W-l-rm),t=m?22:32,b=h-(m?24:32),g=(b-t)/5,H=m?12:18;let s='';
  for(let Y=2027;Y<=2038;Y++){s+=HL(x(Y),t-4,x(Y),b,'#2c3843',1);if(Y<2038&&(!m||Y%2))s+=T(x(Y+.5),h-7,m?"'"+Y%100:Y,m?12:15,'#fff','middle',700)}
  const RW=[['버텍스 신약','경쟁약, 월 한 번 주사',RD,D8(2027,2,28),e,'27.02.28 FDA 결정'],['베라 트루타크나','경쟁약, 가속승인 상태',RD,D8(2027,5,3),e,'27.05.03 정식승인 결정'],['페그티바티나제','다음 약, 대사 희귀병',GN,D8(2027,7,1),D8(2028,1,1),'27년 하반기 3상 결과'],['IgAN 희귀약 독점','같은 성분 복제약 차단',BL,now,D8(2031,9,1),'31.09까지'],['용법 특허','IgAN 등록, FSGS 허여 통지',YL,now,D8(2037,10,1),'37.10까지']];
  RW.forEach(([nm,ds,c,p,q,tx],i)=>{const yb=t+g*i+(m?g*.62:g*.55);if(m)s+=T(x(now)+6,yb-11,nm,13.5,c,'start',800,LN);else s+=T(6,yb-4,nm,19,c,'start')+T(6,yb+17,ds,15,'#fff','start');
   if(i<2){s+=dash(x(p),yb-H/2,x(e)-x(p),H,c)+cir(x(p),yb,m?7:10,c,'',1)+T(x(p)+(m?14:20),yb+(m?20:29),tx,m?12:17,'#fff','start',800,LN)}
   else if(i==2)s+=dash(x(p),yb-H/2,x(q)-x(p),H,c)+T(x(q)+8,yb+(m?5:6),tx,m?12.5:17,'#fff','start',800,LN);
   else s+=R(x(p),yb-H/2,x(q)-x(p),H,c)+(i==3?T(x(q)+8,yb+(m?5:6),tx,m?12.5:17,'#fff','start',800,LN):T(x(q)-6,yb+(m?20:29),tx,m?12.5:17,'#fff','end',800,LN))});
  return{s:s+HL(x(now),t-6,x(now),b,'#fff',2,'3 4')+T(x(now)-(m?3:0),m?14:20,'26.12',m?12:16,'#fff',m?'start':'middle'),h}});
 return sec('단백뇨를 줄여 투석을 늦추는 알약',A.old('biz','희귀 신장병 두 가지에 쓰는 하루 한 알'))
 +sec('매출 89%가 필스파리, 적자는 도입금 때문',box('매출 종류별 금액과 YoY','mil USD',bk+'<div class="nt">티올라는 신장 결석이 반복되는 희귀병 약. 3Q25 기술료 52에는 유럽 판매사가 준 마일스톤 40 포함</div>')
  +box('분기 영업이익, 도입금·마일스톤 제외 전후','mil USD',op+'<div class="nt">계산. 3Q26은 새 약 시보레브루티닙을 들여온 도입금 113 mil USD를 한 번에 비용 처리</div>'))
 +sec('새 환자 두 배, 그다음 분기는 4% 감소',A.key('새 환자 등록과 필스파리 순매출, 미국','건, mil USD',key+'<div class="nt">의사가 회사에 보내는 투약 시작 신청서(PSF) 수. FSGS와 IgAN 합계, 병별 건수는 비공개</div>','3Q26 콜 질문 7곳 중 6곳이 새 환자 관련')
  +box('회사 매출 YoY와 항목별 기여','%, 막대는 %p',dec+'<div class="nt">계산. 3Q26 36%는 1년 전 마일스톤 40 mil USD 탓. 연간 예상은 2026년 56%, 2027년 50%</div>'))
 +sec('IgAN은 약이 늘고, FSGS는 필스파리뿐',box('IgAN 치료제 분기 매출','mil USD',mk+'<div class="nt">파브할타는 혈액병 매출까지 합친 전 세계 값. 보이잭트는 엔화를 분기 평균 환율로 환산</div>')+who([['오츠카',GN,'보이잭트, 4주에 한 번 주사','일본 제약사. 항체를 만드는 면역 신호를 줄이는 약, 2025년 11월 승인','2026년 매출 전망을 25에서 60 bil JPY로 상향'],['베라',PU,'트루타크나, 주 한 번 주사','미국 회사. 같은 계열로 2026년 7월 승인','11월 초까지 새 환자 등록 약 700건'],['노바티스',BL,'파브할타와 반라피아, 먹는 약','스위스 제약사. 반라피아는 필스파리처럼 엔도텔린을 막는 약','반라피아는 2025년 가속승인, 정식승인 신청 완료'],['버텍스',RD,'포베타시셉트, 월 한 번 주사','미국 회사. FDA가 결정일을 11월 30일에서 27년 2월로 연기','트래비어는 이런 주사약과 함께 쓰는 약이라고 설명']]))
 +sec('27년 봄 경쟁약 결정, 특허는 37년까지',box('경쟁약 FDA 결정일과 필스파리 특허·독점 기간, 미국','',tl+'<div class="nt">FSGS 용법 특허는 2026년 9월 허여 통지, 등록되면 2037년 10월까지. 페그티바티나제는 호모시스틴뇨증 약</div>'))
 +sec('4Q26, 새 환자가 다시 느는지',A.old('now','4Q26 회사 설명과 증권사 예상'))
 +sec('FSGS 승인 주간에 주가 41% 급등',A.old('price','주가·영업이익·PSR'))
 +A.why()};

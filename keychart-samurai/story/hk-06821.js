/* 아심켐: 쌓인 주문이 반년 뒤 매출로 바뀌나 */
PG['hk:06821']=A=>{const S=A.S,sec=(t,b)=>`<div class="sec">${t}</div>`+b,box=(h,u,b,n)=>`<section><h2>${h}${u?` <small>(${u})</small>`:''}</h2>${b}${n?`<div class="nt">${n}</div>`:''}</section>`,who=L=>`<div class="who">${L.map(w=>`<div style="--c:${w[1]}"><b>${w[0]}</b><i>${w[2]}</i><p>${w[3]}</p><p>${w[4]}</p></div>`).join('')}</div>`,sg=v=>(v>0?'+':'')+pc(v)+'%';
 /* 분기 매출 막대 + 아래 YoY 선 셋 */
 const RV=A.cv(S.rev),SM=A.cv(S.sm),NW=A.cv(S.nw),BU=A.u(RV),yv=V=>V.map((v,i)=>i<4||N0(v)||N0(V[i-4])?null:(v/V[i-4]-1)*100),YY=[['전체 매출','#fff',yv(S.rev)],['소분자',BL,yv(S.sm)],['신흥 사업',YL,yv(S.nw)]];
 const BLG=[['사업 구분 공개 전','#5d6b78'],['소분자',BL],['신흥 사업',YL],['전체 매출 YoY','#fff']],bdr=(a,b,W,off)=>{const m=W<500,Rm=m?74:112,n=b-a+1,sw=(W-20-Rm)/n,x=i=>10+(i-a+.5)*sw,h1=m?170:190,h=m?400:425,z=m?11.5:Math.min(15,Math.max(12,sw*.62)),fv=v=>f(v/BU[0],BU[0]<1e9?0:1),wq=val(RV.slice(a,b+1)).map(fv).sort((p,q)=>q.length-p.length)[0],y=sc(0,Math.max(...val(RV.slice(a,b+1))),22,h1);let s='';
  const on=k=>!off.has(k);
  for(let i=a;i<=b;i++){if(N0(RV[i]))continue;const bar=(v,b0,c,t)=>{const H=y(b0)-y(b0+v),q=fv(v),fz=sz1(wq,sw*.9,m?12:14);s+=HB(i,x(i)-sw*.46,y(b0+v),sw*.92,H,c);if(t&&H>fz+2)s+=T(x(i),y(b0+v)+H/2+fz*.36,q,fz,INK)};let top=0;
   if(N0(SM[i])){if(on('사업 구분 공개 전')){bar(RV[i],0,'#5d6b78',0);top=RV[i]}}else{if(on('소분자')){bar(SM[i],0,BL,1);top=SM[i]}if(on('신흥 사업')){bar(NW[i],top,YL,1);top+=NW[i]}}
   if(top){const q=fv(top==0?0:N0(SM[i])||top>RV[i]*.95?RV[i]:top);s+=T(x(i),y(top)-5,q,sz1(wq,sw*.98,m?12:15),'#fff')}}
  const L=YY.filter(q=>on(q[0]=='전체 매출'?'전체 매출 YoY':q[0])),al=L.flatMap(q=>val(q[2].slice(a,b+1)));if(!al.length)return{s,h,R:Rm,tip:i=>ql(i)};
  const Y=sc(Math.min(0,...al),Math.max(0,...al),h1+(m?48:54),h-18);s+=T(12,h1+24,'YoY (%)',m?13:17,'#fff','start')+HL(8,Y(0),W-Rm,Y(0),'#8A97A3',1.3,'5 5');
  L.forEach(([nm,c,V])=>{let d='';for(let i=a;i<=b;i++)if(!N0(V[i]))d+=(d?'L':'M')+x(i)+' '+Y(V[i]);if(d)s+=PT(d,c,m?2.5:3)});
  for(let i=a;i<=b;i++){const P=L.filter(q=>!N0(q[2][i])).map(q=>({c:q[1],v:q[2][i],y:Y(q[2][i])})).sort((p,q)=>q.v-p.v);P.forEach(p=>s+=`<circle cx="${x(i)}" cy="${p.y}" r="${m?2.8:3.6}" fill="${p.c}"/>`);if(i==42||!P.length||sw<14&&(P.length>1||!peak(YY[0][2],i,{a,b})))continue;const lab=(p,yy)=>s+=T(x(i),yy,pc(p.v),z,p.c,'middle',800,' class="ln"');
   if(P.length==1){const V=L.find(q=>q[1]==P[0].c)[2],u=V[i-1],w=V[i+1],v=V[i],dn=!N0(u)&&!N0(w)&&v<=u&&v<=w||N0(u)&&v<w;lab(P[0],dn?P[0].y+z+3:P[0].y-7);continue}
   const lo=P.at(-1),up=P.slice(0,-1),st=[];lab(lo,lo.y+z+4);let cur=null;for(let j=up.length-1;j>=0;j--){const p=up[j];let yy=p.y-7;if(cur!=null)yy=Math.min(yy,cur-z-1);const nx=up[j-1];if(nx&&p.y-nx.y<z+12&&p.y-nx.y>0)yy=nx.y-7;cur=yy;lab(p,yy)}}
  if(b>=42){const E=L.map(q=>[q[0],q[1],q[2][42],Y(q[2][42])]).sort((p,q)=>q[2]-p[2]),gp=m?31:37,md=E.reduce((t,e)=>t+e[3],0)/E.length,t0=Math.min(md-gp*(E.length-1)/2,h-12-gp*(E.length-1)-(m?14:18));E.forEach((e,j)=>{const yy=t0+j*gp;s+=T(x(42)+(m?11:14),yy,e[0],m?12.5:15.5,e[1],'start')+T(x(42)+(m?11:14),yy+(m?14:17.5),pc(e[2])+'%',m?14:18,e[1],'start')})}
  return{s,h,R:Rm,tip:i=>N0(RV[i])?ql(i):ql(i)+row('전체 매출',fv(RV[i])+' '+BU[1]+(N0(YY[0][2][i])?'':', YoY '+sg(YY[0][2][i])),'#fff')+(N0(SM[i])?'':row('소분자',fv(SM[i])+(N0(YY[1][2][i])?'':', YoY '+sg(YY[1][2][i])),BL)+row('신흥 사업',fv(NW[i])+(N0(YY[2][2][i])?'':', YoY '+sg(YY[2][2][i])),YL))}};
 /* 폰은 최근 16분기부터, 날짜 줄을 두 번 누르면 1Q17부터 */
 const brk='<div class="lg" id="b6821l"></div><div id="b6821"></div>';A.run.push(()=>{const off=new Set(),go=mount('b6821',43,(a,b,W)=>bdr(a,b,W,off),4);legend('b6821l',BLG.map(l=>[l[0],0,l[1]]),off,go)});
 /* 키차트: 반년마다 막대=매출 YoY, 점선 화살=그 전에 발표한 수주잔고 YoY */
 const K=[['1H23',119,-8,'22.08'],['2H23',-39,-39,'23.03'],['1H24',-38,-42,'23.08'],['2H24',-24,-3,'24.03'],['1H25',7,18,'24.08'],['2H25',20,12,'25.03'],['1H26',12,13,'25.08'],['2H26',32,29,'26.03'],['1H27',54,null,'26.08']];
 const key=A.put(W=>{const m=W<500,h=m?330:385,z=m?12.5:18,rm=m?4:150,u=m?'':'%',g=(W-10-rm)/9,x=i=>10+(i+.5)*g,bx=i=>x(i)-g*.22,ox=i=>x(i)+g*.27,TOP=m?32:40,y0=sc(-52,62,TOP,h-34),y=v=>v>62?TOP:y0(v),LNc=' class="ln"';let s='';
  s+=HL(8,y(0),W-rm,y(0),'#9fb0bd',1.5);
  K.forEach(([q,o,r,d],i)=>{if(N0(r)){s+=T(bx(i),y(0)-(m?8:12),'?',m?24:36,BL);return}const e=i==7,H=Math.abs(y(r)-y(0)),t=Math.min(y(0),y(r)),lb=pc(r)+u;s+=R(bx(i)-g*.27,t,g*.54,H,e?'none':BL,(e?` stroke="${BL}" stroke-width="2.5" stroke-dasharray="6 5"`:'')+dt(q+(e?' 증권사 예상':'')+row('매출 YoY',sg(r),BL)));
   s+=H>z*1.6?T(bx(i),i==1?y(r)-(m?7:10):t+H/2+z*.36,lb,m?12:16,e?BL:INK):T(bx(i),y(r)+z*1.15,lb,z,BL)});
  s+=PT(K.map((k,i)=>(i?'L':'M')+ox(i)+' '+y(k[1])).join(''),YL,m?3:4.5);
  /* 119%는 축 밖: 선을 끊는 표시 */
  {const p=.16,cx=ox(0)+(ox(1)-ox(0))*p,cy=TOP+(y(-39)-TOP)*p,w=m?9:14;s+=`<path d="M${cx-w} ${cy+4}L${cx+w} ${cy-6}L${cx+w} ${cy+2}L${cx-w} ${cy+12}Z" fill="${BG}"/>`+HL(cx-w,cy+4,cx+w,cy-6,YL,2)+HL(cx-w,cy+12,cx+w,cy+2,YL,2)}
  K.forEach(([q,o,r,d],i)=>{const yy=y(o),dn=[1,2,3,6].includes(i);s+=`<circle cx="${ox(i)}" cy="${yy}" r="${m?4.5:7}" fill="${YL}"${dt(d+' 발표'+row('수주잔고 YoY',sg(o),YL))}/>`;if(m||i<8)s+=T(ox(i)+(i==3?g*.1:i==6?g*.08:0),dn?yy+z*1.35:yy-(m?9:13),pc(o)+u,z,YL,'middle',800,LNc);s+=T(x(i),h-6,q,m?11:16,i>6?YL:'#fff','middle',700)});
  const lx=ox(1)-(m?6:20);s+=T(lx,TOP+4,'선: 수주잔고 YoY, 반기 전 발표',m?12.5:17,YL,'start')+T(lx,TOP+(m?22:30),'막대: 매출 YoY',m?12.5:17,BL,'start');
  if(!m)s+=T(ox(8)+14,y(54)-3,'수주잔고 YoY',17,YL,'start')+T(ox(8)+14,y(54)+19,'54%',21,YL,'start')+T(bx(8)+24,y(0)-10,'매출 YoY',17,BL,'start');
  return{s,h}});
 /* YoY 를 만든 몫(%p) 쌓은 막대 */
 const DEC=(lab,L,D,o={})=>A.put(W=>{const m=W<500,h=m?(o.hm||300):(o.h||340),n=lab.length,g=(W-10)/n,x=i=>5+(i+.5)*g,P=D.map(d=>d.reduce((a,v)=>a+Math.max(0,v||0),0)),N=D.map(d=>d.reduce((a,v)=>a+Math.min(0,v||0),0)),low=o.row?(m?40:50):(m?20:26),y=sc(Math.min(0,...N),Math.max(...P),m?22:30,h-low-6);let s='';
  D.forEach((d,i)=>{let p=0,q=0;d.forEach((v,j)=>{if(!v)return;const a=v>0?p:q,b=a+v;v>0?p=b:q=b;const t=Math.min(y(a),y(b)),H=Math.abs(y(a)-y(b)),tx=pc(v),fz=Math.min(m?12:17,H-1);s+=R(x(i)-g*.4,t,g*.8,H,L[j][1],dt(lab[i]+row(L[j][0],pc(v)+'%p',L[j][1])));if(fz>=8)s+=T(x(i),t+H/2+fz*.36,tx,fz,INK)});
   s+=T(x(i),y(p)-6,pc(o.tot?o.tot[i]:p+q)+'%',m?Math.min(13,g*.36):19,'#fff','middle',800,' class="ln"')+T(x(i),h-low+(m?14:20),lab[i],m?Math.min(12,g*.33):16,'#fff','middle',700);if(o.row)s+=N0(o.row[i])?'':T(x(i),h-4,pc(o.row[i])+'%',m?13:18,GN)});
  return{s:s+HL(5,y(0),W-5,y(0),'#9fb0bd',1.5),h}},L);
 const CO=[['코로나 약 주문',GR],['소분자',BL],['신흥 사업',YL]];
 const Y=['2019','2020','2021','2022','2023','2024','2025',"26.1~9월"],cv0=[0,0,1231,5910,2420,0,0],sm0=[2375,2911,3007,3343,4200,4571,4735],nw0=[86,237,398,996,1199,1226,1929],pv=[1792,40,1835];
 const an=Y.map((_,i)=>{if(i==7)return[0,(3465-3345)/46.3,(1923-1280)/46.3];const b=i?[3150,4639,10255,7825,5805][i-2]??0:0,base=[1835,2461,3150,4639,10255,7825,5805][i];return[(cv0[i]-(i?cv0[i-1]:0))/base*100,(sm0[i]-(i?sm0[i-1]:pv[0]))/base*100,(nw0[i]-(i?nw0[i-1]:pv[1]))/base*100]});
 const year=DEC(Y,CO,an,{h:370,hm:330,tot:[34,28,47,121,-24,-26,15,17],row:[null,null,8,27,24,7,15,null]});
 const qs=[36,37,38,39,40,41,42],qd=qs.map(i=>[(S.sm[i]-S.sm[i-4])/(S.sm[i-4]+S.nw[i-4])*100,(S.nw[i]-S.nw[i-4])/(S.sm[i-4]+S.nw[i-4])*100]);
 const quar=DEC(qs.map(ql),CO.slice(1),qd,{tot:qs.map(i=>(S.rev[i]/S.rev[i-4]-1)*100),h:300,hm:270});
 /* 선 차트: 끝에 이름과 값 */
 const LC=(W,lab,Q,o)=>{const m=W<500,h=m?280:330,z=m?12:16,rm=m?(o.rm||78):(o.r||150),l=m?18:28,n=lab.length,x=i=>l+i*(W-l-rm)/(n-1),av=Q.flatMap(q=>q[2]).filter(v=>!N0(v)),y=sc(o.lo??0,Math.max(...av),32,h-34),B=[],E=[];let s='';
  const st=Math.max(1,Math.ceil(n*(m?36:52)/(W-l-rm)));lab.forEach((t,i)=>{if((n-1-i)%st==0)s+=T(x(i),h-6,t,m?11.5:15,i==n-1?YL:'#fff','middle',700)});
  Q.forEach(([nm,c,V,dn])=>{const I=V.map((v,i)=>i).filter(i=>!N0(V[i])),e=I.at(-1);s+=PT(I.map((i,j)=>(j?'L':'M')+x(i)+' '+y(V[i])).join(''),c,m?3:4.5);I.forEach(i=>{s+=`<circle cx="${x(i)}" cy="${y(V[i])}" r="${m?3:5}" fill="${c}"${dt(lab[i]+row(nm,o.f(V[i])+(o.u||''),c))}/>`;if(i!=e&&(e-i)%1==0)B.push({x:x(i),y:y(V[i]),t:o.f(V[i]),c,dn})});E.push([x(e),y(V[e]),nm,o.f(V[e])+(o.u||''),c])});
  E.sort((a,b)=>a[1]-b[1]);for(let i=1;i<E.length;i++)E[i][1]=Math.max(E[i][1],E[i-1][1]+z*2.7);const ov=E.at(-1)[1]+z*1.5-(h-28);if(ov>0)for(let i=E.length-1,d=ov;i>=0&&d>0;i--){E[i][1]-=d;d=i?E[i-1][1]+z*2.7-E[i][1]:0}
  E.forEach(p=>s+=T(p[0]+(m?8:12),p[1],p[2],z,p[4],'start')+T(p[0]+(m?8:12),p[1]+z*1.2,p[3],z+2,p[4],'start'));return{s:s+labs(B.sort((a,b)=>a.x-b.x),m?11.5:14,7),h}};
 /* 신흥 사업 갈래: 화학 대분자와 나머지. 넓이 막대 */
 const NB=['2021','2022','2023','2024','2025','1H25','1H26'],CH=[156,373,406,460,1028,379,736],AL=[398,996,1199,1226,1929,756,1304],yo=[null,139,9,13,124,null,94];
 const cq=V=>V.map((v,i)=>{if(A.cur!='USD')return v*1e6;return A.cy(NB[i].length>4||i<5?NB[i]:'20'+NB[i].slice(2),v*1e6)}),C2=cq(CH),A2=cq(AL),U=A.u(A2);
 const br=A.put(W=>{const m=W<500,h=m?320:365,gp=m?12:26,pd=m?5:18,g=(W-gp-pd*4)/7,x=i=>pd+(i+.5)*g+(i>4?gp+pd*2:0),hd=m?26:36,bt=h-(m?48:62),y=sc(0,Math.max(...A2),hd+(m?24:32),bt),z=m?12:17,w1=g*5+pd*2;let s=R(0,0,w1,h,'#1b232c')+R(w1+gp,0,W-w1-gp,h,'#1b232c')+T(w1/2,m?19:26,'연간',m?14:19,'#fff')+T(w1+gp+(W-w1-gp)/2,m?19:26,'상반기',m?14:19,'#fff');
  NB.forEach((q,i)=>{const c=C2[i],a=A2[i];s+=R(x(i)-g*.4,y(c),g*.8,y(0)-y(c),YL,dt(q+row('펩타이드 등 화학 대분자',f(c/U[0])+' '+U[1],YL)))+R(x(i)-g*.4,y(a),g*.8,y(c)-y(a),GN,dt(q+row('항체·제제·임상 대행',f((a-c)/U[0])+' '+U[1],GN)));
   const H=y(0)-y(c),J=y(c)-y(a),fz=Math.min(z,H-1),fj=Math.min(z,J-1);if(fz>=8)s+=T(x(i),y(c)+H/2+fz*.36,f(c/U[0]),fz,INK);if(fj>=8)s+=T(x(i),y(a)+J/2+fj*.36,f((a-c)/U[0]),fj,INK);s+=T(x(i),y(a)-6,f(a/U[0]),z+1,'#fff')+T(x(i),bt+(m?16:22),q,m?12:16,'#fff','middle',700);if(!N0(yo[i]))s+=T(x(i),bt+(m?36:47),sg(yo[i]),m?12.5:18,YL)});return{s,h}},[['펩타이드 등 화학 대분자',YL],['항체·제제·임상 대행 등',GN]]);
 const HH=['1H18','2H18','1H19','2H19','1H20','2H20','1H21','2H21','1H22','2H22','1H23','2H23','1H24','2H24','1H25','2H25','1H26','3Q26'],gn=[56,64,65,61,61,55,44,37,43,28,34,21,20,23,30,30,33,null],gs=[45,44,43,44,46,44,45,45,47,51,56,56,47,49,48,46,48,null];
 const gpm=A.put(W=>LC(W,HH.slice(0,17),[['소분자',BL,gs.slice(0,17)],['신흥 사업',YL,gn.slice(0,17),1]],{f:pc,u:'%',lo:5}));
 const PY=['2021','2022','2023','2024','2025'],riv=A.put(W=>LC(W,PY,[['우시앱텍',BL,[null,null,482,806,1583]],['바켐',GN,[550,557,643,686,839]],['폴리펩타이드',PU,[333,295,347,364,441]],['아심켐',YL,[24,55,57,64,143],1]],{f:pc,rm:88,r:165}));
 return sec('약 성분 공정을 짜고 공장에서 대신 생산',A.old('biz','제약사의 약 성분을 대신 개발하고 만드는 회사'))
 +sec('소분자 정체 사이 신흥이 매출의 3분의 1로',box('사업별 분기 매출과 YoY',BU[1],brk))
 +sec('반년 전 잔고가 가리킨 매출 방향',A.key('반기 매출 YoY와 그 전에 발표한 수주잔고 YoY','%',key+'<div class="nt">2H26 매출은 증권사 예상. 26.08 잔고의 60%는 2027~28년 납품분, 22.08 잔고는 코로나 약 주문이 부풀림</div>','잔고 54% 증가가 1H27 매출로 바뀌면 가속 지속'))
 +sec('연간은 신흥, 3Q26은 낮은 기저의 소분자',box('총매출 YoY를 만든 사업별 몫, 연간','%p, 막대 위는 총매출 YoY',year+'<div class="nt" style="color:#6FB59A">초록: 코로나 약 주문을 뺀 매출 YoY(계산)</div>')+box('총매출 YoY를 만든 사업별 몫, 분기','%p, 막대 위는 총매출 YoY',quar,'3Q26 소분자 28% 증가는 1년 전 23% 감소한 기저 효과 포함, 환율 뺀 3Q26 매출 YoY 28%<br>고객별로는 1H26 증가가 전부 중국 고객, 3Q26은 24% 중 해외 고객이 21%p(누계로 계산)'))
 +sec('펩타이드 두 배, 그래도 우시앱텍의 11분의 1',box('신흥 사업 갈래별 매출',U[1]+', 노란 글씨는 화학 대분자 YoY',br)+box('GPM, 소분자와 신흥 사업, 반기','%',gpm)+box('펩타이드 위탁 생산 4사 연간 매출','mil USD',riv,'아심켐은 화학 대분자, 우시앱텍은 펩타이드·핵산 사업, 두 스위스 회사는 전체 매출. 연평균 환율로 계산')+who([['우시앱텍',BL,'중국 최대 신약 위탁 회사','펩타이드·핵산 매출 1H26 44% 증가','같은 비만약 성분, 미국 명단 위험은 더 큼'],['바켐',GN,'스위스의 펩타이드 전문 회사','2025년 매출 695 mil CHF, 15% 증가','중국 공장을 꺼리는 제약사의 대안'],['폴리펩타이드',PU,'스위스의 펩타이드 전문 회사','1H26 매출 237 mil EUR, 42% 증가','비만약 성분 대형 계약에서 경쟁'],['파마론',OR,'중국의 신약 연구·생산 위탁 회사','1~9월 매출 12.0 bil CNY, 생산 부문 32% 증가','소분자 임상·상업 생산에서 경쟁']]))
 +sec('4Q26 납품에 달린 올해 전망',A.old('now','4Q26 매출 YoY와 회사 전망'))
 +sec('실적보다 앞서 오른 PER, 석 달 새 후퇴',A.old('price','주가·영업이익·PER'))
 +A.why()};

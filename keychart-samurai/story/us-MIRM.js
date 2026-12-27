/* 미럼: 가려움 약 리브말리의 미국 확대, 빌베이와 분기 매출 비교, 다음 약 허가 일정 */
PG['us:MIRM']=A=>{const S=A.S,X=A.o.hx,LN=' class="ln"',RD='#FF6B5B',sec=(t,b)=>`<div class="sec">${t}</div>`+b,box=(h,u,b)=>`<section><h2>${h}${u?` <small>(${u})</small>`:''}</h2>${b}</section>`,nt=t=>`<div class="nt">${t}</div>`,mi=v=>N0(v)?0:v/1e6,nf=v=>v<10?f(v):pc(v),dot=(x,y,r,c,o)=>`<circle cx="${x}" cy="${y}" r="${r}" fill="${o?'#0f1419':c}" stroke="${c}" stroke-width="2.5"/>`,dash=(x,y,w,h,c,t='')=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${c}" fill-opacity=".18" stroke="${c}" stroke-width="2.5" stroke-dasharray="7 5"${t}/>`,E0=qi('3Q26');
 /* 100을 팔면 쓰는 돈 + 병별 환자 중 지금 쓰는 비율 */
 const CO=[['약 원가',15,GR],['판매·관리',38,GN],['연구개발',50,BL],['인수 연구비',7,PU],['주식보상·상각',22,'#C9A227']];
 const PTN=[['알라질, 미국','치료 대상 1,000~1,200명',1100,52,'절반 조금 넘게 사용',YL],['PFIC, 미국','아이 약 500명, 어른 2,000명 이상',2500,10,'10% 이하 사용',YL],['담도폐쇄증 등, 미국','약 1,000명, 3상 성공',1000,0,'27년 상반기 신청',BL],['PSC, 미국','가려운 환자 약 2만 명',20000,0,'27년 상반기 신청, 허가된 약 없음',BL]];
 const biz2=A.put(W=>{const m=W<500,h=m?470:408,L=4,E=W-4,w=E-L,k=w/132;let s='',y=m?18:22,x=L;
  y=0;s+=R(L,y,100*k,m?28:34,YL)+T(L+50*k,y+(m?20:24),'매출 100',m?14:18,INK);
  y+=m?52:62;s+=T(L,y,'쓴 돈 132, 이 가운데 22는 현금이 안 나가는 비용',m?14:18,'#fff','start');y+=m?6:8;
  CO.forEach(([n,v,c],i)=>{const ww=v*k;s+=R(x,y,ww-1.5,m?28:34,c)+T(x+ww/2,y+(m?20:24),v,m?14:18,INK);if(!m)s+=T(i==3?x+ww/2-8:x+ww/2+(i==4?6:0),y+58,n,16,c,'middle');x+=ww});
  if(m){let a=L;y+=46;CO.forEach(([n,v,c],i)=>{if(i==3){a=L;y+=19}s+=T(a,y,n+' '+v,13,c,'start');a+=n.length*13+40})}else y+=58;
  y+=m?34:44;s+=T(L,y,'병별 환자와 지금 약을 쓰는 비율',m?14:18,'#fff','start');y+=m?8:12;
  PTN.forEach(([n,d,,p,t,c])=>{const bh=m?13:17,lx=m?L:L+190;if(m){s+=T(L,y+15,n,13.5,c,'start')+T(E,y+15,d,12,'#fff','end');y+=21;}else s+=T(L,y+bh+4,n,17,c,'start')+T(E,y+bh+4,t,16.5,c,'end')+T(E-560,y+bh+4,d,16,'#fff','start');
   const bw=m?w-(150):E-580-lx;s+=`<rect x="${lx}" y="${y+(m?0:3)}" width="${bw}" height="${bh}" fill="#33424f"/>`+(p?R(lx,y+(m?0:3),bw*p/100,bh,c):'');if(m){s+=T(E,y+11.5,t.split(',')[0],11.5,c,'end');y+=bh+9}else y+=bh+18});
  return{s,h:Math.ceil(y+(m?2:0))}});
 /* 제품별 매출 + YoY */
 const b0=qi('1Q23'),PN=[['리브말리',YL],['담즙산 약',GN],['기술료',GR]],V3=i=>[mi(S.liv[i]),mi(S.bam[i]),mi(S.lic[i])],yo=(V,i)=>N0(V[i])||!(V[i-4]>0)?null:(V[i]/V[i-4]-1)*100;
 const rv=A.put((W,off)=>{const m=W<500,a=m?qi('1Q24'):b0,n=E0-a+1,rm=m?56:92,g=(W-rm-4)/n,x=i=>4+g*(i-a+.5),w=g*.82,z=m?11:16,t=m?40:48,b=m?204:246,h=m?404:476,xb=b+(m?17:23),t2=xb+(m?44:52),b2=h-(m?16:20),y=sc(0,190,t,b),yy=sc(10,85,t2,b2);let s='';
  s+=T(4,m?14:18,'분기 매출',m?13:18,'#fff','start')+T(4,xb+(m?22:30),'YoY (%)',m?13:18,'#fff','start');
  for(let i=a;i<=E0;i++){const v=V3(i);let u=b;v.forEach((q,j)=>{if(!q||off.has(PN[j][0]))return;const H=b-y(q);u-=H;s+=R(x(i)-w/2,u,w,Math.max(1,H-1),PN[j][1],dt(ql(i)+row(PN[j][0],nf(q)+' mil USD',PN[j][1])));if(H>(m?14:18))s+=T(x(i),u+H/2+(m?4:6),nf(q),z,INK)});if(!off.size)s+=T(x(i),u-(m?5:8),pc(v[0]+v[1]+v[2]),m?12:17.5,'#fff');if(!m||(E0-i)%2==0)s+=T(x(i),xb,ql(i),m?11:15,'#fff','middle',700)}
  const L=[[S.liv,YL,'리브말리',qi('3Q24')],[S.bam,GN,'담즙산 약',qi('4Q24')]].filter(q=>!off.has(q[2]));
  L.forEach(([V,c,nm,s0])=>{const I=[];for(let i=Math.max(a,s0);i<=E0;i++)I.push(i);s+=PT('M'+I.map(i=>x(i)+' '+yy(yo(V,i))).join('L'),c,m?2.8:4);I.forEach(i=>{const v=yo(V,i);s+=dot(x(i),yy(v),m?2.5:4,c)+(i<E0?T(x(i),yy(v)+(c==YL?-(m?8:12):(m?16:22)),pc(v)+'%',z,c,'middle',800,LN):T(x(i)+(m?7:11),yy(v)-(m?2:3)-(c==YL?(m?5:12):0),pc(v)+'%',m?13:19,c,'start')+T(x(i)+(m?7:11),yy(v)+(m?12:16)-(c==YL?(m?5:12):0),nm,m?11.5:16.5,c,'start'))})});
  return{s:s+HL(4,b,W-rm,b,'#fff',1.5),h}},PN);
 /* 키차트: 미국·해외 리브말리 매출과 미국 YoY */
 const c0=qi('4Q23'),KN=[['미국',YL],['해외',BL]];
 const key=A.put((W,off)=>{const m=W<500,n=X.us.length,rm=m?46:84,g=(W-rm-4)/n,x=i=>4+g*(i+.5),w=g*.82,z=m?11.5:18,ty=m?46:54,t1=m?132:158,t=m?176:206,b=(m?400:470)-(m?22:28),h=b+(m?22:28),y=sc(0,133,t,b),yy=sc(10,170,ty,t1);let s='';
  s+=T(4,m?14:18,'YoY',m?13:18,'#fff','start');
  [[X.us,YL,'미국'],[X.ex,BL,'해외']].filter(q=>!off.has(q[2])).forEach(([V,c,nm])=>{const P=[4,5,6,7,8,9,10,11],q=i=>(V[i]/V[i-4]-1)*100;s+=PT('M'+P.map(i=>x(i)+' '+yy(q(i))).join('L'),c,m?3:4.5);P.forEach(i=>{const up=c==BL?i<8:i>=8;s+=dot(x(i),yy(q(i)),m?3:4.5,c)+(i<11?T(x(i),yy(q(i))+(up?-(m?8:12):(m?17:23)),pc(q(i))+'%',z,c,'middle',800,LN):T(x(i)+(m?7:12),yy(q(i))+(m?4:6),pc(q(i))+'%',m?15:22,c,'start'))})});
  X.us.forEach((v,i)=>{const e=X.ex[i];let u=b;[[v,YL,'미국'],[e,BL,'해외']].forEach(([q,c,nm])=>{if(off.has(nm))return;const H=b-y(q);u-=H;s+=R(x(i)-w/2,u,w,H-1,c,dt(ql(c0+i)+row(nm,'약 '+pc(q)+' mil USD',c)));if(H>(m?14:19))s+=T(x(i),u+H/2+(m?4:6),pc(q),z,INK)});if(!off.size)s+=T(x(i),u-(m?5:8),pc(v+e),m?12:19,'#fff');if(!m||i%2)s+=T(x(i),h-5,ql(c0+i),m?11.5:16.5,'#fff','middle',700)});
  return{s:s+HL(4,b,W-rm,b,'#fff',1.5),h}},KN);
 /* 매출 YoY 를 제품별 %p 로 나누고 증권사 예상 세 분기를 이음 */
 const FW=A.c.fw||[],RF=S.rev.slice(0,E0+1);FW.forEach((v,k)=>RF[E0+1+k]=v);
 const pp=A.put(W=>{const m=W<500,a=qi(m?'3Q24':'4Q23'),e=E0+FW.length,n=e-a+1,g=(W-8)/n,x=i=>4+g*(i-a+.5),w=g*.8,z=m?11:16.5,t=m?34:40,h=m?300:360,b=h-(m?20:26),mx=Math.max(...Array(n).fill(0).map((_,j)=>yo(RF,a+j)||0)),y=sc(0,mx*1.04,t,b);let s='';
  for(let i=a;i<=e;i++){const Y=yo(RF,i),q=ql(i);if(i<=E0){const B=RF[i-4],P=[[S.liv,YL,'리브말리'],[S.bam,GN,'담즙산 약']].map(([V,c,nm])=>[((V[i]||0)-(V[i-4]||0))/B*100,c,nm]);let u=b;P.forEach(([v,c,nm])=>{const H=b-y(Math.max(0,v));u-=H;s+=R(x(i)-w/2,u,w,Math.max(0,H-1),c,dt(q+row(nm,'+'+pc(v)+'%p',c)));if(H>(m?14:19))s+=T(x(i),u+H/2+(m?4:6),pc(v),z,INK)});s+=T(x(i),Math.min(u,y(Y))-(m?6:9),pc(Y)+'%',m?12.5:19,'#fff')}
   else s+=dash(x(i)-w/2,y(Y),w,b-y(Y),BL,dt(q+row('증권사 예상 YoY',pc(Y)+'%',BL)))+T(x(i),y(Y)-(m?6:9),pc(Y)+'%',m?12.5:19,BL);
   if(!m||(e-i)%2==0)s+=T(x(i),h-5,q,m?11:15.5,i>E0?BL:'#fff','middle',700)}
  return{s:s+HL(4,b,W-4,b,'#fff',1.5),h}},[['리브말리',YL],['담즙산 약',GN],['증권사 예상',BL]]);
 /* 리브말리와 빌베이 분기 매출 */
 const v0=qi('1Q24'),LV=X.byl.map((_,i)=>mi(S.liv[v0+i])),BY=X.byl.map((v,i)=>v*X.eur[i]);
 const cmp=A.put(W=>{const m=W<500,n=LV.length,rm=m?84:150,g=(W-rm-(m?14:24))/(n-1),x=i=>(m?14:24)+g*i,h=m?250:264,t=28,b=h-(m?22:28),y=sc(0,140,t,b),z=m?11:16.5;let s='';
  [[LV,YL,'리브말리'],[BY,RD,'빌베이']].forEach(([V,c,nm],j)=>{s+=PT('M'+V.map((v,i)=>x(i)+' '+y(v)).join('L'),c,m?3:4.5);V.forEach((v,i)=>{s+=`<circle cx="${x(i)}" cy="${y(v)}" r="${m?3:4.5}" fill="${c}"${dt(ql(v0+i)+row(nm,pc(v)+' mil USD',c))}/>`;if(i<n-1&&(!m||i%2==0))s+=T(x(i),y(v)+(j?(m?17:24):-(m?8:12)),pc(v),z,c,'middle',800,LN)});
   const Y=pc((V[n-1]/V[n-5]-1)*100);s+=T(x(n-1)+(m?7:12),y(V[n-1])+(m?0:2),nm+' '+pc(V[n-1]),m?12.5:19,c,'start')+T(x(n-1)+(m?7:12),y(V[n-1])+(m?15:23),'YoY '+Y+'%',m?12:17,c,'start')});
  LV.forEach((_,i)=>{if(!m||i%2==0)s+=T(x(i),h-5,ql(v0+i),m?11:15.5,'#fff','middle',700)});
  return{s:s+HL(4,b,W-rm+8,b,'#6b7a87',1.5),h}});
 /* 회사 × 병 격자 */
 const CC=[['미럼','미국',YL],['입센','프랑스',RD],['알파시그마','이탈리아',OR],['길리어드','미국',BL],['리제네론','미국',PU]],GRD=[['알라질 가려움',['○','80% 이상'],['○','나머지']],['PFIC 가려움',['○','약 절반'],['○','약 절반']],['담도폐쇄증 등',['△','27 신청'],['×','3상 실패']],['PBC 가려움',['△','27 결과'],0,['○','26.03 허가']],['PSC 가려움',['△','27 신청'],0,0],['D형 간염',['△','27 신청'],0,0,['○','26.05 허가']],['뼈 희귀병 FOP',['○','12세 이상'],['○','소호노스'],0,0,['○','26.08 성인']]];
 const SZ=['3Q26 매출 186','빌베이 79','리나보이','헵클루덱스','파사트루'];
 const gd=A.put(W=>{const m=W<500,l=m?74:176,g=(W-l-4)/5,x=i=>l+g*(i+.5),t=m?70:84,rh=m?37:39,h=t+rh*7+4;let s='';
  CC.forEach(([n,na,c],i)=>s+=T(x(i),m?14:20,n,m?11.5:19,c)+T(x(i),m?30:43,na,m?11:16,'#fff')+T(x(i),m?47:66,m?SZ[i].replace('3Q26 매출 ','매출 '):SZ[i],m?10.5:16,c,'middle',700));
  GRD.forEach(([n,...Q],r)=>{const y=t+rh*r;s+=HL(4,y,W-4,y,'#33414d',1.2)+T(4,y+rh*.62,m?n.replace(' 가려움','').replace('뼈 희귀병 ',''):n,m?11.5:18,'#fff','start');for(let i=0;i<5;i++){const v=Q[i];if(!v){s+=T(x(i),y+rh*.62,'×',m?13:17,'#5b6b78');continue}const c=v[0]=='×'?'#8A97A3':CC[i][2];s+=m?T(x(i),y+15,v[0],15,c)+T(x(i),y+30,v[1],10.5,c,'middle',700):T(x(i)-g*.27,y+rh*.66,v[0],21,c)+T(x(i)-g*.27+16,y+rh*.64,v[1],16,c,'start',700)}});
  return{s,h}});
 const who=L=>`<div class="who">${L.map(w=>`<div style="--c:${w[1]}"><b>${w[0]}</b><i>${w[2]}</i><p>${w[3]}</p><p>${w[4]}</p></div>`).join('')}</div>`;
 /* 약별 일정 */
 const D=(a,mo=1,d=1)=>a+(mo-1)/12+(d-1)/365,now=D(2026,12,27),RW=[
  ['리브말리','알라질·PFIC, 판매 중',YL,D(2025,9),[[D(2026,10,12),'26.10 새 병 3상 성공'],[D(2027,4),'27년 상반기 신청']],null],
  ['아테브리오즈','FOP, 근육이 뼈로 굳는 병',GN,D(2026,10),[[D(2026,9,26),'26.09 허가'],[D(2027,4),'27년 상반기 6~12세 신청']],null],
  ['볼릭시바트','PSC 가려움, 약 2만 명',BL,null,[[D(2026,5,4),'26.05 성공'],[D(2026,7,20),'26.07 FDA 3상 권고'],[D(2027,4),'27년 상반기 신청']],null],
  ['볼릭시바트','PBC 가려움, 약 5만 명',BL,null,[[D(2027,2,15),'27년 1분기 임상 결과']],null],
  ['브렐로비투그','D형 간염 주사약',OR,null,[[D(2026,9,28),'26.09, 26.11 3상 둘 성공'],[D(2027,4),'27년 상반기 신청'],[D(2027,11),'4분기 출시 가능']],D(2027,10)]];
 const tl=A.put(W=>{const m=W<500,h=m?420:408,l=m?6:216,a=2026.2,e=2028,x=v=>l+(v-a)/(e-a)*(W-l-6),t=m?24:30,b=h-(m?22:28),g=(b-t)/5,H=m?11:15;let s='';
  s+=HL(x(2027),t,x(2027),b,'#33414d',1.5);[[2026.6,'2026년'],[2027.5,'2027년']].forEach(([v,n])=>s+=T(x(v),h-5,n,m?12:16.5,'#fff','middle',700));
  s+=HL(x(now),t-4,x(now),b,'#fff',2,'3 4');RW.forEach(([n,d,c,st,M,fu],i)=>{const y=t+g*i+(m?g*.42:g*.62);if(m)s+=T(l,y-11,n,13,c,'start',800,LN)+T(W-6,y-11,d,11.5,'#fff','end',700,LN);else s+=T(4,y-8,n,19.5,c,'start')+T(4,y+15,d,16,'#fff','start');
   if(st){const z=Math.max(a,st);s+=R(x(z),y-H/2,x(now)-x(z),H,c)+dash(x(now),y-H/2,x(e)-x(now),H,c)}else{s+=HL(x(M[0][0]),y,x(fu||e),y,c,3,'3 5');if(fu)s+=dash(x(fu),y-H/2,x(e)-x(fu),H,c)}
   M.forEach(([v,tx],j)=>{const last=j&&j==M.length-1&&M.length>2&&i==4,mid=m&&M.length>2&&j==1;s+=dot(x(v),y,m?6:9,c,v>now)+T(last?W-6:x(v)+(m?-4:-6),y+(mid&&i==2?33:mid?33:m?20:-14),tx,m?11:16,'#fff',last?'end':'start',800,LN)})});
  return{s:s+T(x(now),m?14:18,'26.12.27',m?12:16,'#fff'),h}});
 /* 인수 연구비를 뺀 영업이익 */
 const OX=X.op2,IP=X.ip,o0=qi('1Q25'),opc=A.put(W=>{const m=W<500,g=(W-8)/7,x=i=>4+g*(i+.5),w=g*.7,h=m?270:300,t=m?40:50,b=h-(m?66:78),y=sc(-68,8,t,b),z=m?12.5:19;let s=T(4,m?14:18,'영업이익, 인수 연구비 제외',m?13:18,BL,'start');
  OX.forEach((v,i)=>{const p=v>0;s+=R(x(i)-w/2,p?y(v):y(0),w,Math.max(1,Math.abs(y(v)-y(0))),p?GN:BL,dt(ql(o0+i)+row('영업이익, 인수 연구비 제외',f(v)+' mil USD',BL)+row('인수 연구비',f(IP[i])+' mil USD',OR)))+T(x(i),p?y(v)-(m?5:8):y(v)+(m?16:22),nf(Math.abs(v)).replace(/^/,p?'':'-'),z,p?GN:BL)+T(x(i),h-(m?22:28),IP[i]?nf(IP[i]):'0',z,OR)+T(x(i),h-4,ql(o0+i),m?11.5:16,'#fff','middle',700)});
  return{s:s+HL(4,y(0),W-4,y(0),'#fff',1.5)+T(4,h-(m?41:50),'따로 뺀 인수 연구비',m?13:18,OR,'start'),h}});
 return sec('먹는 가려움 약을 전 세계에 직접 파는 회사',A.old('biz','담즙이 막혀 온몸이 가려운 희귀병의 약')+box('3Q26 매출 100의 쓰임과 병별 환자 수','',biz2))
 +sec('매출의 72%가 리브말리, YoY 45%',box('제품별 분기 매출과 YoY','mil USD',rv+nt('담즙산 약은 몸에서 담즙산을 못 만드는 병의 콜밤과 희귀 지방 대사병의 씨텍슬리. 2023년 8월 트래비어에서 인수')))
 +sec('미국 매출이 1년 만에 64에서 100으로',A.key('리브말리 미국·해외 분기 매출과 YoY','mil USD',key,'실적 발표 뒤 10% 넘게 오른 두 번 모두 매출 예상 상회와 전망 인상')+box('매출 YoY를 제품별로 나눔, 4Q26부터 증권사 예상','%p',pp+nt('4Q23~3Q24의 담즙산 약 몫은 인수 효과. 올해 예상 38%, 내년 예상 22%. 회사는 내년에도 분기마다 10~15 mil USD 증가를 제시')))
 +sec('가려움 약의 맞상대는 입센 빌베이 하나',box('리브말리와 빌베이 분기 매출, 전 세계','mil USD',cmp)+box('병마다 부딪히는 회사, 미국 기준','○ 판매, △ 준비, × 없음',gd)+who([['빌베이',RD,'입센, 가려움 약 직접 경쟁','같은 방식의 먹는 약. 알라질과 PFIC에서 의사가 둘 중 하나를 선택','26년 7월 담도폐쇄증 3상 실패'],['리나보이',OR,'알파시그마, PBC 가려움','GSK에서 권리를 산 먹는 약, 26년 3월 미국 허가. 매출 공개 자료 없음','위약 대비 가려움 0.7점 감소, 볼릭시바트 중간 결과는 2.5점'],['헵클루덱스',BL,'길리어드, D형 간염 주사약','26년 5월 미국 첫 허가. 유럽은 2020년부터 판매','비어도 새 주사약 3상 성공, 경쟁사 추가 가능'],['리브델지·아이커보',GR,'직접 경쟁이 아닌 PBC 약','길리어드와 입센의 약. 간 손상을 늦추는 치료','볼릭시바트는 가려움을 줄이는 약, 허가 목적이 다름']]))
 +sec('2027년 상반기에 허가 신청 네 건',box('약별 임상·허가·출시 일정','',tl+nt('볼릭시바트 PSC 임상은 위약 대비 가려움 1.64점 감소. FDA는 3상 추가를 권고, 회사는 지금 자료로 신청 예정. 리브말리 복제약 소송 재판은 2028년 9월 18일')))
 +sec('4Q26, 분기 증가액 10이 기준',A.old('now','4Q26'))
 +sec('1Q26 영업손실 789 중 726은 인수 비용',box('분기 영업이익과 인수 연구비','mil USD',opc+nt('1Q26은 D형 간염 약을 가진 블루제이 인수, 2Q26은 FOP 약 도입금. 1Q26에는 인수에 따른 일회성 주식보상 35도 포함'))+A.old('price','주가·매출·PSR'))
 +A.why()};

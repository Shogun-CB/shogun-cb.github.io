PG['jp:7716']=A=>{
const{S,c,o}=A,sec=(t,b)=>`<div class="sec">${t}</div>`+b,box=(h,u,b)=>`<section><h2>${h}${u?` <small>(${u})</small>`:''}</h2>${b}</section>`,who=L=>`<div class="who">${L.map(w=>`<div style="--c:${w[1]}"><b>${w[0]}</b><i>${w[2]}</i>${w.slice(3).map(p=>`<p>${p}</p>`).join('')}</div>`).join('')}</div>`,nt=t=>`<div class="nt">${t}</div>`,num=(v,n=0)=>(+v).toLocaleString('en-US',{maximumFractionDigits:n});
 const RV=A.cv(S.rev),rt=v=>v;
 /* 키차트: 전체 OPM 과 의자를 뺀 OPM 의 간격 */
 const e=A.li(S.opm),i0=qi('1Q24'),rest=S.rev.map((v,i)=>N0(S.dco[i])||N0(S.dci[i])?null:(S.op[i]-S.dco[i])/(v-S.dci[i])*100),tot=S.opm;
 const key=A.qt({n:e+1,a0:qi('1Q21'),lg:[],draw:(a,b,W,off)=>{const g=grd(W,a,b),h=g.m?290:335,y=sc(8,Math.max(...cut(tot,g)),g.m?42:52,h-22),z=g.m?11.5:fit(18,g.sw,['34%']),zn=g.m?12.5:19;let s='',u='',d='';const p0=Math.max(a,i0);for(let i=p0;i<=b;i++){u+=(u?'L':'M')+g.x(i)+' '+y(rest[i]);d='L'+g.x(i)+' '+y(tot[i])+d}if(u)s+=PT(u+d+'Z','none',0,OR,.35);
  const ln1=(V,c,k0)=>{let q='';for(let i=Math.max(a,k0);i<=b;i++)if(!N0(V[i]))q+=(q?'L':'M')+g.x(i)+' '+y(V[i]);s+=PT(q,c,g.m?3.5:5)};ln1(tot,YL,a);ln1(rest,BL,i0);
  for(let i=a;i<=b;i++){const t=tot[i],r=rest[i],hid=g.m&&g.sw<24&&(b-i)%2&&i!=qi('4Q23');s+=(i==b||hid?'':T(g.x(i),y(t)+(N0(r)?-(g.m?8:11):z+(g.m?4:7)),pct(t),z,YL,'middle',800,' class="ln"'))+(N0(r)||hid?'':T(g.x(i),y(r)-(g.m?8:11),pct(r),z,BL,'middle',800,' class="ln"'))+`<circle cx="${g.x(i)}" cy="${y(t)}" r="${g.m?3:5}" fill="${YL}"/>`}
  s+=T(W-4,y(Math.max(rest[b],rest[b-1],rest[b-2]))-(g.m?26:36),'의자를 뺀 OPM',zn,BL,'end')+T(W-4,y(tot[b])+(g.m?22:32),pct(tot[b]),z+1,YL,'end',800,' class="ln"')+T(W-4,y(tot[b-1])+(g.m?40:58),'전체 OPM',zn,YL,'end');
  const j=qi('4Q24');if(a<=j&&b>=j)s+=T(g.x(j),y(tot[j])+(g.m?42:62),'의자가 깎은 폭',g.m?13:20,OR);
  return{s,h,tip:i=>ql(i)+row('전체 OPM',pct(tot[i]),YL)+(N0(rest[i])?'':row('의자를 뺀 OPM',pct(rest[i]),BL)+row('의자 OPM',pct(S.dcm[i]),OR))}}});
 /* 외과: 분기 매출과 YoY */
 /* 같은 날짜 축에 위아래 두 칸. 각 칸 = [이름, 색, 값, 글자로, 'bar'|'line'] */
 const P2=(q,TP,BT)=>A.qt({n:q.n,a0:q.a0,lg:[],draw:(a,b,W)=>{const m=W<500,R0=m?q.rm||78:q.r||132,g=grd(W-R0,a,b),z=m?12:15,Z=m?13:18,H1=m?q.h1m||120:q.h1||150,H2=m?q.h2m||100:q.h2||120,gp=m?30:34;let s='';
  const pan=([nm,c,V,F,kd],y0,H)=>{const C=[];for(let i=a;i<=b;i++)if(!N0(V[i]))C.push(V[i]);const lo=Math.min(0,...C),y=sc(lo,Math.max(...C),y0+z*1.5,y0+H-(lo<0?z+6:0)),wd=Math.max(...C.map(v=>F(v).length))*z*.6,st=Math.max(1,Math.ceil((wd+3)/g.sw));let d='',l=0,t='';
   s+=HL(6,y(0),W-R0,y(0),'#8A97A3',1.5);for(let i=a;i<=b;i++){const v=V[i];if(N0(v)){l=0;continue}const x=g.x(i),Y=y(v);if(kd=='bar')s+=HB(i,x-g.sw*.42,Math.min(Y,y(0)),g.sw*.84,Math.max(1,Math.abs(Y-y(0))),c);else{d+=(l?'L':'M')+x+' '+Y;l=1}if(i!=b&&(b-i)%st==0)t+=T(Math.max(wd/2,x),v<0?Y+z+4:Y-(kd=='bar'?5:9),F(v),z,c,'middle',800,' class="ln"');if(kd!='bar')t+=`<circle cx="${x}" cy="${Y}" r="${i==b?(m?5:7):m?2.5:4}" fill="${c}"/>`}
   if(d)s+=PT(d,c,m?3:4);const e=Math.min(y0+H-Z*1.3,Math.max(y0+Z,y(V[b])+2)),X=W-R0+(m?5:8);s+=t+T(X,e,nm,Z,c,'start')+T(X,e+Z*1.35,F(V[b]),Z+4,c,'start')};
  pan(TP,0,H1);pan(BT,H1+gp,H2);return{s,h:H1+gp+H2+4,R:R0,tip:i=>ql(i)+[TP,BT].map(p=>N0(p[2][i])?'':row(p[0],p[3](p[2][i])+(p[5]||''),p[1])).join('')}}});
 const SU=A.cv(S.sur),US=A.u(SU),heat=P2({n:A.li(SU)+1,a0:qi('1Q22'),r:112,rm:70},['외과 매출',YL,SU.map(v=>N0(v)?null:v/US[0]),v=>v.toFixed(1),'bar',' '+US[1]],['YoY',GN,S.sury.map(v=>N0(v)?null:v),v=>(v<0?'−':'+')+pc(Math.abs(v))+'%','bar']);
 /* 달러 환산 매출, 2017 = 100 */
 const yr=y=>[0,1,2,3].reduce((t,q)=>{const i=(y-2016)*4+q;return t+S.rev[i]/S.fxq[i]},0),Y0=[2017,2018,2019,2020,2021,2022,2023,2024,2025],NK=Y0.map(y=>yr(y)/yr(2017)*100),DS=[3993,3986,4022,3339,4231,3922,3965,3793,3680].map(v=>v/39.93),EN=[2811,2845,2285,1929,2509,2569,2567,2511,2720].map(v=>v/28.11);
 const LN=' class="ln"';
 const LC=(W,lab,Q,o)=>{const m=W<500,h=m?(o.hm||270):(o.h||330),z=m?12:16,rm=m?(o.rm||84):(o.r||150),l=m?16:26,n=lab.length,x=i=>l+i*(W-l-rm)/(n-1),av=Q.flatMap(q=>q[2]).filter(v=>!N0(v)),hi=Math.max(...av,o.hi??-1e18),lo=Math.min(...av,o.lo??0),y=sc(lo,hi,30,h-32),F=o.f,B=[],E=[];let s=o.bg?o.bg(x,y,m):'';
  if(o.zero!=null)s+=HL(l-6,y(o.zero),W-rm+8,y(o.zero),'#8A97A3',1.5,'5 5');
  const st=Math.max(1,Math.ceil(n*(m?38:46)/(W-l-rm)));lab.forEach((t,i)=>{if((n-1-i)%st==0)s+=T(x(i),h-6,t,z-(m?1:0),i==n-1?YL:'#fff','middle',700)});
  Q.forEach(([nm,c,V,op={}])=>{const I=V.map((v,i)=>i).filter(i=>!N0(V[i])),e=I.at(-1);s+=PT(I.map((i,j)=>(j?'L':'M')+x(i)+' '+y(V[i])).join(''),c,m?3:4.5);
   I.forEach(i=>{const est=op.est===i;s+=`<circle cx="${x(i)}" cy="${y(V[i])}" r="${m?(n>12?2.5:4):(n>16?4:6)}" fill="${est?'#0f1419':c}" stroke="${c}" stroke-width="2"${dt(lab[i]+(est?' 전망':'')+row(nm,F(V[i])+(o.u||''),c))}/>`;const lb=op.lb&&op.lb.find(p=>p[0]==i);if(op.lb?lb:i!=e&&!(op.s0&&i==I[0])&&(e-i)%(st>1&&m?st:Math.max(1,Math.ceil(n*30/(W-l-rm))))==0){const p=V[i-1],q=V[i+1];B.push({x:x(i)+(op.dx||0)*(m?.6:1),y:y(V[i]),t:F(V[i]),c,dn:lb?lb[1]:op.dn||(!N0(p)&&!N0(q)&&V[i]<=q&&V[i]<=p)})}});if(op.left)s+=T(x(e)-10,y(V[e])-z*1.5,nm+' '+F(V[e]),z+1,c,'end');else E.push([x(e),y(V[e]),nm,F(V[e]),c,0,op.dy])});
  E.sort((a,b)=>a[1]-b[1]);const gp=z*2.7;E.forEach((p,i)=>{p[5]=Math.max(p[1]-z*.2,i?E[i-1][5]+gp:z+4)+(p[6]||0)});let ov=(E.at(-1)[5]+z*1.4)-(h-30);if(ov>0)for(let i=E.length-1;i>=0;i--){E[i][5]-=ov;ov=i?Math.max(0,E[i-1][5]+gp-E[i][5]):0}
  E.forEach(p=>s+=T(p[0]+(m?8:12),p[5],p[2],z,p[4],'start')+T(p[0]+(m?8:12),p[5]+z*1.2,p[3],z+3,p[4],'start'));
  return{s:s+labs(B.sort((a,b)=>a.x-b.x),m?11.5:15,7),h}};
 const idx=A.put(W=>LC(W,Y0.map(String),[['나카니시',YL,NK,{lb:[1,2,3,4,5,6,7].map(i=>[i,0])}],['엔비스타',BL,EN,{lb:[2,3,4,5,6,7].map(i=>[i,1])}],['덴츠플라이',OR,DS,{lb:[[0,1],[2,1],[3,1],[4,0],[6,0],[7,0]]}]],{f:pc,h:340,hm:300,lo:60}));
 return sec('이를 깎는 드릴의 부품까지 직접 제작',A.old('biz','치과 드릴을 만들어 파는 세계 1위 회사'))
 +sec('드릴이 절반 이상, 의자가 넷 중 하나',A.old('brk'))
 +sec('3년 만에 사라진 간격, 이번엔 관세 환급 덕',A.key('전체 OPM과 의자 사업을 뺀 OPM','분기, %',key+nt('의자 = 2023년 인수한 미국 디시아이. 3Q26은 한 번뿐인 미국 관세 환급 포함'),'환급이 빠진 4Q26, 의자 OPM이 8% 위면 간격 축소 지속'))
 +sec('외과 드릴, 4년 새 세 배 가까이 증가',box('외과 드릴 분기 매출과 YoY',US[1],heat))
 +sec('경쟁사 매출은 제자리, 나카니시만 증가',box('연간 매출 지수, 달러 환산','2017 = 100',idx+nt('나카니시는 2023년 의자 회사 인수분 포함'))+box('치과 장비를 두고 겨루는 회사','',who([['덴츠플라이 시로나',OR,'미국 치과 재료·장비 종합 회사','2025년 매출 3.7 bil USD, 2017년보다 8% 감소','드릴과 의자 모두 판매, 치과 한 곳에 전부 묶어 공급'],['엔비스타',BL,'독일 드릴 회사 카보를 가진 미국 회사','2025년 매출 2.7 bil USD','유럽·미국의 비싼 드릴에서 맞붙음'],['더블유앤에이치',PU,'오스트리아 가족 회사','직원 약 1,300명, 130여 개국 판매','치과 드릴과 외과 드릴 둘 다 겹침'],['에이덱',GN,'미국 치과 의자 회사','직원 1,300명 이상, 오리건 공장','디시아이가 뒤쫓는 미국 의자 시장의 강자']])))
 +sec('4Q26 OPM은 절반으로, 환급과 선주문이 빠짐',A.old('now','매출 YoY·OPM과 4Q26 회사 전망'))
 +sec('이익 증가를 따라 오른 주가',A.old('price','주가·영업이익·PER'))
 +A.why()};

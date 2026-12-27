PG['jp:7716']=A=>{
const{S,c,o}=A,sec=(t,b)=>`<div class="sec">${t}</div>`+b,box=(h,u,b)=>`<section><h2>${h}${u?` <small>(${u})</small>`:''}</h2>${b}</section>`,who=L=>`<div class="who">${L.map(w=>`<div style="--c:${w[1]}"><b>${w[0]}</b><i>${w[2]}</i>${w.slice(3).map(p=>`<p>${p}</p>`).join('')}</div>`).join('')}</div>`,nt=t=>`<div class="nt">${t}</div>`,num=(v,n=0)=>(+v).toLocaleString('en-US',{maximumFractionDigits:n});
 const RV=A.cv(S.rev),rt=v=>v;
 const e=A.li(S.opm);
 /* 키차트: 같은 분기 축에 칸을 위아래로. %는 선, 금액·개수는 막대(bar). pan=[{h,hm,cap,zero,s:[{n,nm,c,V,F,u,bar,est,d}]}], bd=[[시작,끝,글자,폰 글자,칸]] */
 const KP=q=>A.qt({n:q.n,a0:q.a0||0,draw:(a,b,W)=>{const m=W<500,R0=m?6:q.r||150,g=grd(W-R0,a,b),dn=b-a>28,z=m?(dn?10.5:12):dn?13.5:16,Z=m?13:17,tw=(t,k)=>[...t].reduce((u,v)=>u+(/[가-힣]/.test(v)?.92:v=='%'?.62:/[., ]/.test(v)?.28:.58),0)*k;let s='',y0=0;
  q.pan.forEach((p,pi)=>{const hd=m?Z*1.5*p.s.length:0,H=m?p.hm:p.h,cl=v=>p.cap?Math.max(p.cap[0],Math.min(p.cap[1],v)):v,C=p.s.flatMap(l=>l.V.slice(a,b+1).filter(v=>!N0(v)).map(cl)),br=p.s[0].bar,lo=Math.min(...C,br||p.zero?0:1e18),hi=Math.max(...C,br||p.zero?0:-1e18),lp=br?(dn?2.6:1.8):p.s.length>1?3:2.2,y=sc(lo,hi,y0+hd+z*lp,y0+hd+H-(br?lo<0?z*1.5:0:z*lp)),B=[],O=[];let t='';
   if(m)p.s.forEach((l,j)=>{const k=l.V.findLastIndex((v,i)=>i<=b&&!N0(v));s+=T(6,y0+Z*(1+1.5*j),l.n+' '+(l.F||pc)(l.V[k])+(l.u||'')+(l.d?' ('+(l.d.includes('Q')?'':ql(k)+' ')+l.d+')':''),Z,l.c,'start')});
   y0+=hd;(q.bd||[]).forEach(([i,j,tx,tm,on])=>{if(j<a||i>b||on!=null&&on!=pi)return;const x1=g.x(i)-g.sw/2,x2=g.x(j)+g.sw/2,w=m?tm||tx:tx,Y=y0+H-5;s+=R(x1,y0+2,x2-x1,H-2,'#202a34');const zz=Math.min(m?11:15,(x2-x1)/tw(w,1));B.push([(x1+x2)/2-tw(w,zz)/2,Y-zz,(x1+x2)/2+tw(w,zz)/2,Y+3]);t+=T((x1+x2)/2,Y,w,zz,'#fff','middle',700)});
   if(lo<=0)s+=HL(4,y(0),W-R0,y(0),'#8A97A3',1.5);
   const J=[],E=[];p.s.forEach((l,li)=>{let d='',pv=0,ld='';const P=[];for(let i=a;i<=b;i++){const v=l.V[i];if(N0(v)){pv=0;continue}const x=g.x(i),Y=y(cl(v)),es=l.est!=null&&i>=l.est,x1=x-g.sw*.42,Yt=Math.min(Y,y(0)),bh=Math.max(1.5,Math.abs(Y-y(0)));P.push([i,v,x,Y,es]);
     if(l.bar){O.push([x1,Yt,x1+g.sw*.84,Yt+bh]);s+=es?`<rect class="hl" data-k="${i}" data-f="none" x="${x1+1}" y="${Yt+1}" width="${g.sw*.84-2}" height="${Math.max(1,bh-1)}" fill="none" stroke="${l.c}" stroke-width="2" stroke-dasharray="5 4"/>`:HB(i,x1,Yt,g.sw*.84,bh,l.c)}
     else{O.push([x-4,Y-4,x+4,Y+4]);if(pv){const N=Math.ceil(Math.hypot(x-pv[0],Y-pv[1])/4);for(let k=1;k<N;k++){const X=pv[0]+(x-pv[0])*k/N,V=pv[1]+(Y-pv[1])*k/N;O.push([X-1.5,V-1.5,X+1.5,V+1.5])}}if(es&&pv)ld+='M'+pv.join(' ')+'L'+x+' '+Y;else d+=(pv?'L':'M')+x+' '+Y}pv=[x,Y]}
    if(d)s+=PT(d,l.c,m?2.4:3.5)+(ld?`<path d="${ld}" fill="none" stroke="${l.c}" stroke-width="${m?2.4:3.5}" stroke-dasharray="4 4"/>`:'');if(!l.bar)P.forEach(k=>s+=`<circle cx="${k[2]}" cy="${k[3]}" r="${k==P.at(-1)?(m?4:6):m?2.2:3.6}" fill="${k[4]?'#0f1419':l.c}" stroke="${l.c}" stroke-width="2"/>`);
    P.forEach((k,j)=>{const pr=P[j-1]?.[3]??k[3],nx=P[j+1]?.[3]??k[3],o=p.s.filter(o=>o!=l&&!N0(o.V[k[0]])).map(o=>o.V[k[0]]),tx=(l.F||pc)(k[1]).replace(m||dn?'%':'',''),w=tw(tx,z)+(m?1:2),X=Math.min(Math.max(w/2+1,k[2]),W-(m?0:R0-16)-w/2-1),up=l.bar?k[1]>=0:o.length?o.every(v=>v<k[1]||v==k[1]&&!li):(pr+nx)/2>=k[3],K=[];
      for(let u=0;u<(l.bar?26:18);u++)for(const sd of l.bar?[up?1:-1]:[1,-1]){const of=u*z*.25,Y=sd>0?k[3]-(l.bar?4:m?5:8)-of:k[3]+z*.8+(l.bar?4:m?5:8)+of,bx=[X-w/2,Y-z*.76,X+w/2,Y+1.5];if(bx[1]<y0+(m?0:pi?-6:z*.35)||bx[3]>y0+H+(m?9:10))continue;const hit=O.filter(r=>bx[0]<r[2]&&r[0]<bx[2]&&bx[1]<r[3]&&r[1]<bx[3]).length;K.push([bx,Y,(l.bar?hit*60:hit*7)+u*(l.bar?1:3)+(sd>0==up||l.bar?0:o.length?22:4)])}
      J.push({X,tx,c:l.c,K,b:null})});if(P.length){const k=P.at(-1);E.push([k[3]+4,l,k])}});
   const ov=(u,v)=>u[0]<v[2]&&v[0]<u[2]&&u[1]<v[3]&&v[1]<u[3];
   for(let r=0;r<14;r++)for(const j of r%2?J:[...J].reverse()){let be=1e9;for(const k of j.K){let c=k[2];for(const u of B)if(ov(k[0],u))c+=400;for(const o of J)if(o!=j&&o.b&&ov(k[0],o.b[0]))c+=90+r*25;if(c<be){be=c;j.b=k}}}
   const D=[];J.reverse().forEach(j=>{if(j.b&&![...B,...D].some(u=>ov(u,j.b[0]))){D.push(j.b[0]);t+=T(j.X,j.b[1],j.tx,z,j.c,'middle',800,' class="ln"')}});
   if(!m){E.sort((u,v)=>u[0]-v[0]);const eh=l=>Z*2.45+(l.d?Z*1.05:0);for(let i=0;i<E.length;i++)E[i][0]=Math.max(E[i][0],y0+Z*1.1,i?E[i-1][0]+eh(E[i-1][1]):0);let ob=y0+H+14;for(let i=E.length-1;i>=0;i--){E[i][0]=Math.min(E[i][0],ob-eh(E[i][1])+Z);ob=E[i][0]-Z}
   E.forEach(([Y,l,k])=>{const X=W-R0+16;s+=T(X,Y,l.n,Z,l.c,'start')+T(X,Y+Z*1.3,(l.F||pc)(k[1])+(l.u||''),Z+4,l.c,'start')+(l.d?T(X,Y+Z*2.3,l.d,14,l.c,'start',700):'')})}s+=t;y0+=H+(m?16:20)});
  return{s,h:y0-(m?10:14),R:R0,tip:i=>ql(i)+q.pan.flatMap(p=>p.s).filter(l=>!N0(l.V[i])).map(l=>row(l.n+(l.est!=null&&i>=l.est?' 전망':''),(l.F||pc)(l.V[i])+(l.u||''),l.c)).join('')}}});
 const PF=v=>(+v.toFixed(1)<0?'−':'')+Math.abs(v).toFixed(1)+'%',PI=v=>(Math.round(v)<0?'−':'')+Math.round(Math.abs(v))+'%';
 /* 치과 드릴 사업 영업이익(백만 엔)과 YoY: 분기보고서·결산단신 누계의 차이. YoY 는 그해 구분으로 다시 적은 전년과 비교. 26년부터 연구비를 사업에 나눠 담음 */
 const DP=[null,null,null,null,null,null,null,null,3534.59,3457.86,2891.66,2842.85,2614.82,2935.94,3212.55,3483.34,1885.72,1962.51,3416.89,4157.08,4397.27,4616.68,4044.47,3666.56,4097.56,4572.21,4057.56,4297.01,4428.91,4622.77,4228.53,3903.14,4355.68,4879.34,3795.09,4051.29,4176.54,4475.54,3529.52,4671.16,4403.03,4558.85,5263.43],DY=[null,null,null,null,null,null,null,null,47.06,8.52,-10.75,-15.73,-26.02,-15.09,11.1,22.53,-27.88,-33.16,6.36,19.34,133.19,135.24,18.37,-11.8,-0.72,5.72,8.92,27.17,8.09,1.11,4.21,-9.17,-1.65,5.55,-10.25,3.8,-3.08,-9.14,-7,15.3,13.89,10.11,62.79],dv=A.cv(DP.map(v=>N0(v)?null:v*1e6)),du=A.u(dv),
 df=v=>du[2]?v.toFixed(1):pc(v),dn=A.cv(S.dco),
 dkey=KP({n:e+1,a0:qi('1Q18'),r:170,rm:88,pan:[{h:125,hm:120,s:[{n:'치과 드릴 이익',nm:'드릴 이익',c:YL,V:dv.map(v=>N0(v)?null:v/du[0]),F:df,u:' '+du[1],bar:1}]},{h:135,hm:140,cap:[-40,70],s:[{n:'치과 드릴 YoY',c:GN,V:DY,F:PI}]},{h:75,hm:80,s:[{n:'의자 이익',c:OR,V:dn.map(v=>N0(v)?null:v/du[0]),F:v=>(v<0?'−':'')+df(Math.abs(v)),u:' '+du[1],bar:1}]}]});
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
 +sec('5년 제자리던 드릴 이익, 3Q26에 63% 증가',A.key('치과 드릴 영업이익·YoY와 의자 영업이익','분기, '+du[1]+', %',dkey,'3Q26은 한 번뿐인 미국 관세 환급 포함, 4Q26엔 빠짐'))
 +sec('외과 드릴, 4년 새 세 배 가까이 증가',box('외과 드릴 분기 매출과 YoY',US[1],heat))
 +sec('경쟁사 매출은 제자리, 나카니시만 증가',box('연간 매출 지수, 달러 환산','2017 = 100',idx+nt('나카니시는 2023년 의자 회사 인수분 포함'))+box('치과 장비를 두고 겨루는 회사','',who([['덴츠플라이 시로나',OR,'미국 치과 재료·장비 종합 회사','2025년 매출 3.7 bil USD, 2017년보다 8% 감소','드릴과 의자 모두 판매, 치과 한 곳에 전부 묶어 공급'],['엔비스타',BL,'독일 드릴 회사 카보를 가진 미국 회사','2025년 매출 2.7 bil USD','유럽·미국의 비싼 드릴에서 맞붙음'],['더블유앤에이치',PU,'오스트리아 가족 회사','직원 약 1,300명, 130여 개국 판매','치과 드릴과 외과 드릴 둘 다 겹침'],['에이덱',GN,'미국 치과 의자 회사','직원 1,300명 이상, 오리건 공장','디시아이가 뒤쫓는 미국 의자 시장의 강자']])))
 +sec('4Q26 OPM은 절반으로, 환급과 선주문이 빠짐',A.old('now','매출 YoY·OPM과 4Q26 회사 전망'))
 +sec('이익 증가를 따라 오른 주가',A.old('price','주가·영업이익·PER'))
 +A.why()};

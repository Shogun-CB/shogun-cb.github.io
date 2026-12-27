PG['us:ARGX']=A=>{const{S}=A,sec=(t,b)=>`<div class="sec">${t}</div>`+b,box=(h,u,b)=>`<section><h2>${h}${u?` <small>(${u})</small>`:''}</h2>${b}</section>`,sum=(V,i,n)=>V.slice(i,i+n).reduce((t,v)=>t+(v||0),0)/1e9;
 /* 허가가 붙은 때마다 색을 바꾸고, 그동안의 분기 평균 증가액을 적음 */
 const V=S.vy.map(v=>N0(v)?null:v/1e6),E=[[24,33,'전신 근무력증','21.12 첫 허가',BL],[33,36,'만성 신경병 추가','24.6 허가',GN],[36,40,'스스로 놓는 주사기','25.4 허가',PU],[40,42,'근무력증 전체 환자','26.5 허가',YL]],inc=q=>(V[q[1]]-V[q[0]])/(q[1]-q[0]);
 const step=A.put(W=>{const m=W<500,h=m?350:400,b0=h-(m?28:34),nx=m?0:0,x=i=>(m?14:24)+(i-24)*(W-(m?40:64))/18,y=sc(0,1800,m?112:128,b0),z=m?12.5:18;let s='';
  E.forEach((q,k)=>{const a=x(q[0]),b=x(q[1]);let d=`M${a} ${b0}`;for(let i=q[0];i<=q[1];i++)d+=`L${x(i)} ${y(V[i])}`;s+=PT(d+`L${b} ${b0}Z`,'none',0,q[4],.32)+PT(d.replace(/^M[^L]+L/,'M'),q[4],m?3.5:5);if(k)s+=`<line x1="${a}" x2="${a}" y1="${y(V[q[0]])}" y2="${b0}" stroke="${q[4]}" stroke-dasharray="4 4"/>`});
  for(let i=24;i<=42;i++){const q=E.find(q=>i<=q[1]),l=i==42;s+=`<circle cx="${x(i)}" cy="${y(V[i])}" r="${l?(m?6:9):m?3:5}" fill="${q[4]}" data-t="${ql(i)}<br>비브가르트 ${f(V[i])} mil USD"/>`;if(l||[24,28,33,36,40].includes(i))s+=T(l?Math.min(W-24,x(i)):x(i)+(i==24?(m?0:0):-6),y(V[i])-(m?9:14),f(V[i]),l?z+4:z,q[4],i==24?'middle':l?'middle':'end',800,' class="ln"')}
  const hh=m?42:44,L=m?[0,1,2,3]:[0,1,2,3];L.forEach(k=>{const q=E[k],Y=(m?17:22)+k*(m?25:29);s+=R(4,Y-(m?9:13),m?10:14,m?10:14,q[4])+T(m?20:26,Y,`${q[2]} ${m?'':'('+q[3]+')'}`,m?13:18,'#fff','start',700)+T(m?178:330,Y,`분기마다 +${Math.round(inc(q))}`,m?14:20,q[4],'start')});
  for(let i=24;i<=42;i+=m?6:2)s+=T(x(i)+(i==24?(m?4:0):0),h-6,ql(i),m?12:16,'#fff','middle',700);return{s,h}});
 /* 높이 = 몫, 위 숫자 = 세 약 매출 합계 */
 const Y=[['2022',24,4,1.965,3.762],['2023',28,4,2.965,3.145],['2024',32,4,3.924,2.588],['2025',36,4,4.718,1.837],['26.1~9월',40,3,4.016,1.076]].map(q=>[q[0],sum(S.vy,q[1],q[2]),q[3],q[4]]),sh=q=>q[1]/(q[1]+q[2]+q[3])*100,C=[['비브가르트',YL],['울토미리스',BL],['솔리리스',GR]];
 const mek=A.put(W=>{const m=W<500,t=m?34:44,h=m?320:380,b0=h-(m?26:34),gp=m?3:6,tot=Y.map(q=>q[1]+q[2]+q[3]),w=(W-4-gp*4)/5;let s='',x=2;Y.forEach((q,i)=>{const cx=x+w/2,l=i==4;s+=T(cx,m?20:28,(m?'':'합계 ')+f(tot[i]),m?14:20,'#fff');let y=b0;C.forEach((c,j)=>{const p=q[j+1]/tot[i],H=p*(b0-t);y-=H;s+=R(x,y,w,H,c[1],` stroke="${BG}" data-t="${q[0]} ${c[0]}<br>${f(q[j+1])} bil USD, ${pc(p*100)}%"`)+T(cx,y+H/2+Math.min(m?5:9,H*.33),pc(p*100)+'%',Math.min(H*.85,m?(j?14:17):(j?20:27)),INK);if(!m&&H>84)s+=T(cx,y+H/2+30,f(q[j+1])+' bil',15,INK)});s+=T(cx,h-6,m&&l?'26.9까지':q[0],m?12:17,l?YL:'#fff','middle',700);x+=w+gp});return{s,h}});
 const lg=`<div class="lg">${C.map(c=>`<button><i style="background:${c[1]}"></i>${c[0]}</button>`).join('')}</div>`;
 /* 2020년부터 쌓은 영업손익 */
 const op=S.op,e=A.li(op),cum=op.map(()=>null);let run=0;for(let i=16;i<=e;i++){run+=(op[i]||0)/1e9;cum[i]=run}
 const low=Math.min(...cum.filter(v=>!N0(v))),pit=A.qt({n:e+1,a0:16,draw:(a,b,W)=>{a=Math.max(16,a);const g=grd(W,a,b),m=g.m,h=m?280:340,V=cut(cum,g),y=sc(Math.min(0,...V),Math.max(.1,...V),m?34:44,h-(m?24:30)),z=m?12.5:17;let s='';
  for(let i=a;i<b;i++){const p=cum[i],q=cum[i+1],x1=g.x(i),x2=g.x(i+1),seg=(xa,va,xb,vb)=>PT(`M${xa} ${y(0)}L${xa} ${y(va)}L${xb} ${y(vb)}L${xb} ${y(0)}Z`,'none',0,va+vb>0?YL:OR,.42);if(p*q<0){const xm=x1+(x2-x1)*p/(p-q);s+=seg(x1,p,xm,0)+seg(xm,0,x2,q)}else s+=seg(x1,p,x2,q)}
  s+=HL(8,y(0),W-8,y(0),'#c3ccd4',2);let d='';for(let i=a;i<=b;i++)d+=(i>a?'L':'M')+g.x(i)+' '+y(cum[i]);s+=PT(d,'#fff',3);
  for(let i=a;i<=b;i++){const v=cum[i],l=i==e;s+=`<circle class="hl" data-k="${i}" data-f="${v>0?YL:OR}" cx="${g.x(i)}" cy="${y(v)}" r="${l?7:m?3:4.5}" fill="${v>0?YL:OR}"/>`;if(l||(e-i)%(m?4:2)==0||v==low)if(v==low||cum[i-1]!=low&&cum[i+1]!=low)s+=T(Math.max(20,Math.min(W-(l?26:20),g.x(i))),v>0?y(v)-12:y(v)+z+7,(v>0?'+':'')+(v+0).toFixed(1).replace('-','−'),l?z+7:z,v>0?YL:'#FF9F5B','middle',800,' class="ln"')}
  return{s,h,tip:i=>i<16?'':ql(i)+`<br>분기 영업손익 ${f(op[i]/1e6)} mil USD<br>2020년부터 합계 ${cum[i].toFixed(2)} bil USD`}}});
 const riv=[['울토미리스',BL,'4.7','2025년 bil USD','영국 아스트라제네카. 8주에 한 번 맞는 다른 방식의 주사','근무력증 새 환자 2위, 1위는 비브가르트'],['리스티고·질브리스크',PU,'0.55','2025년 bil 유로, 두 약 합계','벨기에 유씨비. 같은 병에 약 두 개를 함께 판매','하나는 비브가르트와 같은 방식, 하나는 매일 스스로 맞음'],['이마비',GN,'5','최고 매출 목표, bil USD','미국 존슨앤드존슨. 비브가르트와 같은 방식','12세부터 사용, 2026년 8월 빈혈로 확대']];
 const cards=`<div style="display:grid;gap:10px;margin:4px 0">${riv.map(r=>`<div style="display:grid;grid-template-columns:minmax(84px,22%) 1fr;gap:16px;align-items:center;background:#1b232c;border-left:7px solid ${r[1]};padding:13px 16px;word-break:keep-all"><div style="color:${r[1]};font-weight:800;font-size:clamp(28px,4vw,42px);line-height:1.1">${r[2]}<small style="display:block;color:#fff;font-size:15px;line-height:1.3;margin-top:4px">${r[3]}</small></div><div style="font-weight:700;font-size:clamp(16px,1.8vw,18px);line-height:1.42"><b style="color:${r[1]};font-size:1.2em;font-weight:800">${r[0]}</b><br>${r[4]}<br>${r[5]}</div></div>`).join('')}</div>`;
 return sec('몸을 공격하는 항체를 없애는 약',A.old('biz','몸을 공격하는 항체를 줄이는 주사를 파는 회사'))
 +sec('매출의 98%가 비브가르트, 미국 비중 85%',A.old('brk'))
 +sec('허가가 붙을 때마다 커진 분기 증가액',A.key('비브가르트 분기 매출과 허가 뒤 분기 평균 증가액','mil USD',step,'새 허가에도 분기 증가액이 줄면 약 하나의 한계'))
 +sec(`옛 약 자리를 넘겨받아 ${pc(sh(Y[0]))}% → ${pc(sh(Y[4]))}%`,box('세 약의 매출 점유율과 매출 합계, 연간','%, 합계는 bil USD',lg+mek+'<div class="nt">울토미리스·솔리리스는 희귀 빈혈 등 다른 병 매출 포함</div>')+box('경쟁약','',cards))
 +sec('7년 치 영업적자, 3Q26에 모두 만회',box('누적 영업손익, 2020년부터','bil USD',pit))
 +sec('4Q26 42% 예상, 두 배 가까운 성장은 끝',A.old('now','4Q26 매출 성장 예상과 회사 전망'))
 +sec('흑자 뒤에도 시험 결과에 출렁이는 주가',A.old('price','주가·영업이익·PSR'))
 +A.why()};

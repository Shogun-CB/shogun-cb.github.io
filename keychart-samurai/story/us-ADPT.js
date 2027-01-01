/* 어댑티브: 검사 건수와 건당 매출, 남은 환자 */
PG['us:ADPT']=A=>{const S=A.S,sec=(t,b)=>`<div class="sec">${t}</div>`+b,box=(h,u,b)=>`<section><h2>${h}${u?` <small>(${u})</small>`:''}</h2>${b}</section>`,who=L=>`<div class="who">${L.map(w=>`<div style="--c:${w[1]}"><b>${w[0]}</b><i>${w[2]}</i><p>${w[3]}</p><p>${w[4]}</p></div>`).join('')}</div>`;
 /* 같은 날짜 축에 위아래 두 칸. 값은 점과 막대 위, 오른쪽 끝에는 이름만 */
 const P2=(q,TP,BT)=>A.qt({n:q.n,a0:q.a0,lg:[],draw:(a,b,W)=>{const m=W<500,R0=m?62:104,g=grd(W-R0,a,b),z=m?11.5:15,Z=m?13:18,H1=m?130:165,H2=m?100:120,gp=m?28:34;let s='';
  const pan=([nm,c,V,F,kd],y0,H)=>{const C=[];for(let i=a;i<=b;i++)if(!N0(V[i]))C.push(V[i]);const y=sc(kd=='bar'?0:Math.min(...C)*.9,Math.max(...C),y0+z*1.7,y0+H),wd=Math.max(...C.map(v=>F(v).length))*z*.6,st=Math.max(1,Math.ceil((wd+3)/g.sw));let d='',l=0,t='';
   s+=HL(6,y0+H,W-R0,y0+H,'#8A97A3',1.5);for(let i=a;i<=b;i++){const v=V[i];if(N0(v)){l=0;continue}const x=g.x(i),Y=y(v);if(kd=='bar')s+=HB(i,x-g.sw*.42,Y,g.sw*.84,Math.max(1,y0+H-Y),c);else{d+=(l?'L':'M')+x+' '+Y;l=1;t+=`<circle cx="${x}" cy="${Y}" r="${m?3.5:5}" fill="${c}"/>`}if((b-i)%st==0)t+=T(Math.max(wd/2,x),Y-(kd=='bar'?5:10),F(v),z,c,'middle',800,' class="ln"')}
   if(d)s+=PT(d,c,m?3:4);s+=t+nm.map((w,j)=>T(W-R0+(m?6:12),y0+H*.5+(j-(nm.length-1)/2)*Z*1.25+Z*.35,w,Z,c,'start')).join('')};
  pan(TP,0,H1);pan(BT,H1+gp,H2);return{s,h:H1+gp+H2+6,R:R0,tip:i=>ql(i)+[TP,BT].map(p=>N0(p[2][i])?'':row(p[0].join(' '),p[3](p[2][i])+p[5],p[1])).join('')}}});
 const e=A.li(S.tst),K=S.tst.map(v=>N0(v)?null:v/1e3),asp=S.asp;
 const key=P2({n:e+1,a0:qi('1Q20')},[['검사 건수'],YL,K,v=>v<10?v.toFixed(1):pc(v),'bar','천 건'],[['건당 매출'],BL,asp,v=>pc(v),'line','달러']);
 /* 나란한 막대 */
 const GB=(lab,Q,o)=>A.put(W=>{const m=W<500,h=m?250:310,n=lab.length,g=W/n,b0=h-(m?40:36),y=sc(0,Math.max(...Q.flatMap(q=>q[2]).filter(v=>!N0(v))),m?24:32,b0),bw=g*.78/Q.length,z=m?14:19;let s=HL(4,b0,W-4,b0,'#8A97A3',1.5);lab.forEach((t,i)=>{Q.forEach(([nm,c,V],k)=>{const v=V[i];if(N0(v))return;const x=g*i+g*.11+bw*k;s+=R(x+1,y(v),bw-2,b0-y(v),c,dt(t.join(' ')+row(nm,o.f(v)+(o.u||''),c)))+T(x+bw/2,y(v)-6,o.f(v),z,c)});if(m)t.forEach((w,j)=>s+=T(g*(i+.5),b0+16+j*15,w,12,'#fff','middle',700));else s+=T(g*(i+.5),h-10,t.join(' '),17,'#fff','middle',700)});return{s,h}},Q.map(q=>[q[0],q[1]]));
 const pen=GB([['급성','백혈병'],['골수종'],['외투세포','림프종'],['만성','백혈병'],['거대B','림프종']],[['24년 말','#7f8d99',[25,10,6,5,2]],['25년 말',YL,[31,14,11,8,3]]],{f:v=>pc(v)+'%'});
 /* 연간 선: 값은 점 위, 끝에는 이름만 */
 const Y=['2019','2020','2021','2022','2023','2024','2025'];
 const riv=A.put(W=>{const m=W<500,h=m?290:350,rm=m?68:120,l=m?22:34,n=Y.length,x=i=>l+i*(W-l-rm)/(n-1),L=[['나테라',BL,[-38,-55,-75,-66,-41,-13,-13]],['어댑티브',YL,[-92,-155,-135,-108,-133,-91,-21]],['가던트',GR,[-38,-89,-110,-121,-100,-60,-45]]],y=sc(-155,0,m?26:32,h-44),z=m?11.5:15;let s=HL(4,y(0),W-rm+10,y(0),'#8A97A3',1.5,'5 5'),B='';Y.forEach((t,i)=>s+=T(x(i),h-6,t,m?11.5:16,'#fff','middle',700));
  const YS=i=>L.map(q=>q[2][i]).sort((a,b)=>b-a);
  L.forEach(([nm,c,V])=>{s+=PT(V.map((v,i)=>(i?'L':'M')+x(i)+' '+y(v)).join(''),c,m?3:4.5);V.forEach((v,i)=>{s+=`<circle cx="${x(i)}" cy="${y(v)}" r="${m?4:6}" fill="${c}"${dt(Y[i]+row(nm,pc(v)+'%',c))}/>`;const r=YS(i),k=r.indexOf(v),low=k==2||(k==1&&y(v)-y(r[0])<z*2.4&&y(r[2])-y(v)>z*2.4);if(i==0&&nm=='가던트')return;B+=T(x(i),low?y(v)+z*1.55:y(v)-z*.75,pc(v)+'%',z,c,'middle',800,' class="ln"')});s+=T(x(n-1)+(m?14:20),y(V[n-1])+(nm=='나테라'?-2:nm=='가던트'?10:6),nm,m?13:18,c,'start')});return{s:s+B,h}});
 return sec('재발을 일찍 알려 주는 혈액암 검사',A.old('biz','혈액암 치료 뒤 남은 암세포를 세는 검사 회사'))
 +sec('매출의 86%가 클로노섹, 면역 의학은 축소',A.old('brk'))
 +sec('건수는 4만 건, 건당 매출은 제자리',A.key('클로노섹 분기 검사 건수와 건당 매출','천 건, 달러',key,'건당 매출은 미국 기준. 2025년 메디케어 값 인상 뒤 1,360~1,380달러에서 정체'))
 +sec('골수종도 열에 여덟은 아직 미검사',box('병별 클로노섹 침투율, 미국','한 해 검사받은 환자 ÷ 전체 환자, %',pen+'<div class="nt">회사 추정. 3Q26 골수종은 19%, 거대 B세포 림프종은 4%까지 상승</div>'))
 +sec('적자 폭은 줄었지만 나테라보다 큼',box('피어 비교: 연간 OPM','%',riv+'<div class="nt">2025년 어댑티브에는 제넨텍 일시 매출 34 mil USD 포함. 빼면 -37%</div>')+who([['나테라',BL,'암 재발·임신 피검사 1위','3Q26 매출 794 mil USD, YoY 34%','포사이트 인수로 림프종 진입, 직접 경쟁'],['가던트',GR,'암 피검사 회사','3Q26 매출 361 mil USD','대장암 등 덩어리 암 중심, 혈액암은 겹치지 않음']]))
 +sec('4Q26, 흑자를 지킬지 확인',A.old('now','4Q26 회사 전망과 증권사 예상'))
 +sec('95% 하락 뒤 검사 가속으로 회복',A.old('price','주가·영업이익·PSR'))
 +A.why()};

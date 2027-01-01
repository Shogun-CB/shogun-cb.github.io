/* 나테라: 재발 검사 건수와 건당 매출, 추가 입금을 뺀 이익률 */
PG['us:NTRA']=A=>{const S=A.S,sec=(t,b)=>`<div class="sec">${t}</div>`+b,box=(h,u,b)=>`<section><h2>${h}${u?` <small>(${u})</small>`:''}</h2>${b}</section>`,who=L=>`<div class="who">${L.map(w=>`<div style="--c:${w[1]}"><b>${w[0]}</b><i>${w[2]}</i><p>${w[3]}</p><p>${w[4]}</p></div>`).join('')}</div>`;
 /* 같은 날짜 축에 위아래 두 칸. 값은 점과 막대 위, 오른쪽 끝에는 이름만 */
 const P2=(q,TP,BT)=>A.qt({n:q.n,a0:q.a0,lg:[],draw:(a,b,W)=>{const m=W<500,R0=m?62:104,g=grd(W-R0,a,b),z=m?11.5:15,Z=m?13:18,H1=m?130:165,H2=m?100:120,gp=m?28:34;let s='';
  const pan=([nm,c,V,F,kd],y0,H)=>{const C=[];for(let i=a;i<=b;i++)if(!N0(V[i]))C.push(V[i]);const y=sc(kd=='bar'?0:Math.min(...C)*.9,Math.max(...C),y0+z*1.7,y0+H),wd=Math.max(...C.map(v=>F(v).length))*z*.6,st=Math.max(1,Math.ceil((wd+3)/g.sw));let d='',l=0,t='';
   s+=HL(6,y0+H,W-R0,y0+H,'#8A97A3',1.5);for(let i=a;i<=b;i++){const v=V[i];if(N0(v)){l=0;continue}const x=g.x(i),Y=y(v);if(kd=='bar')s+=HB(i,x-g.sw*.42,Y,g.sw*.84,Math.max(1,y0+H-Y),c);else{d+=(l?'L':'M')+x+' '+Y;l=1;t+=`<circle cx="${x}" cy="${Y}" r="${m?3.5:5}" fill="${c}"/>`}if((b-i)%st==0)t+=T(Math.max(wd/2,x),Y-(kd=='bar'?5:10),F(v),z,c,'middle',800,' class="ln"')}
   if(d)s+=PT(d,c,m?3:4);s+=t+nm.map((w,j)=>T(W-R0+(m?6:12),y0+H*.5+(j-(nm.length-1)/2)*Z*1.25+Z*.35,w,Z,c,'start')).join('')};
  pan(TP,0,H1);pan(BT,H1+gp,H2);return{s,h:H1+gp+H2+6,R:R0,tip:i=>ql(i)+[TP,BT].map(p=>N0(p[2][i])?'':row(p[0].join(' '),p[3](p[2][i])+p[5],p[1])).join('')}}});
 const e=A.li(S.asp),D=(V,d)=>V.map(v=>N0(v)?null:v/d);
 const key=P2({n:e+1,a0:qi('4Q22')},[['재발 검사'],YL,D(S.tst,1e3),v=>pc(v),'bar','천 건'],[['건당 매출'],BL,S.asp,v=>pc(v),'line','달러']);
 const kinds=P2({n:A.li(S.onc)+1,a0:qi('1Q22')},[['산전·이식','등 검사'],BL,S.non,v=>pc(v),'bar','천 건'],[['암 검사'],YL,S.onc,v=>pc(v),'bar','천 건']);
 const gpx=P2({n:e+1,a0:qi('3Q24')},[['추가 입금'],OR,S.tru,v=>pc(v),'bar',' mil USD'],[['추가 입금','뺀 GPM'],YL,S.gx,v=>pc(v)+'%','line','']);
 /* 연간 선: 값은 점 위, 끝에는 이름만 */
 const Y=['2019','2020','2021','2022','2023','2024','2025'];
 const riv=A.put(W=>{const m=W<500,h=m?290:350,rm=m?68:120,l=m?22:34,n=Y.length,x=i=>l+i*(W-l-rm)/(n-1),L=[['나테라',BL,[-38,-55,-75,-66,-41,-13,-13]],['어댑티브',YL,[-92,-155,-135,-108,-133,-91,-21]],['가던트',GR,[-38,-89,-110,-121,-100,-60,-45]]],y=sc(-155,0,m?26:32,h-44),z=m?11.5:15;let s=HL(4,y(0),W-rm+10,y(0),'#8A97A3',1.5,'5 5'),B='';Y.forEach((t,i)=>s+=T(x(i),h-6,t,m?11.5:16,'#fff','middle',700));
  const YS=i=>L.map(q=>q[2][i]).sort((a,b)=>b-a);
  L.forEach(([nm,c,V])=>{s+=PT(V.map((v,i)=>(i?'L':'M')+x(i)+' '+y(v)).join(''),c,m?3:4.5);V.forEach((v,i)=>{s+=`<circle cx="${x(i)}" cy="${y(v)}" r="${m?4:6}" fill="${c}"${dt(Y[i]+row(nm,pc(v)+'%',c))}/>`;const r=YS(i),k=r.indexOf(v),low=k==2||(k==1&&y(v)-y(r[0])<z*2.4&&y(r[2])-y(v)>z*2.4);if(i==0&&nm=='가던트')return;B+=T(x(i),low?y(v)+z*1.55:y(v)-z*.75,pc(v)+'%',z,c,'middle',800,' class="ln"')});s+=T(x(n-1)+(m?14:20),y(V[n-1])+(nm=='나테라'?-2:nm=='가던트'?10:6),nm,m?13:18,c,'start')});return{s:s+B,h}});
 return sec('피 한 번으로 재발·태아·이식을 보는 회사',A.old('biz','피 속 유전자로 암 재발과 태아 이상을 찾는 검사 회사'))
 +sec('산전 검사 위에 암 검사가 빠르게 추가',box('검사 종류별 분기 건수','천 건',kinds+'<div class="nt">1Q24에 늘어난 산전 검사에는 인비테이에서 넘어온 고객 포함. 3Q26 암 검사는 전체의 31%</div>'))
 +sec('건수와 건당 매출이 함께 상승',A.key('임상 재발 검사 건수와 시그나테라 건당 매출','천 건, 달러',key,'건당 매출은 3Q24부터. 보험이 인정하면 3,000달러대를 받지만 아직 인정 안 된 암이 섞여 평균은 1,290달러'))
 +sec('추가 입금을 빼도 GPM은 2년 새 58%에서 63%',box('지난 검사분 추가 입금과 그것을 뺀 GPM','mil USD, %',gpx+'<div class="nt">예상보다 늦게 받은 지난 검사값을 그 분기 매출에 더한 금액. 회사 전망에는 거의 넣지 않음</div>'))
 +sec('암 피검사 세 회사 가운데 적자 비율이 가장 낮음',box('피어 비교: 연간 OPM','%',riv+'<div class="nt">2025년 어댑티브에는 제넨텍 일시 매출 포함</div>')+who([['가던트헬스',GR,'암 피검사, 대장암 검진','3Q26 매출 361 mil USD, YoY 36%','조직 없이 피만으로 재발을 찾는 직접 경쟁'],['어댑티브바이오',YL,'혈액암 재발 검사','3Q26 매출 84 mil USD','림프종에서 나테라와 경쟁'],['케어디엑스',BL,'장기이식 검사','3Q26 매출 139 mil USD, YoY 39%','신장·심장 이식 검사에서 경쟁']]))
 +sec('4Q26, 늘린 비용과 검사 증가를 같이 확인',A.old('now','4Q26 회사 전망과 증권사 예상'))
 +sec('23년 바닥 뒤 8배, 11월에 비용 상향 뒤 하락',A.old('price','주가·영업이익·PSR'))
 +A.why()};

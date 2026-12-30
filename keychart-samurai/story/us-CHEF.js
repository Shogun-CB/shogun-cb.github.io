/* 셰프스웨어하우스: 물량 두 갈래, 고객 넓히기, 고급 식당 경기, 순부채 배수, 해외 */
PG['us:CHEF']=A=>{const{S}=A,q=qi,nf=A.o.base.now.f,sec=(t,b)=>`<div class="sec">${t}</div>`+b,box=(h,u,b)=>`<section><h2>${h}${u?` <small>(${u})</small>`:''}</h2>${b}</section>`,
 now=()=>A.old('now',nf.h+` <small>(${nf.u})</small>`).replace(/<h3 class="rh">.*?<\/h3>/,''),why=()=>A.why().replace(/(<section class="gosp"><h2>).*?<\/h2>/,'$1매출 YoY, 회사 전체 <small>(%)</small></h2>'),
 rng=(a,b)=>{const r=[];for(let i=q(a);i<=q(b);i++)r.push(i);return r},cut1=(k,I,dg=0)=>I.map(i=>N0(S[k]&&S[k][i])?null:+(+S[k][i]).toFixed(dg)),
 T1=rng('1Q24','3Q26'),T2=rng('3Q24','3Q26'),T3=rng('4Q23','3Q26'),
 vol=A.mch({h:'인수 제외 물량 YoY',u:'%',x:T1.map(ql),L:[['특수 식재료',cut1('sv',T1)],['육류·해산물',cut1('mv',T1)]],k:'line',s:'특수 식재료는 상자 수, 육류·해산물은 무게. 25년 육류 감소는 이익이 적은 닭고기 거래를 정리한 영향'},[YL,OR]),
 prc=A.mch({h:'상품별 물가 YoY',u:'%',x:T1.map(ql),L:[['특수 식재료',cut1('sp',T1)],['육류·해산물',cut1('mp',T1)]],k:'line',lo:0,s:'회사가 밝힌 분기 물가 상승률. 26년 회사 가정은 전체 2~4%'},[YL,OR]),
 cus=A.mch({h:'고객 수와 품목 배치 YoY',u:'%',x:T1.map(ql),L:[['품목 배치',cut1('plc',T1)],['고객 수',cut1('cust',T1)]],k:'line',lo:0,s:'품목 배치는 고객마다 산 상품 종류를 모두 더한 수. 3Q26 고객 수는 중동을 빼면 6% 증가'},[GN,BL]),
 din=A.mch({h:'셰프스 기존 매출과 다든 고급 식당 기존점 YoY',u:'%',x:T2.map(ql),L:[['셰프스',cut1('ogr',T2)],['다든 고급 식당',cut1('fdr',T2)]],k:'line',s:'다든의 캐피털그릴·에디브이·루스크리스. 5월 결산이라 한 달 앞선 석 달을 같은 분기에 둠. 9~11월은 비교 달력 기준 1% 감소, 회계 달력으로는 2% 증가'},[YL,PU]),
 lev=A.mch({h:'순부채/조정 EBITDA',u:'배',x:T3.map(ql),L:[['순부채 배수',cut1('lev',T3,1)]],k:'line',lo:0,s:'회사 발표 값. 26년 10월 675 mil USD 대출로 전환사채를 갚아 연말은 1.7~2배 예상'},[OR]),
 who=[['시스코',BL,'미국 최대 식자재 유통','최근 1년 매출 85 bil USD, 3Q26 3% 증가. 26년 12월 도매 매장 체인 제트로 인수','모든 식당이 고객. 고급 식재료는 일부'],['유에스푸드',GN,'전국 배송망을 가진 식자재 유통','최근 1년 매출 40 bil USD, 3Q26 2% 증가','독립 식당과 병원·호텔이 목표 고객'],['퍼포먼스푸드',OR,'식당과 편의점에 함께 배송','최근 1년 매출 69 bil USD, 3Q26 6% 증가','편의점 상품이 섞여 GPM 12%']];
 return sec('고급 식당에 특수 식재료를 대는 유통 회사',A.old('biz','만드는 곳, 모으는 곳, 요리하는 곳'))
 +sec('육류·해산물이 매출의 39%, 3Q26은 청과가 가장 빠르게 증가',A.old('brk'))
 +sec('25년은 고기 값, 26년은 물량이 성장의 중심',vol+prc)
 +sec('새 고객보다 같은 고객에게 더 많은 품목',cus)
 +sec('식당 경기는 1~2% 성장, 셰프스는 10%',din+box('같은 식당을 놓고 겹치는 회사','',`<div class="who">${who.map(w=>`<div style="--c:${w[1]}"><b>${w[0]}</b><i>${w[2]}</i><p>${w[3]}</p><p>${w[4]}</p></div>`).join('')}</div>`))
 +sec('인수를 줄인 뒤 3년째 가벼워진 빚',lev)
 +sec('4분기는 이자가 늘고 이익도 늘어나는 성수기',now())
 +sec('3년 새 여섯 배, 이익과 PER이 함께 상승',A.old('price','주가·영업이익·PER'))
 +why()};

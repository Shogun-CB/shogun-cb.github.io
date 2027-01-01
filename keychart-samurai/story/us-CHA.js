/* 차지홀딩스: 가맹과 직영, 점포당 GMV, 해외, 겹치는 체인. call 이 쓰는 줄: 'sscn' */
PG['us:CHA']=A=>{const{S}=A,q=qi,nf=A.o.base.now.f,sec=(t,b)=>`<div class="sec">${t}</div>`+b,
 now=()=>A.old('now',nf.h+` <small>(${nf.u})</small>`).replace(/<h3 class="rh">.*?<\/h3>/,''),
 rng=(a,b)=>{const r=[];for(let i=q(a);i<=q(b);i++)r.push(i);return r},cut1=(k,I,dg=0)=>I.map(i=>N0(S[k]&&S[k][i])?null:+(+S[k][i]).toFixed(dg)),
 T1=rng('1Q24','3Q26'),T2=rng('1Q22','3Q26'),T3=rng('1Q25','3Q26'),
 own=A.mch({h:'직영 점포 수',u:'곳',x:T1.map(ql),L:[['중국',cut1('owcn',T1)],['해외',cut1('owov',T1).map(v=>v||null)]],k:'line',lo:0,s:'25년 하반기에 중국 직영점 244곳이 늘었다가 3Q26부터 감소'},[YL,BL]),
 cost=A.mch({h:'직영점 운영비/직영점 매출',u:'%',x:T3.map(ql),L:[['운영비 비중',cut1('ocr',T3)]],k:'line',lo:0,s:'월세·인건비 등. 재료비는 빠져 있음'},[OR]),
 unit=A.mch({h:'중국 점포 한 곳의 월 GMV',u:'천 위안',x:T2.map(ql),L:[['월 GMV',cut1('pum',T2)]],k:'line',lo:0,s:'3Q26은 1년 전보다 1%, 석 달 전보다 13% 증가'},[YL]),
 og=A.mch({h:'해외 GMV',u:'mil CNY',x:T1.map(ql),L:[['해외 GMV',cut1('gov',T1)]],k:'bar',lo:0,s:'3Q26 점포 438곳. 같은 점포끼리 견주면 3% 감소라 증가분은 새 점포에서 발생'},[GN]),
 who=[['믹쉐',BL,'저가 음료와 아이스크림','26년 6월 점포 6만 3,987곳, 1H26 매출 2% 증가','1H26 순이익은 15% 감소'],['구밍',GN,'작은 도시 중심의 밀크티','점포 1만 4,351곳, 1H26 매출 32% 증가','점포당 하루 GMV 7.6천에서 7.8천 위안으로 증가'],['루이싱',OR,'커피 손님에게 밀크티도 판매','점포 3만 8,909곳, 3Q26 매출 17% 증가','3Q26 동일점포는 11% 감소'],['차바이다오',PU,'쓰촨에서 시작한 밀크티','점포 8,863곳, 1H26 매출 6% 증가','26년 10월 말 공시 기준 주식 거래 정지'],['헤이티',YL,'과일차 중심의 프리미엄 체인','비상장','큰 도시 상권에서 같은 손님을 두고 경쟁']];
 return sec('찻잎 밀크티를 파는 점포 7,702곳',A.old('biz','재료를 대는 회사, 음료를 파는 점포'))
 +sec('3Q26에 늘어난 매출의 88%는 직영점',A.old('brk'))
 +sec('25년 하반기 직영점이 급증, 26년 들어 비용 비중은 하락',own+cost)
 +sec('점포당 GMV, 7개 분기 만에 1년 전보다 증가',unit)
 +sec('해외 GMV는 1년 새 두 배, 전체의 7%',og)
 +sec('같은 손님을 두고 겹치는 체인',`<section><div class="who">${who.map(w=>`<div style="--c:${w[1]}"><b>${w[0]}</b><i>${w[2]}</i><p>${w[3]}</p><p>${w[4]}</p></div>`).join('')}</div></section>`)
 +sec('4분기는 일회성 비용이 빠져 EPS가 크게 증가하는 구간',now())
 +sec('상장 1년 만에 4분의 1로 하락한 뒤 회복 중',A.old('price','주가·영업이익·PER'))
 +A.why()};

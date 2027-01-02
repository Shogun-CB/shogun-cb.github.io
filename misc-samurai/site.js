/* 이 칸의 이름, 탭, 날짜 알림은 여기만 고친다. en 은 화면 이름(뒤에 Samurai 가 붙는다. 첫 화면 카드도 읽는다), name 은 텔레그램 글에 쓰는 이름. 주소는 폴더 이름이다.
   SITE 는 JSON 꼴을 지킨다. 텔레그램 알림 서버(dotsmonitor 의 extra.cjs)도 읽는다.
   tabs: [폴더, 탭 이름]. 원본 약관 때문에 공개할 수 없는 차트는 폴더 대신 비공개 페이지 주소를 적는다. 그 순위나 숫자는 이 저장소에 넣지 않는다.
   due: 나왔는지 자동으로 들여다볼 수 없는 자료를 챙길 날. on 은 {"분기": "월-일"}(그 날 아침 9시에 알림), was 는 실제로 나온 날.
        새로 나온 날을 알게 되면 was 에 더한다
   탭 페이지에는 body 맨 앞에 id 가 top 인 div 를 두고 ../site.js 를 부른다 */
const SITE={
 "en":"Mix","name":"믹스사무라이",
 "tabs":[
  ["japan-trend","일본 유행"],
  ["https://claude.ai/artifact/YLL3TbsNmwhonuNPbj4AiB#creatoriq","CreatorIQ"],
  ["https://claude.ai/artifact/YLL3TbsNmwhonuNPbj4AiB#lyst","Lyst"],
  ["https://claude.ai/artifact/YLL3TbsNmwhonuNPbj4AiB#piper","파이퍼 샌들러"]
 ],
 "due":[
  {"id":"lyst","name":"Lyst Index 럭셔리 브랜드 순위","url":"https://www.lyst.co.uk/the-lyst-index/","on":{"4Q":"02-05","1Q":"05-03","2Q":"08-07","3Q":"10-30"},"was":{"4Q25":"2026-02-03","1Q26":"2026-04-29","2Q26":"2026-08-05","3Q26":"2026-10-28"}},
  {"id":"piper","name":"파이퍼 샌들러 10대 조사","url":"https://pipersandler.com/teens","on":{"2H":"10-14"},"was":{"2H26":"2026-10-13"}}
 ]
};
(()=>{const t=document.getElementById('top');if(!t)return;const here=location.pathname.replace(/index\.html$/,'').split('/').filter(Boolean).pop();
 document.title+=' · '+SITE.en+' Samurai';
 document.head.insertAdjacentHTML('beforeend','<link rel="icon" href="../samurai-icon.png"><link rel="stylesheet" href="../site.css">');
 t.innerHTML=`<div class="brand"><img src="../samurai-icon.png" alt=""><a href="../">${SITE.en} Samurai<b>.</b></a><a class="home" href="../../">쇼군</a></div><nav>${SITE.tabs.map(([d,n])=>/^https:/.test(d)?`<a href="${d}" target="_blank" rel="noopener noreferrer">${n}<i>↗</i></a>`:`<a href="../${d}/"${d===here?' class="on" aria-current="page"':''}>${n}</a>`).join('')}</nav>`})();

/* 잠긴 탭을 연다. 여는 열쇠는 비공개 페이지의 '쇼군에서 켜기'가 주소의 # 뒤에 붙여 한 번 넘겨 주고, 이 브라우저에만 남는다. 열쇠가 없으면 안내만 나온다.
   lock.bin: 앞 12바이트는 일회용 번호, 나머지는 AES-GCM 으로 잠근 gzip 한 html. 탭 이름까지 같이 잠가서 다른 탭 파일로 바꿔 끼울 수 없다 */
(async()=>{
 const NAME='mix-samurai-key',HOME='https://claude.ai/artifact/YLL3TbsNmwhonuNPbj4AiB',tab=location.pathname.replace(/index\.html$/,'').split('/').filter(Boolean).pop();
 const given=(/^#k=([\w-]{43})$/.exec(location.hash)||[])[1];if(location.hash.startsWith('#k='))history.replaceState(null,'',location.pathname);
 let kept=null;try{kept=localStorage.getItem(NAME)}catch(e){}
 const say=h=>{const m=document.createElement('main');m.className='locked';m.innerHTML=h;document.body.append(m)};
 const ask=()=>say(`<p>나만 보는 차트라 잠겨 있음.<br>이 브라우저에서 한 번만 켜면 다음부터 바로 보임.</p><a href="${HOME}#${tab}">켜러 가기</a>`);
 if(!given&&!kept)return ask();
 let b;try{const r=await fetch('lock.bin',{cache:'no-cache'});if(!r.ok)throw r.status;b=new Uint8Array(await r.arrayBuffer())}catch(e){return say('<p>차트를 못 불러옴. 새로고침하면 됨.</p>')}
 const open=async k=>{const raw=Uint8Array.from(atob(k.replace(/-/g,'+').replace(/_/g,'/')+'='),c=>c.charCodeAt(0));
  const key=await crypto.subtle.importKey('raw',raw,'AES-GCM',false,['decrypt']);
  const z=await crypto.subtle.decrypt({name:'AES-GCM',iv:b.subarray(0,12),additionalData:new TextEncoder().encode(tab)},key,b.subarray(12));
  return new Response(new Blob([z]).stream().pipeThrough(new DecompressionStream('gzip'))).text()};
 let html,good;for(const k of [given,kept])if(k&&html==null)try{html=await open(k);good=k}catch(e){}
 if(html==null)return ask();
 try{localStorage.setItem(NAME,good)}catch(e){}
 const d=new DOMParser().parseFromString(html,'text/html'),run=[...d.querySelectorAll('script')];run.forEach(s=>s.remove());
 document.head.append(...d.head.querySelectorAll('link,style'));document.body.append(...d.body.childNodes);
 for(const s of run){const n=document.createElement('script');n.textContent=s.textContent;document.body.append(n)}
})();

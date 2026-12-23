const {chromium}=require('playwright-core');const fs=require('fs');
(async()=>{const b=await chromium.launch({channel:'chrome'});fs.mkdirSync('probe/shot',{recursive:true});const log=[];
const tabs=(process.env.TABS||'capex chip equip opt srv pow seco cloud aic secp lead dram export dc grid metal sec vul dmg ail ai air aij mem aichip').split(' ');
await Promise.all([[1280,900,'pc'],[390,844,'ph']].map(async([w,h,n])=>{const c=await b.newContext({viewport:{width:w,height:h},isMobile:n=='ph',deviceScaleFactor:n=='ph'?2:1});
 for(const t of tabs){const p=await c.newPage();p.on('pageerror',e=>log.push(n+' '+t+' ERR '+e.message));p.on('console',m=>m.type()=='error'&&log.push(n+' '+t+' '+m.text()));
  await p.goto((process.env.BASE||'http://localhost:8000/tech-samurai/')+'#'+t);await p.waitForSelector('.card,table');await p.waitForTimeout(1500);
  const r=await p.evaluate(()=>{const o=[...document.querySelectorAll('.card')].filter(c=>c.querySelector('.src')).map(c=>c.querySelector('h2').textContent+' | '+c.querySelector('.src').textContent+' | 빈 가이던스='+(c.querySelectorAll('[stroke-dasharray]').length));
   const f=document.querySelector('.foot')?.innerText,sw=document.documentElement.scrollWidth;
   document.querySelectorAll('.card').forEach(c=>{if(!/가이던스/.test(c.textContent)){const l=c.nextElementSibling;if(l?.classList.contains('lg'))l.remove();c.remove()}});document.querySelectorAll('.note,.jump,h3').forEach(e=>e.remove());return{o,f,sw}});
  if(n=='pc'&&t=='capex')log.push('탭 '+await p.evaluate(()=>Object.keys(TAB).join(' ')));log.push('## '+n+' '+t+' 폭 '+r.sw,...(n=='pc'?[...r.o,r.f]:[]));await p.screenshot({path:`probe/shot/${t}_${n}.png`,fullPage:true});await p.close()}}));
await b.close();fs.writeFileSync('probe/shot/log.txt',log.join('\n'))})().catch(e=>{console.error(e);process.exit(1)});
// 1798047453
// 1798047543

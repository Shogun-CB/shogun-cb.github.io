/* 한눈에 첫 화면: 핵심 지표를 하나씩 크게. 위는 실제 값 막대, 바로 아래는 같은 분기의 YoY 선.
   A = [[이름, 단위, 누르면 가는 탭, 분기, 값] …]. YoY 는 4분기 전과 견준다.
   날짜 줄을 왼→오로 끌면 확대, 오→왼은 바로 전 기간, 두 번 누르면 전체 */
let HI=1;const HR={};
const HL=v=>v>=100?'#FFCB05':v>=60?'#FF9A52':v>=5?'#FF6A72':v>-5?'#C3CDD6':v>-60?'#5DAEFF':'#8AD4FF';
function look(p,A,src){
 A=A.map(([n,u,h,x,v])=>{const k=Math.max(0,v.findIndex(e=>e!=null)),r=yoy(v,4).map(e=>e==null?null:Math.round(e)+0);return{n,u,h,x:x.slice(k),v:v.slice(k),y:r.slice(k)}});if(HI>=A.length)HI=0;
 const box=$('<div class="card look"><div class="pick"></div><h2></h2><div class="chart"></div><div class="src"></div></div>'),[pk,h2,el,sr]=box.children;p.append(box);sr.textContent='자료: '+src;
 const nm=v=>v==null?'':Math.abs(v)>=9.95?num(v):String(+v.toFixed(1)),C='#4E8FD0',BG='#161d25';
 const mini=(e,c)=>{const q=e.v.map((v,i)=>[i,v]).filter(t=>t[1]!=null),m=Math.max(...q.map(t=>t[1])),n=Math.min(...q.map(t=>t[1]));return`<svg viewBox="0 0 150 44" aria-hidden="true"><path d="M${q.map(([i,v])=>(3+i*144/(e.v.length-1)).toFixed(1)+' '+(40-(v-n)/((m-n)||1)*34).toFixed(1)).join('L')}" fill="none" stroke="${c}" stroke-width="3.5" stroke-linejoin="round"/></svg>`};
 A.forEach((e,i)=>{const b=$(`<button>${e.n}</button>`);b.onclick=()=>{HI=i;draw()};pk.append(b)});
 const txt=(x,y,s,z,f,o='')=>`<text x="${x.toFixed(1)}" y="${y.toFixed(1)}" font-size="${z.toFixed(1)}" text-anchor="middle" font-weight="800" fill="${f}"${o}>${s}</text>`,halo=` paint-order="stroke" stroke="${BG}" stroke-width="5" stroke-linejoin="round"`;
 function draw(){
  const e=A[HI],N=e.x.length,m=phone(),R=HR[e.n+m]??=[m?Math.max(0,N-12):0,N-1];R[1]=Math.min(R[1],N-1);
  const [a,b]=R,W=m?400:1020,H1=m?230:300,H2=m?196:214,n=b-a+1,cw=W/Math.max(n,m?6:8),x0=(W-cw*n)/2,X_=i=>x0+(i-a+.5)*cw,z=m?14:17;
  [...pk.children].forEach((k,i)=>{const on=i==HI;k.className=on?'on':'';k.setAttribute('aria-pressed',String(on));k.innerHTML=`${A[i].n}${mini(A[i],on?Y:'#8fc0ee')}`});
  h2.innerHTML=`<a href="#${e.h}">${e.n}</a> <span>(${/=/.test(e.u)?e.u:`단위: ${e.u}, 최근 1년 합`})</span>`;
  /* 칸이 좁으면 숫자와 날짜를 최신 분기부터 띄엄띄엄 단다 */
  const v=e.v.slice(a,b+1),W1=Math.max(...v.map(q=>tw(nm(q),z))),W2=Math.max(...e.y.slice(a,b+1).map(q=>q==null?0:tw(q,z))),ev=w=>Math.max(1,Math.ceil(w*.72/cw)),k1=ev(W1),k2=ev(W2),k3=Math.max(1,Math.ceil((m?13:14)/cw)),zf=(t,k)=>Math.min(z,z*(cw*k-2)/tw(t,z));
  const mx=Math.max(...v.map(q=>q||0))||1,bh=q=>q/mx*(H1-40),yy=e.y.slice(a,b+1).filter(q=>q!=null),cl=q=>Math.max(-100,Math.min(300,q)),hi=Math.max(30,...yy.map(cl)),lo=Math.min(-20,...yy.map(cl)),y0=H1+(m?64:70),yp=q=>y0+(hi-cl(q))*(H2-56)/(hi-lo),AX=y0+H2-14,H=AX+(m?46:52);
  let s='';for(let i=a;i<=b;i++){if(e.x[i][0]=='1'&&i>a)s+=`<path d="M${X_(i)-cw/2} 0V${AX}" stroke="#2a3540" stroke-width="2"/>`;if(!((b-i)%k3))s+=`<text transform="translate(${X_(i)+5},${AX+6}) rotate(-90)" text-anchor="end" font-size="${m?13:15}" font-weight="700" fill="#fff">${e.x[i]}</text>`}
  for(let i=a;i<=b;i++){const q=e.v[i];if(q==null)continue;s+=`<rect class="b" data-i="${i}" x="${X_(i)-cw*.41}" y="${H1-bh(q)}" width="${cw*.82}" height="${bh(q)}" fill="${i==N-1?Y:C}"/>`;if(!((b-i)%k1))s+=txt(X_(i),H1-bh(q)-7,nm(q),zf(nm(q),k1),'#fff')}
  s+=`<text x="0" y="${H1+(m?32:36)}" font-size="${m?18:22}" font-weight="800" fill="#fff">YoY <tspan font-size="${m?14:17}" font-weight="700">(단위: %)</tspan></text><path d="M0 ${yp(0)}H${W}" stroke="#8b98a4" stroke-width="2"/>`;
  let d='',pen='M';for(let i=a;i<=b;i++){if(e.y[i]==null){pen='M';continue}d+=pen+X_(i).toFixed(1)+' '+yp(e.y[i]).toFixed(1);pen='L'}s+=`<path d="${d}" fill="none" stroke="#fff" stroke-width="3" stroke-linejoin="round"/>`;
  for(let i=a;i<=b;i++){const q=e.y[i];if(q!=null)s+=`<circle class="${yc(q)}" cx="${X_(i)}" cy="${yp(q)}" r="${cw<16?4:6.3}" stroke="#fff" stroke-width="1.5"/>`}
  for(let i=a;i<=b;i++){const q=e.y[i];if(q!=null&&!((b-i)%k2))s+=txt(Math.min(X_(i),W-tw(q,zf(q,k2))/2-1),yp(q)+(q>=0?-12:24),q,zf(q,k2),HL(q),halo)}
  el.innerHTML=`<svg viewBox="0 0 ${W} ${H}"><rect class="cur" y="0" width="${cw}" height="${H}" fill="#fff" opacity="0"/>${s}<rect class="sel" y="0" height="${H}" fill="${Y}" opacity=".16" width="0"/><rect class="ax" y="${AX}" width="${W}" height="${H-AX}" fill="transparent" style="cursor:ew-resize;touch-action:none"/></svg><div class="tip"></div>`;
  const [svg,tip]=el.children,cur=svg.querySelector('.cur'),sel=svg.querySelector('.sel'),ax=svg.querySelector('.ax'),at=t=>{const r=svg.getBoundingClientRect();return Math.max(a,Math.min(b,a+Math.floor(((t.clientX-r.left)/r.width*W-x0)/cw)))};
  const clr=()=>{tip.style.display='none';cur.setAttribute('opacity',0);svg.querySelectorAll('.b').forEach(t=>t.setAttribute('fill',+t.dataset.i==N-1?Y:C))};
  const show=t=>{clr();const i=at(t),q=e.y[i];if(e.v[i]==null)return;cur.setAttribute('x',X_(i)-cw/2);cur.setAttribute('opacity',.12);svg.querySelector(`.b[data-i="${i}"]`).setAttribute('fill','#fff');
   tip.innerHTML=`${e.x[i]}<br>${nm(e.v[i])}${/=/.test(e.u)?'':(e.u=='개'?'':' ')+e.u}${q==null?'':`<br><span style="color:${HL(q)}">YoY ${q>0?'+':''}${q}%</span>`}`;tip.style.display='block';
   const r=svg.getBoundingClientRect(),px=X_(i)/W*r.width,w=tip.offsetWidth;tip.style.top='6px';tip.style.left=Math.max(0,Math.min(r.width-w,px>r.width/2?px-w-20:px+20))+'px'};
  svg.onpointermove=show;svg.onpointerdown=show;svg.onpointerleave=clr;svg.ondblclick=()=>{R[0]=0;R[1]=N-1;draw()};
  let s0=null,s1;ax.onpointerdown=t=>{s0=s1=at(t);ax.setPointerCapture(t.pointerId)};
  ax.onpointermove=t=>{if(s0==null)return;s1=at(t);const l=Math.min(s0,s1);sel.setAttribute('x',X_(l)-cw/2);sel.setAttribute('width',s0==s1?0:cw*(Math.abs(s1-s0)+1))};
  ax.onpointerup=()=>{if(s0==null)return;const f=s0,g=s1;s0=null;if(g>f){R[0]=f;R[1]=g}else if(g<f){R[0]=Math.max(0,a-n);R[1]=R[0]+n-1}else return;draw()};ax.onpointercancel=()=>{s0=null;sel.setAttribute('width',0)}}
 draw();return box}

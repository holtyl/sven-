/* Presentation fallback for the v18 visual build. The original 15 plots,
   crop phase timings and sow/reap rules are unchanged. */
window.startFarm2D=async function(){
 if(document.documentElement.dataset.svenReady)return;
 const data=await fetch('./assets/visual-v18/farm-projection-03.json').then(r=>{if(!r.ok)throw Error('нет карты грядок');return r.json()});
 const pict=new Image();pict.src='./assets/visual-v18/farm-visual-03.jpg';await pict.decode();
 const by=s=>document.querySelector(s),info=by('#info'),pbutton=by('#plant'),hud=by('#hint');
 const stage=document.createElement('div');stage.id='farm-2d-stage';
 stage.style.cssText='position:fixed;left:0;right:0;overflow:hidden;background:#20271a;touch-action:none;overscroll-behavior:none';
 const cvs=document.createElement('canvas');cvs.id='farm-2d';cvs.setAttribute('aria-label','Двор Свена и пятнадцать грядок');
 cvs.style.cssText='position:absolute;inset:0;width:100%;height:100%;touch-action:none;overscroll-behavior:none;user-select:none;-webkit-user-select:none';
 pict.alt='';pict.draggable=false;
 pict.style.cssText='position:absolute;left:0;top:0;transform-origin:0 0;pointer-events:none;user-select:none;-webkit-user-select:none;width:'+data.width+'px;height:'+data.height+'px;max-width:none';
 stage.append(pict,cvs);document.body.prepend(stage);
 const ctx=cvs.getContext('2d');if(!ctx)throw Error('Canvas недоступен');
 const plots=data.plots.map(d=>({...d,userData:{planted:0,stage:-1}}));const duration=30000;
 let mode='view',harvest=0,selected=null,zoom=1,pan={x:0,y:0},metric=null,drag=null,frameId=0,growthTimer=0,touched=null,touchTimer=0;
 function showStage(p,s){p.userData.stage=s}
 function grow(p){if(p.userData.planted)return;p.userData.planted=Date.now();showStage(p,0);hud.textContent='Посеяно. Урожай созреет за 30 секунд.';drawSoon();planGrowth()}
 function collect(p){if(!p.userData.planted||Date.now()-p.userData.planted<duration)return;p.userData.planted=0;p.userData.stage=-1;by('#count').textContent=++harvest;hud.textContent='Урожай собран.';drawSoon();planGrowth()}
 function options(m){mode=mode===m?'view':m;info.style.display='none';selected=null;drawSoon();by('#sow').classList.toggle('active',mode==='sow');by('#reap').classList.toggle('active',mode==='reap');hud.textContent=mode==='sow'?'Проведи пальцем по свободной земле':mode==='reap'?'Проведи пальцем по золотой пшенице':'Выбери посев или сбор'}
 const limit=(v,lo,hi)=>Math.max(lo,Math.min(hi,v));
 function drawSoon(){if(!frameId)frameId=requestAnimationFrame(frame)}
 function planGrowth(){
  clearTimeout(growthTimer);
  const now=Date.now();let wait=Infinity;
  for(const p of plots){if(!p.userData.planted)continue;
   const age=now-p.userData.planted;
   if(age<duration)wait=Math.min(wait,(Math.floor(age/10000)+1)*10000-age);
  }
  if(Number.isFinite(wait))growthTimer=setTimeout(()=>{drawSoon();planGrowth()},Math.max(20,wait+10));
 }
 function frame(){
  frameId=0;
  const top=by('header').getBoundingClientRect().bottom,bottom=by('footer').getBoundingClientRect().top;
  stage.style.top=top+'px';stage.style.height=Math.max(1,bottom-top)+'px';
  const {width:w,height:h}=cvs.getBoundingClientRect(),d=Math.min(1.20,devicePixelRatio||1);
  if(!w||!h)return;
  const pw=Math.max(1,Math.round(w*d)),ph=Math.max(1,Math.round(h*d));
  if(cvs.width!==pw||cvs.height!==ph){cvs.width=pw;cvs.height=ph}
  // Draw the static farm exactly once as a single DOM image. The small
  // transparent canvas only draws crops, on demand, without any full-scene filter.
  const scale=Math.min(w/data.width,h/data.height)*zoom;
  const ex=Math.max(0,(data.width*scale-w)/2),ey=Math.max(0,(data.height*scale-h)/2);
  pan.x=limit(pan.x,-ex,ex);pan.y=limit(pan.y,-ey,ey);
  const a=(w-data.width*scale)/2+pan.x,b=(h-data.height*scale)/2+pan.y;
  metric={s:scale,a,b};
  pict.style.transform='translate('+a+'px,'+b+'px) scale('+scale+')';
  ctx.setTransform(1,0,0,1,0,0);ctx.clearRect(0,0,pw,ph);
  ctx.setTransform(d*scale,0,0,d*scale,d*a,d*b);
  const focus=touched||(info.style.display==='block'?selected:null);
  if(focus){
   ctx.lineWidth=2.6;ctx.strokeStyle='#f1cd76';ctx.fillStyle='rgba(213,169,83,.12)';
   ctx.beginPath();focus.poly.forEach(([x,y],j)=>j?ctx.lineTo(x,y):ctx.moveTo(x,y));ctx.closePath();ctx.fill();ctx.stroke();
  }
  for(const p of plots){if(!p.userData.planted)continue;const n=Math.min(3,Math.floor((Date.now()-p.userData.planted)/10000));showStage(p,n);
   const colors=['#829a41','#94a24e','#a5ab52','#d8a64b'];
   p.stems.forEach(([x,y],i)=>{
    const h=[7,15,24,30][n]+(i%4)*1.15;
    ctx.fillStyle='rgba(31,25,13,.28)';ctx.beginPath();ctx.ellipse(x+2,y,7,3,-.23,0,Math.PI*2);ctx.fill();
    for(let j=0;j<3;j++){
     const ox=(j-1)*2.8;ctx.strokeStyle=colors[n];ctx.lineWidth=n===0?1.8:1.55;ctx.beginPath();ctx.moveTo(x+ox,y);ctx.quadraticCurveTo(x+ox,y-h*.55,x+ox+(j-1)*3,y-h);ctx.stroke();
     ctx.strokeStyle=n===3?'#e2b958':'#92a947';ctx.lineWidth=n>1?2.2:1.25;
     ctx.beginPath();ctx.moveTo(x+ox,y-h*.39);ctx.lineTo(x+ox-4,y-h*.65);ctx.moveTo(x+ox,y-h*.54);ctx.lineTo(x+ox+4,y-h*.78);ctx.stroke();
     if(n>1){ctx.fillStyle=n===3?'#f0bd57':'#b7b66b';ctx.beginPath();ctx.ellipse(x+ox+(j-1)*3,y-h-2,2,5,(j-1)*.15,0,6.3);ctx.fill()}
    }
   });
  }
 }
 function over(x,y){if(!metric)return null;const rect=cvs.getBoundingClientRect();x=(x-rect.left-metric.a)/metric.s;y=(y-rect.top-metric.b)/metric.s;
  return plots.find(p=>{let hit=false;for(let i=0,j=p.poly.length-1;i<p.poly.length;j=i++){const [xi,yi]=p.poly[i],[xj,yj]=p.poly[j];if((yi>y)!==(yj>y)&&x<(xj-xi)*(y-yi)/(yj-yi)+xi)hit=!hit}return hit})
 }
 function act(p){
  if(!p)return;
  if(mode==='sow'&&!p.userData.planted)grow(p);
  if(mode==='reap'){
   if(p.userData.planted&&Date.now()-p.userData.planted<duration)hud.textContent='Пшеница ещё растёт.';
   else if(p.userData.planted)collect(p);
  }
  touched=p;drawSoon();clearTimeout(touchTimer);
  touchTimer=setTimeout(()=>{touched=null;drawSoon()},440);
 }
 function pick(p){if(!p){info.style.display='none';selected=null;drawSoon();return}selected=p;by('#objectName').textContent='Пшеница';by('#objectDesc').textContent=p.userData.planted?(p.userData.stage===3?'Готова к сбору':'Растёт…'):'Свободная земля';pbutton.hidden=!!p.userData.planted&&p.userData.stage!==3;pbutton.textContent=p.userData.planted?'Собрать':'Посадить';info.style.display='block';drawSoon()}
 cvs.onpointerdown=e=>{
  if(drag||e.isPrimary===false)return;
  try{cvs.setPointerCapture(e.pointerId)}catch{}
  drag={x:e.clientX,y:e.clientY,a:e.clientX,b:e.clientY,id:e.pointerId,moved:false};
  if(mode!=='view')act(over(e.clientX,e.clientY));
 };
 cvs.onpointermove=e=>{
  if(!drag||drag.id!==e.pointerId)return;
  const x=e.clientX,y=e.clientY;
  if(mode==='view'){
   if(!drag.moved&&Math.hypot(x-drag.a,y-drag.b)<8)return;
   drag.moved=true;pan.x+=x-drag.x;pan.y+=y-drag.y;drawSoon();
  }else{
   const n=Math.max(1,Math.ceil(Math.hypot(x-drag.x,y-drag.y)/6));
   for(let k=1;k<=n;k++)act(over(drag.x+(x-drag.x)*k/n,drag.y+(y-drag.y)*k/n));
  }
  drag.x=x;drag.y=y;
 };
 cvs.onpointerup=e=>{
  if(!drag||drag.id!==e.pointerId)return;
  if(mode==='view'&&!drag.moved&&Math.hypot(e.clientX-drag.a,e.clientY-drag.b)<8)pick(over(e.clientX,e.clientY));
  drag=null;
 };
 cvs.onpointercancel=e=>{if(drag?.id===e.pointerId)drag=null};cvs.onlostpointercapture=cvs.onpointercancel;
 pbutton.onclick=()=>{if(selected?.userData.planted)collect(selected);else if(selected)grow(selected);info.style.display='none';drawSoon()};
 by('#closeInfo').onclick=()=>{info.style.display='none';drawSoon()};
 by('#sow').onclick=()=>options('sow');by('#reap').onclick=()=>options('reap');
 by('#home').onclick=()=>{zoom=1;pan={x:0,y:0};info.style.display='none';drawSoon()};
 by('#plus').onclick=()=>{zoom=Math.min(2.25,zoom*1.20);drawSoon()};
 by('#minus').onclick=()=>{zoom=Math.max(1,zoom/1.20);drawSoon()};
 by('#full').onclick=async()=>{try{if(document.fullscreenElement){await document.exitFullscreen();return}if(document.documentElement.requestFullscreen){await document.documentElement.requestFullscreen();return}}catch{}hud.textContent='На iPhone: Safari → Поделиться → На экран «Домой»'};
 const label=document.createElement('span');label.textContent=' · режим 2D';label.title='Тот же двор, камера без поворота';by('header>small')?.append(label);
 by('#status').textContent='';document.documentElement.dataset.svenReady='1';document.documentElement.dataset.svenMode='2d';
 hud.textContent='Нажми «Посев», затем коснись грядки';
 if(typeof ResizeObserver==='function'){const observer=new ResizeObserver(drawSoon);observer.observe(by('header'));observer.observe(by('footer'))}
 window.addEventListener('resize',drawSoon,{passive:true});window.visualViewport?.addEventListener('resize',drawSoon,{passive:true});
 document.addEventListener('visibilitychange',()=>{drawSoon();planGrowth()});
 drawSoon();
};

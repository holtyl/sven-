/* Presentation fallback for the v18 visual build. The original 15 plots,
   crop phase timings and sow/reap rules are unchanged. */
window.startFarm2D=async function(){
 if(document.documentElement.dataset.svenReady)return;
 const data=await fetch('./assets/visual-v18/farm-projection.json').then(r=>{if(!r.ok)throw Error('нет карты грядок');return r.json()});
 const pict=new Image();pict.src='./assets/visual-v18/farm-visual.jpg';await pict.decode();
 const cvs=document.createElement('canvas');cvs.id='farm-2d';cvs.setAttribute('aria-label','Двор Свена и пятнадцать грядок');
 cvs.style.cssText='position:fixed;inset:0;width:100vw;height:100dvh;touch-action:none';document.body.prepend(cvs);
 const ctx=cvs.getContext('2d');if(!ctx)throw Error('Canvas недоступен');
 const by=s=>document.querySelector(s),info=by('#info'),pbutton=by('#plant'),hud=by('#hint');
 const plots=data.plots.map(d=>({...d,userData:{planted:0,stage:-1}}));const duration=30000;
 let mode='view',harvest=0,selected=null,zoom=1,pan={x:0,y:0},metric=null,drag=null;
 function showStage(p,s){p.userData.stage=s}
 function grow(p){if(p.userData.planted)return;p.userData.planted=Date.now();showStage(p,0)}
 function collect(p){if(!p.userData.planted||Date.now()-p.userData.planted<duration)return;p.userData.planted=0;p.userData.stage=-1;by('#count').textContent=++harvest}
 function options(m){mode=mode===m?'view':m;info.style.display='none';by('#sow').classList.toggle('active',mode==='sow');by('#reap').classList.toggle('active',mode==='reap');hud.textContent=mode==='sow'?'Проведи пальцем по свободной земле':mode==='reap'?'Проведи пальцем по золотой пшенице':'Выбери посев или сбор'}
 function frame(){
  const css=cvs.getBoundingClientRect(),w=css.width,h=css.height,d=Math.min(1.7,devicePixelRatio||1);
  if(cvs.width!==Math.round(w*d)||cvs.height!==Math.round(h*d)){cvs.width=Math.round(w*d);cvs.height=Math.round(h*d)}
  ctx.setTransform(d,0,0,d,0,0);
  ctx.fillStyle='#20271a';ctx.fillRect(0,0,w,h);
  ctx.save();ctx.filter='blur(18px) brightness(.40)';ctx.drawImage(pict,-8,-8,w+16,h+16);ctx.restore();
  const yTop=by('header').getBoundingClientRect().bottom,yBottom=by('footer').getBoundingClientRect().top;
  const s=Math.min(w/data.width,(yBottom-yTop)/data.height)*zoom;
  const a=(w-data.width*s)/2+pan.x,b=(Math.max(yTop,(yBottom+yTop-data.height*s)/2))+pan.y;
  metric={s,a,b};ctx.translate(a,b);ctx.scale(s,s);ctx.drawImage(pict,0,0);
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
  requestAnimationFrame(frame);
 }
 function over(x,y){if(!metric)return null;x=(x-metric.a)/metric.s;y=(y-metric.b)/metric.s;
  return plots.find(p=>{let hit=false;for(let i=0,j=p.poly.length-1;i<p.poly.length;j=i++){const [xi,yi]=p.poly[i],[xj,yj]=p.poly[j];if((yi>y)!==(yj>y)&&x<(xj-xi)*(y-yi)/(yj-yi)+xi)hit=!hit}return hit})
 }
 function act(p){if(!p)return;if(mode==='sow')grow(p);if(mode==='reap')collect(p)}
 function pick(p){if(!p){info.style.display='none';return}selected=p;by('#objectName').textContent='Пшеница';by('#objectDesc').textContent=p.userData.planted?(p.userData.stage===3?'Готова к сбору':'Растёт…'):'Свободная земля';pbutton.hidden=!!p.userData.planted&&p.userData.stage!==3;pbutton.textContent=p.userData.planted?'Собрать':'Посадить';info.style.display='block'}
 cvs.onpointerdown=e=>{cvs.setPointerCapture(e.pointerId);drag={x:e.clientX,y:e.clientY,a:e.clientX,b:e.clientY};if(mode!=='view')act(over(e.clientX,e.clientY))};
 cvs.onpointermove=e=>{if(!drag)return;const x=e.clientX,y=e.clientY;if(mode==='view'){pan.x+=x-drag.x;pan.y+=y-drag.y;}else{const n=Math.max(1,Math.ceil(Math.hypot(x-drag.x,y-drag.y)/5));for(let k=1;k<=n;k++)act(over(drag.x+(x-drag.x)*k/n,drag.y+(y-drag.y)*k/n));}drag.x=x;drag.y=y};
 cvs.onpointerup=e=>{if(drag&&mode==='view'&&Math.hypot(e.clientX-drag.a,e.clientY-drag.b)<7)pick(over(e.clientX,e.clientY));drag=null};cvs.onpointercancel=()=>drag=null;
 pbutton.onclick=()=>{if(selected?.userData.planted)collect(selected);else if(selected)grow(selected);info.style.display='none'};
 by('#closeInfo').onclick=()=>{info.style.display='none'};
 by('#sow').onclick=()=>options('sow');by('#reap').onclick=()=>options('reap');
 by('#home').onclick=()=>{zoom=1;pan={x:0,y:0};info.style.display='none'};
 by('#plus').onclick=()=>{zoom=Math.min(2.25,zoom*1.20)};
 by('#minus').onclick=()=>{zoom=Math.max(.81,zoom/1.20)};
 by('#full').onclick=async()=>{try{if(document.fullscreenElement){await document.exitFullscreen();return}if(document.documentElement.requestFullscreen){await document.documentElement.requestFullscreen();return}}catch{}hud.textContent='На iPhone: Safari → Поделиться → На экран «Домой»'};
 const label=document.createElement('span');label.textContent=' · режим 2D';label.title='Тот же двор, камера без поворота';by('header>small')?.append(label);
 by('#status').textContent='';document.documentElement.dataset.svenReady='1';document.documentElement.dataset.svenMode='2d';
 requestAnimationFrame(frame);
};

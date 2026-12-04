/* Presentation fallback for the v18 visual build. The original 15 plots,
   crop phase timings and sow/reap rules are unchanged. */
window.startFarm2D=async function(){
 if(document.documentElement.dataset.svenReady)return;
 const data=await fetch('./assets/visual-v18/farm-projection-09.json').then(r=>{if(!r.ok)throw Error('нет карты грядок');return r.json()});
 const pict=new Image();pict.src='./assets/visual-v18/farm-visual-09.jpg';await pict.decode();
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
 // Artwork only: independent seeded sprite variants reused at every stem anchor.
 // Painter order is based on screen-space root depth across the whole field.
 const rooted=plots.flatMap((p,plot)=>p.stems.map(([x,y],i)=>({p,x,y,v:((plot*31+i*17)^((plot+4)*11+i*3))&7})))
   .sort((a,b)=>a.y-b.y||a.x-b.x);
 const bushSprites=Array.from({length:4},()=>[]);
 const crownPalette=[
  {stem:'#4d662f',lit:'#a9bd61',dark:'#415931',base:'#748743',tip:'#bdc968'},
  {stem:'#536832',lit:'#afbe69',dark:'#415b34',base:'#778e49',tip:'#bbca72'},
  {stem:'#696e38',lit:'#c0bb71',dark:'#495e38',base:'#859654',tip:'#c7c883',ear:['#61683a','#929b59','#bec27c']},
  {stem:'#806138',lit:'#d9ae63',dark:'#555d36',base:'#a58b46',tip:'#dbbc68',ear:['#946034','#c89549','#edbf74']}
 ];
 const spriteW=39,spriteH=54,spriteX=19,spriteY=46,spriteRes=2;
 let shadowSprite;
 function canvasSprite(w,h){
  const c=document.createElement('canvas');c.width=w*spriteRes;c.height=h*spriteRes;
  const g=c.getContext('2d');if(g)g.setTransform(spriteRes,0,0,spriteRes,0,0);return {c,g};
 }
 function grad(g,x,y,X,Y,stops){
  const l=g.createLinearGradient?.(x,y,X,Y);
  if(!l||typeof l.addColorStop!=='function')return stops[Math.min(1,stops.length-1)][1];
  for(const [at,col] of stops)l.addColorStop(at,col);
  return l;
 }
 function drawBlade(g,x,y,tx,ty,width,palette,lit){
  const dx=tx-x,dy=ty-y,L=Math.hypot(dx,dy),sx=-dy/L,sy=dx/L;
  const mx=x+dx*.45,my=y+dy*.39;
  g.fillStyle=palette.dark;
  g.beginPath();g.moveTo(x,y);
  g.quadraticCurveTo(mx+sx*width,my+sy*width,tx,ty);
  g.quadraticCurveTo(mx-sx*width*.81,my-sy*width*.81,x,y);g.fill();
  g.fillStyle=grad(g,x,y,tx,ty,[[0,palette.dark],[.48,palette.base],[1,lit?palette.tip:palette.base]]);
  g.beginPath();g.moveTo(x,y-.12);
  g.quadraticCurveTo(mx+sx*width*.79,my+sy*width*.79,tx,ty);
  g.quadraticCurveTo(mx+sx*width*.105,my+sy*width*.105,x,y-.12);g.fill();
  if(lit){g.strokeStyle=palette.lit;g.lineWidth=.55;g.beginPath();g.moveTo(x,y-.5);
   g.quadraticCurveTo(mx+sx*width*.21,my+sy*width*.21,x+dx*.92,y+dy*.92);g.stroke();}
 }
 function grainEar(g,x,y,lean,s,palette,t){
  // Sunlit kernel shoulder against a visible, umber underside.
  const [shade,body,sun]=palette.ear, length=s===3?10.7:8.9, radius=s===3?3.24:2.67;
  const X=x+lean*3.2,Y=y-length;
  g.fillStyle=grad(g,x-radius,y,x+radius,y,[[0,sun],[.49,body],[1,shade]]);
  g.beginPath();g.moveTo(x,y+.9);
  g.quadraticCurveTo(x-radius*1.12,y-2.1,X-radius*.72,Y+3.15);
  g.quadraticCurveTo(X-radius*.50,Y+1.55,X,Y);
  g.quadraticCurveTo(X+radius*.94,Y+2.2,X+radius*.76,Y+4.2);
  g.quadraticCurveTo(x+radius*1.27,y-2.1,x,y+.9);g.fill();
  for(let j=0;j<4;j++){
   const f=(j+.63)/4, cx=x+(X-x)*f,cy=y+(Y-y)*f, mw=radius*(.77+.13*Math.sin(f*3.4));
   for(const d of [-1,1]){
    g.fillStyle=d<0?(j%2?sun:body):(j%2?body:shade);
    g.beginPath();g.ellipse(cx+d*mw*.51,cy,.94+mw*.20,1.57,d*.49+lean*.16,0,Math.PI*2);g.fill();
   }
   if((j+t)%3===0){
    const bx=cx-mw*.77,by=cy-.4;
    g.strokeStyle=body;g.lineWidth=s===3?.45:.38;
    g.beginPath();g.moveTo(bx,by);g.lineTo(bx-.93,by-2.1-(j%2)*.59);g.stroke();
   }
  }
  g.lineWidth=.52;g.strokeStyle=sun;
  g.beginPath();g.moveTo(X,Y+1);g.lineTo(X+lean*.83,Y-1.6);g.stroke();
 }
 function spriteFor(s,t){
  if(bushSprites[s][t])return bushSprites[s][t];
  const {c,g}=canvasSprite(spriteW,spriteH);if(!g)return null;
  const pal=crownPalette[s];let h0=[9.4,16.6,23.4,29.4][s];
  const seed=(t*5+3)%7,lean0=(seed-3)*.11;
  const shoots=s===0?2:3;
  // Draw rear side shoot, inner tall shoot, then the small forward shoot.
  const plan=[[-2.05,.81,-1.1], [0,1,.13], [2.22,.72,1]];
  if(shoots===2)plan.splice(1,1);
  g.lineCap='round';g.lineJoin='round';
  plan.forEach(([offset,short,d],i)=>{
   const x=spriteX+offset,y=spriteY+(i-1)*.5;
   const h=h0*short*(.975+.007*((t+i*3)%8));
   const lean=lean0+d*.32,tx=x+lean*h*.38,ty=y-h;
   const sx=x+lean*h*.12,sy=y-h*.57;
   g.strokeStyle=pal.dark;g.lineWidth=s<2?1.62:1.75;
   g.beginPath();g.moveTo(x,y);g.quadraticCurveTo(sx,sy,tx,ty);g.stroke();
   g.strokeStyle=grad(g,x,y,tx,ty,[[0,pal.stem],[.54,pal.base],[1,pal.lit]]);
   g.lineWidth=s===0?1.03:s===3?1.23:1.15;
   g.beginPath();g.moveTo(x-.28,y-.18);g.quadraticCurveTo(sx-.34,sy-.18,tx-.36,ty);g.stroke();
   const blades=s===0?2:3;
   for(let k=0;k<blades;k++){
    const f=.30+k*.194, sign=(k+i+t)%2?1:-1;
    const bx=x+(tx-x)*f*.71,by=y-h*f;
    const reach=[4.7,7,8.1,7.6][s]*(.73+h/h0*.25);
    drawBlade(g,bx,by,bx+sign*reach,by-h*(k===0?.34:.39)-1.16,
      (s===0?1.36:1.65)+(k===0?.75:0),pal,sign<0);
   }
   if(s>1)grainEar(g,tx,ty,lean,s,pal,t+i);
  });
  bushSprites[s][t]=c;return c;
 }
 function groundContact(){
  if(shadowSprite)return shadowSprite;
  const {c,g}=canvasSprite(30,12);if(!g)return null;
  const shade=g.createRadialGradient?.(15,6,.5,15,6,5.7);
  if(shade&&typeof shade.addColorStop==='function'){
   shade.addColorStop(0,'rgba(34,23,14,.35)');shade.addColorStop(.54,'rgba(34,23,14,.22)');
   shade.addColorStop(1,'rgba(34,23,14,0)');g.setTransform(spriteRes*2.1,0,0,spriteRes,-16.5*spriteRes,0);
   g.fillStyle=shade;g.fillRect(8,0,14,12);
  } else {g.fillStyle='rgba(34,23,14,.23)';g.beginPath();g.ellipse(15,6,10.1,2.6,0,0,Math.PI*2);g.fill()}
  shadowSprite=c;return c;
 }
 function paintWheatField(){
  const shadow=groundContact();
  if(shadow)for(const {p,x,y} of rooted)if(p.userData.planted){
   const spread=[.53,.69,.85,.95][Math.max(0,p.userData.stage)];
   ctx.drawImage(shadow,x-(15-1.12)*spread,y-(6-1.4)*spread,30*spread,12*spread);
  }
  for(const {p,x,y,v} of rooted)if(p.userData.planted){
   const c=spriteFor(Math.max(0,p.userData.stage),v);if(c)ctx.drawImage(c,x-spriteX,y-spriteY,spriteW,spriteH);
  }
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
  // Stage transitions are driven by the original single timer, not an idle animation loop.
  const now=Date.now();let anyCrop=false;
  for(const p of plots){if(!p.userData.planted)continue;const n=Math.min(3,Math.floor((now-p.userData.planted)/10000));showStage(p,n);anyCrop=true}
  if(anyCrop)paintWheatField();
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
 const label=document.createElement('span');label.textContent=' · визуальная проба';label.title='Тот же двор, камера без поворота';by('header>small')?.append(label);
 by('#status').textContent='';document.documentElement.dataset.svenReady='1';document.documentElement.dataset.svenMode='2d';
 hud.textContent='Нажми «Посев», затем коснись грядки';
 if(typeof ResizeObserver==='function'){const observer=new ResizeObserver(drawSoon);observer.observe(by('header'));observer.observe(by('footer'))}
 window.addEventListener('resize',drawSoon,{passive:true});window.visualViewport?.addEventListener('resize',drawSoon,{passive:true});
 document.addEventListener('visibilitychange',()=>{drawSoon();planGrowth()});
 drawSoon();
};

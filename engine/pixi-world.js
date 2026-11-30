import {Application,Container,Sprite,Texture,Graphics,Assets} from 'https://cdn.jsdelivr.net/npm/pixi.js@8.9.2/dist/pixi.mjs';
const app=new Application();
try{
await app.init({canvas,width:ww,height:hh,resolution:Math.min(devicePixelRatio,2),autoDensity:true,preference:'webgl',background:0x536747,antialias:false});
const world=new Container(),ground=new Container(),objects=new Container(),effects=new Container();app.stage.addChild(world);world.addChild(ground,objects,effects);objects.sortableChildren=true;
const root='assets/imported/', manifest=await fetch(root+'manifest.json').then(r=>r.json());
const textures=new Map();
async function load(p){try{let t=await Assets.load(root+p);t.source.scaleMode='nearest';textures.set(p,t);return t}catch{return null}}
const deco=manifest.filter(a=>a.path.startsWith('decorations_candidates/'));
await Promise.all(deco.slice(0,65).map(a=>load(a.path)));
function classify(a){let t=textures.get(a.path);if(!t)return '';let im=t.source.resource;if(!im)return '';let c=document.createElement('canvas');c.width=48;c.height=48;let q=c.getContext('2d',{willReadFrequently:true});try{q.drawImage(im,0,0,48,48)}catch{return ''}let d=q.getImageData(0,0,48,48).data,green=0,gray=0,n=0,opaque=0;for(let i=0;i<d.length;i+=4){if(d[i+3]<100)continue;n++;if(d[i+3]>240)opaque++;let r=d[i],g=d[i+1],b=d[i+2];if(g>r*1.12&&g>b*1.1)green++;if(Math.max(r,g,b)-Math.min(r,g,b)<28&&r>55)gray++}if(n<100||opaque>2200)return '';if(green/n>.24&&a.height>a.width*.8&&a.height>65)return 'tree';if(gray/n>.40&&a.width>65)return 'rock';return 'plant'}
let groups={tree:[],rock:[],plant:[]};for(let a of deco){let k='';try{k=classify(a)}catch{}if(k)groups[k].push(a.path)}
const atlas=await Assets.load('sven-assets.png');atlas.source.scaleMode='nearest';
const {Rectangle}=await import('https://cdn.jsdelivr.net/npm/pixi.js@8.9.2/dist/pixi.mjs');
let buildingTextures=[0,1,8].map(n=>new Texture({source:atlas.source,frame:new Rectangle(n%4*128,Math.floor(n/4)*128,128,128)}));
function n(x,y,k){let a=Math.floor(x/k),b=Math.floor(y/k),u=x/k-a,v=y/k-b;u=u*u*(3-2*u);v=v*v*(3-2*v);return (hash(a,b)*(1-u)+hash(a+1,b)*u)*(1-v)+(hash(a,b+1)*(1-u)+hash(a+1,b+1)*u)*v}
let key='',groundTexture,animated=[];
function clear(c){for(let a of c.removeChildren())a.destroy()}
function sprite(t,x,y,h,z){if(!t)return null;let a=new Sprite(t);a.anchor.set(.5,1);a.position.set(x,y);a.height=h;a.width=h*t.width/t.height;a.zIndex=z;objects.addChild(a);return a}
function shadow(x,y,w){let a=new Graphics().ellipse(x+5,y,w*.5,w*.12).fill({color:0x243622,alpha:.22});a.zIndex=y-.1;objects.addChild(a)}
function rebuild(){let k=season()+':'+s.tiles.map(t=>t.type+t.age+t.level).join('|');if(k===key)return;key=k;clear(ground);clear(objects);clear(effects);animated=[];if(groundTexture)groundTexture.destroy(true);
let c=document.createElement('canvas');c.width=W*T;c.height=H*T;let q=c.getContext('2d'),im=q.createImageData(c.width,c.height),d=im.data,p=[[83,111,62],[94,121,61],[132,113,63],[190,204,194]][season()];
function type(x,y){return s.tiles[y*W+x]?.type}
for(let y=0;y<c.height;y++)for(let x=0;x<c.width;x++){let tx=Math.floor(x/T),ty=Math.floor(y/T),t=type(tx,ty),v=(n(x,y,85)-.5)*43+(n(x,y,12)-.5)*19+(hash(x,y)-.5)*16;let r=p[0]+v,g=p[1]+v,b=p[2]+v*.65;let edge=1-Math.sqrt((x/T-29.5)**2/35+(y/T-8.5)**2/30)+(n(x,y,22)-.5)*.12;if(edge>0){let deep=Math.min(1,edge*5);r=72-36*deep+v*.25;g=132-49*deep+v*.25;b=119-15*deep+v*.3}else if(edge>-.055){r=143+v;g=130+v;b=88+v}if(t==='road'){let dist=Math.abs(y%T-16+Math.sin(x/34)*2);if(dist<8+n(x,y,8)*3){r=145+v;g=117+v;b=77+v}}if(t==='field'){r=103+v+(x%7<2?24:0);g=75+v;b=44+v}let i=(y*c.width+x)*4;d[i]=r;d[i+1]=g;d[i+2]=b;d[i+3]=255}q.putImageData(im,0,0);
for(let i=0;i<s.tiles.length;i++){let t=s.tiles[i],x=i%W*T,y=Math.floor(i/W)*T,u=hash(i,13),v=hash(i,37);if(t.type==='grass'||t.type==='forest'){for(let j=0;j<18;j++){let xx=x+hash(i,j+5)*T,yy=y+hash(j,i)*T;q.fillStyle=j%4===0?'#a2ad70':'#526e3c';q.fillRect(xx,yy,1,2)}}
let group=t.type==='forest'?'tree':t.type==='mountain'?'rock':t.type==='grass'&&u>.72?'plant':null;
if(group){let list=groups[group];if(!list.length)continue;if(group==='rock'&&u<.55)continue;let h=group==='tree'?48+u*28:group==='rock'?65+u*45:7+u*7;let xx=x+8+v*16,yy=y+20+u*10;let tex=textures.get(list[Math.floor(v*list.length)]);shadow(xx,yy,h*.5);let a=sprite(tex,xx,yy,h,yy);if(a&&group==='tree')animated.push({a,phase:i});}
else if(['house','store','mill','bakery','dock'].includes(t.type)){let tex=buildingTextures[t.type==='dock'?2:t.type==='store'||t.type==='mill'?1:0];shadow(x+16,y+28,48);sprite(tex,x+16,y+28,76+t.level*4,y+28)}
else if(t.type==='field'){for(let j=0;j<4;j++)for(let l=0;l<4;l++){let xx=x+5+j*7,yy=y+7+l*7;q.fillStyle=t.age>=3?'#d9b55a':'#91a950';q.fillRect(xx,yy-2-t.age,2,3+t.age)}}}
groundTexture=Texture.from(c);groundTexture.source.scaleMode='nearest';ground.addChild(new Sprite(groundTexture));
}
const marker=new Graphics();world.addChild(marker);
const waves=new Graphics();world.addChildAt(waves,1);
function draw(){rebuild();world.scale.set(zoom);world.position.set(ww/2-cx*zoom,hh/2-cy*zoom);marker.clear();if(selected>=0)marker.ellipse(selected%W*T+16,Math.floor(selected/W)*T+27,13,5).stroke({color:0xe9cd89,width:1.2})}
engine={draw,resize(){app.renderer.resize(ww,hh);draw()}};
for(const [i,name] of ['sven','astrid'].entries()){let im=document.createElement('img');im.src=root+'portraits/'+name+'.png';$('people').children[i].replaceChildren(im)}
app.ticker.maxFPS=30;app.ticker.add(()=>{let t=performance.now()/1000;for(let o of animated)o.a.rotation=Math.sin(t*.9+o.phase)*.008;waves.clear();for(let i=0;i<70;i++){let x=(24+hash(i,71)*11)*T,y=(3+hash(i,81)*11)*T;if((x/T-29.5)**2/35+(y/T-8.5)**2/30<.78)waves.rect(x+Math.sin(t+i)*3,y,4+hash(i,9)*8,1)}waves.fill({color:0xb5d7c5,alpha:.22})});
draw();resize();console.info('Pixi asset groups',Object.fromEntries(Object.entries(groups).map(([k,v])=>[k,v.length])));
}catch(e){$('log').textContent='Ошибка WebGL: '+e.message;console.error(e);throw e}

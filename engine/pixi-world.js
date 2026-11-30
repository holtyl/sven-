import {Application,Container,Sprite,Texture,Graphics,Assets,Rectangle} from './vendor/pixi.mjs';
const app=new Application();
try{
await app.init({canvas,width:ww,height:hh,resolution:Math.min(devicePixelRatio,2),autoDensity:true,preference:'webgl',background:0x26382e,antialias:false});
const world=new Container(),ground=new Container(),objects=new Container(),effects=new Container();app.stage.addChild(world);world.addChild(ground,objects,effects);objects.sortableChildren=true;
const root='assets/imported/', manifest=await fetch(root+'manifest.json').then(r=>r.json());
const textures=new Map();
async function load(p){try{let t=await Assets.load(root+p);t.source.scaleMode='nearest';textures.set(p,t);return t}catch{return null}}
const deco=manifest.filter(a=>a.path.startsWith('decorations_candidates/'));
await Promise.all(deco.map(a=>Promise.race([load(a.path),new Promise(resolve=>setTimeout(resolve,4500))])));
const ids={tree:[],rock:[0,2,3,11,46,53,57,60,63],plant:[4,5,7,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31,33,34,35,36,38,39,40],snow:[37,58,59],autumn:[41,43,44,45,47,48,51,52],yard:[61,72,73,74,76,83,86,87,90,112,115,117]};const groups=Object.fromEntries(Object.entries(ids).map(([k,v])=>[k,v.map(i=>'decorations_candidates/'+String(i).padStart(3,'0')+'.png')]));
const atlas=await Assets.load('sven-assets.png');atlas.source.scaleMode='nearest';

const treeTextures=[new Texture({source:atlas.source,frame:new Rectangle(302,0,51,128)}),new Texture({source:atlas.source,frame:new Rectangle(432,0,48,128)})];const mountainTexture=new Texture({source:atlas.source,frame:new Rectangle(0,172,126,84)});let buildingTextures=[0,1,8].map(n=>new Texture({source:atlas.source,frame:new Rectangle(n%4*128,Math.floor(n/4)*128,128,128)}));
function n(x,y,k){let a=Math.floor(x/k),b=Math.floor(y/k),u=x/k-a,v=y/k-b;u=u*u*(3-2*u);v=v*v*(3-2*v);return (hash(a,b)*(1-u)+hash(a+1,b)*u)*(1-v)+(hash(a,b+1)*(1-u)+hash(a+1,b+1)*u)*v}
let key='',groundTexture,animated=[],lights=[]; const glowCanvas=document.createElement('canvas');glowCanvas.width=glowCanvas.height=96;const gc=glowCanvas.getContext('2d'),grad=gc.createRadialGradient(48,48,0,48,48,48);grad.addColorStop(0,'rgba(255,184,76,.65)');grad.addColorStop(.35,'rgba(232,139,40,.25)');grad.addColorStop(1,'rgba(232,139,40,0)');gc.fillStyle=grad;gc.fillRect(0,0,96,96);const glowTexture=Texture.from(glowCanvas);function lamp(x,y,size){let a=new Sprite(glowTexture);a.anchor.set(.5);a.position.set(x,y);a.width=a.height=size;a.blendMode='add';effects.addChild(a);lights.push(a)}
function clear(c){for(let a of c.removeChildren())a.destroy()}
function sprite(t,x,y,h,z){if(!t)return null;let a=new Sprite(t);a.anchor.set(.5,1);a.position.set(x,y);a.height=h;a.width=h*t.width/t.height;a.zIndex=z;objects.addChild(a);return a}
function shadow(x,y,w){let a=new Graphics().ellipse(x+w*.22,y+2,w*.67,w*.20).fill({color:0x18271e,alpha:.14}).ellipse(x+3,y,w*.40,w*.11).fill({color:0x15251b,alpha:.27});a.zIndex=y-.1;objects.addChild(a)}
function rebuild(){let k=season()+':'+s.tiles.map(t=>t.type+t.age+t.level).join('|');if(k===key)return;key=k;clear(ground);clear(objects);clear(effects);animated=[];lights=[];if(groundTexture)groundTexture.destroy(true);
let c=document.createElement('canvas');c.width=W*T;c.height=H*T;let q=c.getContext('2d'),im=q.createImageData(c.width,c.height),d=im.data,p=[[65,83,49],[76,94,48],[112,91,53],[167,181,172]][season()];
function type(x,y){return s.tiles[y*W+x]?.type}
for(let y=0;y<c.height;y++)for(let x=0;x<c.width;x++){let tx=Math.floor(x/T),ty=Math.floor(y/T),t=type(tx,ty),v=(n(x,y,85)-.5)*43+(n(x,y,12)-.5)*19+(hash(x,y)-.5)*16;let moss=n(x,y,27),soil=n(x,y,57),shade=t==='forest'?12:0;let r=p[0]+v-shade+(soil>.65?17:0),g=p[1]+v-shade+(moss>.6?9:0),b=p[2]+v*.65-shade*.6; if(t==='mountain'){r=83+v;g=85+v;b=76+v} if(t==='house'){r=104+v;g=89+v;b=61+v}let edge=1-Math.sqrt((x/T-29.5)**2/35+(y/T-8.5)**2/30)+(n(x,y,22)-.5)*.12;if(edge>0){let deep=Math.min(1,edge*5);r=52-27*deep+v*.25;g=100-45*deep+v*.25;b=103-21*deep+v*.3}else if(edge>-.055){r=143+v;g=130+v;b=88+v}if(t==='road'){let dist=Math.abs(y%T-16+Math.sin(x/34)*2);if(dist<8+n(x,y,8)*3){r=119+v;g=100+v;b=73+v;if(hash(x,y)>.94){r+=25;g+=22;b+=18}}}if(t==='field'){r=103+v+(x%7<2?24:0);g=75+v;b=44+v}let i=(y*c.width+x)*4;d[i]=r;d[i+1]=g;d[i+2]=b;d[i+3]=255}q.putImageData(im,0,0);
for(let i=0;i<s.tiles.length;i++){let t=s.tiles[i],x=i%W*T,y=Math.floor(i/W)*T,u=hash(i,13),v=hash(i,37);if(t.type==='grass'||t.type==='forest'){for(let j=0;j<30;j++){let xx=x+hash(i,j+5)*T,yy=y+hash(j,i)*T;q.fillStyle=j%5===0?'#899455':j%3===0?'#394c30':'#657747';q.fillRect(xx,yy,1,1+j%3)}}
let group=t.type==='forest'?'tree':t.type==='mountain'?'rock':t.type==='grass'&&u>.80?'plant':null;
if(group){let list=groups[group];if(!list.length&&group!=='tree')continue;if(group==='rock'&&u<.72)continue;let h=group==='tree'?65+u*35:group==='rock'?55+u*30:5+u*6;let xx=x+8+v*16,yy=y+20+u*10;let tex=group==='tree'?treeTextures[Math.floor(v*2)]:group==='rock'?mountainTexture:textures.get(list[Math.floor(v*list.length)]);shadow(xx,yy,h*.5);let a=sprite(tex,xx,yy,h,yy);if(a&&group==='tree'){a.tint=v>.5?0xc1c6a4:0xa9b7a0;animated.push({a,phase:i});if(n(x,y,100)>.54&&u>.25){let sx=xx+12,sy=yy+9;shadow(sx,sy,20);let b=sprite(treeTextures[1-Math.floor(v*2)],sx,sy,h*.68,sy);if(b)b.tint=0xa5b29a}}}
else if(['house','store','mill','bakery','dock'].includes(t.type)){let tex=buildingTextures[t.type==='dock'?2:t.type==='store'||t.type==='mill'?1:0];shadow(x+16,y+28,48);sprite(tex,x+16,y+28,112+t.level*5,y+28);if(t.type==='house'){lamp(x+7,y+10,38);lamp(x+31,y+16,30);for(const [id,dx,dy,h] of [[74,-25,2,9],[86,23,3,8],[73,19,10,15],[61,-28,-6,12]]){let p='decorations_candidates/'+String(id).padStart(3,'0')+'.png';sprite(textures.get(p),x+16+dx,y+28+dy,h,y+28+dy)}}}
else if(t.type==='field'){for(let j=0;j<4;j++)for(let l=0;l<4;l++){let xx=x+5+j*7,yy=y+7+l*7;q.fillStyle=t.age>=3?'#d9b55a':'#91a950';q.fillRect(xx,yy-2-t.age,2,3+t.age)}}}
groundTexture=Texture.from(c);groundTexture.source.scaleMode='nearest';ground.addChild(new Sprite(groundTexture));
}
const marker=new Graphics();world.addChild(marker);
const waves=new Graphics();world.addChildAt(waves,1);
function draw(){rebuild();world.scale.set(zoom);world.position.set(ww/2-cx*zoom,hh/2-cy*zoom);marker.clear();if(selected>=0)marker.ellipse(selected%W*T+16,Math.floor(selected/W)*T+27,13,5).stroke({color:0xe9cd89,width:1.2})}
engine={draw,resize(){app.renderer.resize(ww,hh);draw()}};
for(const [i,name] of ['sven','astrid'].entries()){let im=document.createElement('img');im.src=root+'portraits/'+name+'.png';$('people').children[i].replaceChildren(im)}
app.ticker.maxFPS=30;app.ticker.add(()=>{let t=performance.now()/1000;for(let i=0;i<lights.length;i++)lights[i].alpha=.65+Math.sin(t*3+i)*.12;for(let o of animated)o.a.rotation=Math.sin(t*.9+o.phase)*.008;waves.clear();for(let i=0;i<70;i++){let x=(24+hash(i,71)*11)*T,y=(3+hash(i,81)*11)*T;if((x/T-29.5)**2/35+(y/T-8.5)**2/30<.78)waves.rect(x+Math.sin(t+i)*3,y,4+hash(i,9)*8,1)}waves.fill({color:0xb5d7c5,alpha:.22})});
draw();resize();console.info('Pixi asset groups',Object.fromEntries(Object.entries(groups).map(([k,v])=>[k,v.length])));
}catch(e){$('log').textContent='Ошибка WebGL: '+e.message;console.error(e);throw e}

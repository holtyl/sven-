import fs from 'node:fs/promises';
import vm from 'node:vm';
import assert from 'node:assert/strict';
import {join} from 'node:path';
const base=process.argv[2]||'assets/visual-v18';
const data=JSON.parse(await fs.readFile(join(base,'farm-projection-09.json'),'utf8'));
const s=await fs.readFile(join(base,process.argv[3]||'farm-scene09.js'),'utf8');
const W=390,H=645,TOP=112;
const fn=()=>{};
const voidCtx=new Proxy({}, {get:(_,k)=>fn,set:()=>true});
const nodes=new Map();const nodesCreated=[];
class El{
 constructor(name){this.name=name;this.style={}; this.children=[]; this.classList={toggle:fn};this.textContent='0';nodesCreated.push(this);}
 append(...ns){this.children.push(...ns)}
 setAttribute(){} setPointerCapture(){}
 getContext(){return voidCtx}
 getBoundingClientRect(){return this.name==='header'?{bottom:TOP}:this.name==='footer'?{top:TOP+H}:{width:W,height:H,left:0,top:TOP}}
}
for(const n of ['header','footer','#info','#plant','#hint','#sow','#reap','#count','#status','#objectName','#objectDesc','header>small','#closeInfo','#home','#plus','#minus','#full'])nodes.set(n,new El(n));
const doc={documentElement:{dataset:{}},querySelector:q=>nodes.get(q),createElement:n=>new El(n),body:{prepend:fn},addEventListener:fn};
class Img extends El{constructor(){super('image')}async decode(){}}
let time=100000,frames=[],timers=new Map(),next=1;
const scope={console,window:{addEventListener:fn},document:doc,Image:Img,devicePixelRatio:3,
 fetch:async()=>({ok:true,json:async()=>data}),requestAnimationFrame:f=>{frames.push(f);return next++},
 Date:{now:()=>time},Math,clearTimeout:i=>timers.delete(i),setTimeout:(f,ms)=>{timers.set(next,{f,ms});return next++}};
vm.runInNewContext(s,scope);
await scope.window.startFarm2D();
function paint(){while(frames.length){const f=frames.shift();f();}}
paint();assert.equal(frames.length,0);assert.equal(timers.size,0);assert.equal(nodesCreated.filter(x=>x.name==='image').length,1);
const c=nodesCreated.find(x=>x.name==='canvas');const scale=Math.min(W/data.width,H/data.height);
const xoff=(W-data.width*scale)/2,yoff=TOP+(H-data.height*scale)/2;
assert.equal(data.plots.length,15);
assert.equal(data.plots.reduce((n,p)=>n+p.stems.length,0),180);
for(const p of data.plots){
 for(const [xx,yy] of p.poly) assert.ok(xx>10&&xx<data.width-10&&yy>10&&yy<data.height-10, 'Plot clipped by new camera');
 const center=p.poly.reduce((a,v)=>[a[0]+v[0]/4,a[1]+v[1]/4],[0,0]);
 const ev={clientX:xoff+center[0]*scale,clientY:yoff+center[1]*scale,pointerId:1,isPrimary:true};
 c.onpointerdown(ev);c.onpointerup(ev);assert.equal(nodes.get('#plant').textContent,'Посадить');
 nodes.get('#plant').textContent='reset';nodes.get('#closeInfo').onclick();
}
paint();
const q=data.plots[6].poly;const [x,y]=q.reduce((a,v)=>[a[0]+v[0]/4,a[1]+v[1]/4],[0,0]);
function e(dx=0,dy=0){return {clientX:xoff+x*scale+dx,clientY:yoff+y*scale+dy,pointerId:2,isPrimary:true}}
c.onpointerdown(e());c.onpointerup(e());assert.equal(nodes.get('#plant').textContent,'Посадить');
nodes.get('#plant').onclick();paint();assert.match(nodes.get('#hint').textContent,/Посеяно/);assert.equal(timers.size,1);
time+=29999;nodes.get('#reap').onclick();c.onpointerdown(e());c.onpointerup(e());assert.equal(nodes.get('#count').textContent,'0');
time++;c.onpointerdown(e());c.onpointerup(e());assert.equal(nodes.get('#count').textContent,1);paint();assert.equal(timers.size,1);
const im=nodesCreated.find(x=>x.name==='image'),original=im.style.transform;
nodes.get('#reap').onclick();c.onpointerdown(e());c.onpointermove(e(140,200));c.onpointerup(e(140,200));paint();assert.equal(im.style.transform,original);
nodes.get('#plus').onclick();paint();assert.notEqual(im.style.transform,original);
nodes.get('#home').onclick();paint();assert.equal(im.style.transform,original);
console.log('PASS: 390px viewport, idle no frames or timers, one image, 15 selectable plots, 180 stem anchors, sow/harvest 30s, bounded drag, zoom/reset.');

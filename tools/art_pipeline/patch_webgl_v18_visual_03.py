"""Sven v18 graphics-only WebGL revision based on 5c9a834. No gameplay edits."""
from pathlib import Path
from argparse import ArgumentParser
p=ArgumentParser(description=__doc__)
p.add_argument("source",nargs="?",type=Path,default=Path("/tmp/sven-v3/v18.orig.html"))
p.add_argument("output",nargs="?",type=Path,default=Path("/tmp/sven-v3/webgl-result.html"))
args=p.parse_args()
original=args.source.read_text()
html=original

def repl(a,b):
    global html
    if html.count(a)!=1: raise ValueError(f"Expected one marker: {a[:86]}")
    html=html.replace(a,b,1)

def section(start,end,replacement):
    global html
    if html.count(start)!=1 or html.count(end)!=1: raise ValueError((start,end))
    a=html.index(start);z=html.index(end,a+len(start));html=html[:a]+replacement+html[z:]

repl('ТЕСТ ГРАФИКИ · 02','ТЕСТ ГРАФИКИ · 03')
repl("farm-2d.js?v=2","farm-2d.js?v=3")
repl("version:'v18-visual-01'","version:'v18-visual-03'")
repl("(async()=>{try{if(new URLSearchParams","(async()=>{let pendingRenderer;try{if(new URLSearchParams")
section("const scene=new T.Scene();","const library=",'''const scene=new T.Scene();scene.background=new T.Color(0x839d94);scene.fog=new T.FogExp2(0x839d94,.018);
const mobile=matchMedia('(pointer:coarse)').matches||innerWidth<800;
const maxDPR=Math.min(devicePixelRatio,mobile?1.07:1.35);
const renderer=pendingRenderer=new T.WebGLRenderer({antialias:!mobile,powerPreference:'low-power'});
renderer.setPixelRatio(maxDPR);renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;
renderer.shadowMap.autoUpdate=false;renderer.shadowMap.needsUpdate=true;
renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.02;
renderer.domElement.dataset.svenWebgl='1';document.body.prepend(renderer.domElement);
T.Cache.enabled=true;
const camera=new T.OrthographicCamera(-8,8,8,-8,.1,100);let target=new T.Vector3(-.85,0,1.20),zoom=1.04;
scene.add(new T.HemisphereLight(0xdce9f2,0xa49369,1.55));
const sun=new T.DirectionalLight(0xffe1bd,2.10);sun.position.set(-9,14,6);sun.target.position.set(.4,0,1.5);sun.castShadow=true;
sun.shadow.mapSize.set(mobile?1024:1536,mobile?1024:1536);sun.shadow.radius=2;
Object.assign(sun.shadow.camera,{left:-12,right:12,top:12,bottom:-12,near:1,far:37});
sun.shadow.normalBias=.015;sun.shadow.bias=-.00020;scene.add(sun,sun.target);
''')
repl('t.anisotropy=Math.min(4,renderer.capabilities.getMaxAnisotropy())','t.anisotropy=Math.min(mobile?2:4,renderer.capabilities.getMaxAnisotropy())')
section('// Terrain: world-space','let land=new T.Mesh',r'''// Continuous land under the same fixed gameplay plot grid. No four-sided yard border.
const ground=new T.PlaneGeometry(90,90,132,132);ground.rotateX(-Math.PI/2);
let pos=ground.attributes.position,colors=[];
const turfA=new T.Color(0x728653),turfB=new T.Color(0xa3a86b),turfC=new T.Color();
for(let i=0;i<pos.count;i++){let x=pos.getX(i),z=pos.getZ(i);pos.setY(i,elevation(x,z));
 let v=.48+.22*Math.sin(x*.63)*Math.cos(z*.61)+.15*Math.sin(z*1.35+x*.68);
 turfC.lerpColors(turfA,turfB,v);colors.push(turfC.r,turfC.g,turfC.b)}
ground.computeVertexNormals();ground.setAttribute('color',new T.Float32BufferAttribute(colors,3));
let gm=new T.MeshStandardMaterial({vertexColors:true,...surface('grass',34),normalScale:new T.Vector2(.44,.44)});
gm.onBeforeCompile=s=>{
 s.uniforms.earthTex={value:surface('trail').map};
 s.vertexShader='varying vec3 terrainP;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nterrainP=position;');
 s.fragmentShader=`varying vec3 terrainP; uniform sampler2D earthTex;
 float lineD(vec2 p,vec2 a,vec2 b){vec2 d=b-a;return length(p-a-d*clamp(dot(p-a,d)/dot(d,d),0.,1.));}
 ` +s.fragmentShader.replace('#include <map_fragment>',`#include <map_fragment>
 vec2 p=terrainP.xz;
 float n=.54*sin(p.x*1.91+sin(p.y*1.27))*cos(p.y*1.83)+.24*sin(p.x*6.1+p.y*4.4)+.12*sin(p.x*11.-p.y*9.03);
 vec2 mainP=p;mainP.y-=.14*sin(p.x*.91)+.065*cos(p.x*1.71);
 float roadD=lineD(mainP,vec2(-7.75,2.03),vec2(7.15,1.94))-(.51+.11*sin(p.x*.6+.6));
 float sideD=min(min(lineD(p,vec2(-1.68,.14),vec2(-1.61,2.03))-.367,lineD(p,vec2(4.35,-.45),vec2(4.27,2.04))-.347),
                 min(lineD(p,vec2(2.45,1.20),vec2(2.37,2.01))-.276,lineD(p,vec2(-1.97,1.94),vec2(-1.98,3.57))-.35));
 float road=1.-smoothstep(-.17,.20,min(roadD,sideD)+n*.112);
 float sw=1.-smoothstep(.74,1.37,length((p-vec2(-1.62,.46))/vec2(.97,.62))+n*.095);
 float well=1.-smoothstep(.58,1.34,length((p-vec2(2.45,.78))/vec2(.81,.71))+n*.14);
 float barn=1.-smoothstep(.67,1.36,length((p-vec2(4.30,-.56))/vec2(1.09,.83))+n*.116);
 float work=1.-smoothstep(.56,1.44,length((p-vec2(-3.46,-.90))/vec2(1.05,.82))+n*.18);
 float wear=max(road*.92,max(max(sw*.71,well*.56),max(barn*.66,work*.51)));
 vec3 grass=diffuseColor.rgb*(.995+.096*n);
 vec3 earth=texture2D(earthTex,p*.89).rgb*vec3(.69,.57,.42);
 diffuseColor.rgb=mix(grass,earth,wear);
 `)};
''')
section('// Solid layered branch clusters','const plots=[],duration=', '''// Solid boughs (no cutout textures): five spruce habits, drooping spines and side sprays.
const treeModels=[],heroSpruce=[];const barkM=am('bark',0xa59a87);
const foliageM=new T.MeshStandardMaterial({vertexColors:true,roughness:1,side:T.DoubleSide});
function treeGeometry(type,low){
 let v=[],c=[],s=(type*97+21)>>>0;
 const r=()=>((s=(s*1664525+1013904223)>>>0)/4294967296);
 const spread=[.233,.203,.258,.225,.197][type],TIER=low?6:10,TAU=Math.PI*2;
 function tri(a,b,d,col,tint=1){
  v.push(...a,...b,...d);for(let i=0;i<3;i++)c.push(col.r*tint,col.g*tint,col.b*tint);
 }
 const dark=new T.Color(),light=new T.Color();
 for(let j=0;j<TIER;j++){
  const k=j/TIER,h=.145+.801*Math.pow(k,.88),n=(low?5:j<6?8:6);
  let rad=spread*Math.pow(1-h,.77)*(.91+.23*r()),az=TAU*r()+j*2.199;
  for(let q=0;q<n;q++){
   const a=az+q*TAU/n+(r()-.5)*.26,dx=Math.cos(a),dz=Math.sin(a),sx=-dz,sz=dx;
   const L=rad*(.76+.48*r()),lo=.032+.024*(1-h),w=L*(low?.29:.322);
   const root=[0,h,0],stem=[dx*L*.54,h+lo*.27,dz*L*.54];
   const tip=[dx*L,h-lo*.66,dz*L],midL=[stem[0]+sx*w,stem[1]-lo*.77,stem[2]+sz*w],midR=[stem[0]-sx*w,stem[1]-lo*.77,stem[2]-sz*w];
   dark.setHSL(.303+(r()-.5)*.044,.29+r()*.13,.154+.08*r()+.048*h);
   light.copy(dark).multiplyScalar(1.15);
   tri(root,midL,stem,dark,.84);tri(root,stem,midR,dark,.89);
   tri(stem,midL,tip,light);tri(stem,tip,midR,light,.94);
   if(!low)for(let b of [-1,1])for(let m=0;m<3;m++){
    const t=(.33+m*.205),ww=w*(.84-m*.17);
    const h2=h+lo*.34*Math.sin(t*Math.PI)-lo*t*.36;
    const P=[dx*L*t,h2,dz*L*t],Q=[P[0]+dx*L*.21+sx*ww*b,h2-lo*(.89-.1*m),P[2]+dz*L*.21+sz*ww*b],R=[P[0]+dx*L*.23,h2-.012,P[2]+dz*L*.23];
    tri(P,Q,R,m===2?light:dark,.88+r()*.20);
   }
  }
 }
 // Tapered tips instead of the same blunt ring on all variants.
 dark.setHSL(.307,.32,.27);
 for(let i=0;i<6;i++){let a=i*TAU/6,b=(i+1)*TAU/6;
  tri([Math.cos(a)*.037,.887,Math.sin(a)*.037],[Math.cos(b)*.037,.887,Math.sin(b)*.037],[.002,1.016,0],dark,.94);
 }
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(v,3));g.setAttribute('color',new T.Float32BufferAttribute(c,3));g.computeVertexNormals();return g;
}
for(let i=0;i<5;i++)treeModels.push([treeGeometry(i,false),treeGeometry(i,true)]);
const trunkGeo=new T.CylinderGeometry(.008,.035,1,7);trunkGeo.translate(0,.5,0);
const trees=Array.from({length:5},()=>[]);
for(let i=0;i<98;i++){
 let x=(rand()-.5)*45,z=(rand()-.5)*44;
 if((Math.abs(z-2)<1.45 && Math.abs(x)<9)||Math.abs(x)<8.1&&Math.abs(z)<7.8)continue;
 trees[i%5].push([x,z,1.8+rand()*3.88,rand()*6.283]);
}
const farTrunks=new T.InstancedMesh(trunkGeo,barkM,trees.reduce((a,b)=>a+b.length,0)),stamp=new T.Object3D();let trunkCount=0;
for(let type=0;type<trees.length;type++){
 if(!trees[type].length)continue;
 const group=new T.InstancedMesh(treeModels[type][1],foliageM,trees[type].length);
 trees[type].forEach(([x,z,h,a],i)=>{
  stamp.position.set(x,elevation(x,z),z);stamp.rotation.y=a;stamp.scale.set(h*.94,h,h*.94);stamp.updateMatrix();
  group.setMatrixAt(i,stamp.matrix);farTrunks.setMatrixAt(trunkCount++,stamp.matrix);
 });
 group.instanceMatrix.needsUpdate=true;group.computeBoundingSphere();scene.add(group);
}
farTrunks.instanceMatrix.needsUpdate=true;farTrunks.computeBoundingSphere();scene.add(farTrunks);
for(let [x,z,H,type] of [[-5.35,-3.38,3.56,0],[-4.3,-4.78,3.01,1],[-6.45,-4.81,4.24,0],[5.12,-3.94,3.14,2],[6.09,-4.60,3.89,0],[6.40,.71,2.37,1],[-6.37,.58,2.55,2]]){
 let p=groupAt(x,elevation(x,z),z,scene);p.scale.set(H*.97,H,H*.97);p.rotation.y=H*2.4;
 art(trunkGeo,barkM,0,0,0,p);const crown=art(treeModels[type][0],foliageM,0,0,0,p);
 heroSpruce.push({p,crown,type,lod:0});
}
function updateLOD(){
 for(let t of heroSpruce){
  const d=Math.hypot(t.p.position.x-target.x,t.p.position.z-target.z)*zoom, lod=d>(t.lod?13:15)?1:0;
  if(t.lod!==lod){t.crown.geometry=treeModels[t.type][lod];t.lod=lod;renderer.shadowMap.needsUpdate=true;}
 }
}
''')
section('const soilMat=','const cropMat=',r'''// Preserve plot centers and stem datum (~.08 m). Only feather the visual bed into turf.
const soilMat=new T.MeshStandardMaterial({color:0xb29677,roughness:1,map:surface('soil').map,
 normalMap:surface('soil').normalMap,normalScale:new T.Vector2(.44,.44),transparent:true,depthWrite:false});
soilMat.onBeforeCompile=s=>{
 s.vertexShader='varying vec3 soilP;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nsoilP=position;');
 s.fragmentShader='varying vec3 soilP;\n'+s.fragmentShader.replace('#include <map_fragment>', `#include <map_fragment>
 vec2 field=soilP.xz;
 vec2 d=abs(field)-vec2(2.58,1.23);
 float radius=length(max(d,0.))+min(max(d.x,d.y),0.)-.14;
 float drift=.029*sin(field.x*8.3+field.y*4.1)+.022*sin(-field.x*13.7+field.y*7.1);
 diffuseColor.a *= 1.-smoothstep(-.10,.185,radius+drift);
 float row=sin(field.y*24.1+sin(field.x*3.4)*.19);
 diffuseColor.rgb *= .97+.07*row+.034*sin(field.x*11.5+row);
 `);
};
const field=new T.PlaneGeometry(5.75,3,66,36);field.rotateX(-Math.PI/2);
let fa=field.attributes.position;
for(let k=0;k<fa.count;k++){let x=fa.getX(k),z=fa.getZ(k);
 let edge=Math.min(1,Math.max(0,Math.min(2.875-Math.abs(x),1.5-Math.abs(z))/.31));
 let wave=.074+.013*Math.cos(z*24.1+Math.sin(x*3.4)*.19)+.006*Math.sin(x*29.7+z*19);
 fa.setY(k,.008+(wave-.008)*edge);
}
field.computeVertexNormals();
const visualSoil=art(field,soilMat,-1.7,0,5,scene);visualSoil.castShadow=false;visualSoil.renderOrder=1;
''')
# Smaller, more centered contact patches, with transparent edges and no projecting four-sided tint.
repl("g.addColorStop(0,'rgba(22,20,13,.48)');g.addColorStop(.6,'rgba(22,20,13,.24)')","g.addColorStop(0,'rgba(27,24,18,.36)');g.addColorStop(.55,'rgba(27,24,18,.19)')")
repl("[[-1,-2,5.1,3.5],[4.35,-1.9,3.7,3.6],[2.45,.65,1.5,1.4]]","[[-1,-2,5.03,3.34],[4.35,-1.9,3.20,3.10],[2.45,.65,1.52,1.44],[-3.52,-1.76,1.54,1.65]]")
# Mount the approved house before game readiness. A failed WebGL path falls back without leaving a covering canvas.
repl("const approvedHouse=await new GLTFLoader().loadAsync('./assets/visual-v18/sven.glb');",'''async function loadApprovedHouse(){
 const gltf=new GLTFLoader();let timer;
 try{return await Promise.race([gltf.loadAsync('./assets/visual-v18/sven.glb'),new Promise((_,reject)=>{timer=setTimeout(()=>reject(new Error('3D house load timeout')),12000)})]);}
 finally{clearTimeout(timer);}
}
const approvedHouse=await loadApprovedHouse();''')
# Mobile library is opt-in as before; load fewer concurrent GLBs, use same-site relative path and yield.
repl("root='https://holtyl.github.io/sven-/assets/art-library/staging/batch50-v7/';let done=0,failed=0;", "root='./assets/art-library/staging/batch50-v7/';let done=0,failed=0;const pack=mobile?2:3;")
repl("for(let i=0;i<files.length;i+=3){await Promise.all(files.slice(i,i+3)","for(let i=0;i<files.length;i+=pack){if(i)await new Promise(resolve=>setTimeout(resolve,0));await Promise.all(files.slice(i,i+pack)")
repl("renderer.render(scene,camera);document.documentElement.dataset.svenReady='1';window.svenVisual=showRoom;let lastFrame=0,perfStart=0,frames=0,ratio=Math.min(devicePixelRatio,1.15);renderer.setAnimationLoop((ms)=>{if(ms-lastFrame<32)return;lastFrame=ms;if(!perfStart)perfStart=ms;frames++;if(ms-perfStart>4000){let fps=frames*1000/(ms-perfStart),next=fps<23?Math.max(.75,ratio-.1):fps>29?Math.min(1.15,devicePixelRatio,ratio+.05):ratio;if(Math.abs(next-ratio)>.01){ratio=next;renderer.setPixelRatio(ratio);resize()}frames=0;perfStart=ms;}",
'''renderer.render(scene,camera);document.documentElement.dataset.svenReady='1';window.svenVisual=showRoom;
let lastFrame=0,perfStart=0,frames=0,ratio=maxDPR;const minDPR=Math.min(maxDPR,mobile?.73:.82);
document.addEventListener('visibilitychange',()=>{lastFrame=perfStart=frames=0;});
renderer.setAnimationLoop((ms)=>{if(document.hidden||ms-lastFrame<(mobile?31:23))return;
 lastFrame=ms;if(!perfStart)perfStart=ms;frames++;
 if(ms-perfStart>4500){let fps=frames*1000/(ms-perfStart),next=fps<(mobile?23:29)?Math.max(minDPR,ratio-.10):fps>(mobile?29:39)?Math.min(maxDPR,ratio+.05):ratio;
 if(Math.abs(next-ratio)>.01){ratio=next;renderer.setPixelRatio(ratio);resize()}frames=0;perfStart=ms;}''')
repl(" }catch(e){document.querySelector('#status').textContent='Открываю облегчённый вид…';try{await window.startFarm2D()}catch(other)",''' }catch(e){if(pendingRenderer){pendingRenderer.setAnimationLoop(null);pendingRenderer.domElement.remove();pendingRenderer.dispose();}
 console.warn('WebGL farm could not start; using 2D',e);
 document.querySelector('#status').textContent='Открываю облегчённый вид…';try{await window.startFarm2D()}catch(other)''')
# Preserve both crop/input regions plus the wall-clock stage update byte-for-byte.
for marker1,marker2 in [
 ('const cropMat=','// Future clearance objects'),
 ('function plotAt','// Experimental V7 prop yard'),
 ('let t=ms*.001;for(let p of plots)','smoke.forEach'),
]:
 a=original.index(marker1);z=original.index(marker2,a+len(marker1)); snippet=original[a:z]
 if html.count(snippet)!=1:raise ValueError("Gameplay byte-preservation assertion failed: "+marker1)
assert html.count('ТЕСТ ГРАФИКИ · 03')==1
args.output.write_text(html)

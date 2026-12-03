"""Meadow-only WebGL pass for v18-visual-04. Building and crop code is preserved."""
from argparse import ArgumentParser
from pathlib import Path
p=ArgumentParser(description=__doc__)
p.add_argument('source', type=Path)
p.add_argument('output', type=Path)
args=p.parse_args()
original=args.source.read_text()
html=original

def replace(a,b):
    global html
    if html.count(a)!=1: raise ValueError(f'Missing or repeated marker {a[:100]}')
    html=html.replace(a,b,1)

def section(a,b,new):
    global html
    i=html.index(a)
    j=html.index(b,i+len(a))
    html=html[:i]+new+html[j:]

replace('ТЕСТ ГРАФИКИ · 04','ТЕСТ ГРАФИКИ · 05')
replace("farm-2d.js?v=4","farm-2d.js?v=5")
replace("version:'v18-visual-04'","version:'v18-visual-05'")
replace("const grain=surface('grass').map;","")
section('// Continuous land under','let land=new T.Mesh',r'''// Meadow color stays spatially coherent under zoom. Low broad land tones;
 // grass form comes from sparse geometry in coherent swaths, not from a noisy base image.
const ground=new T.PlaneGeometry(90,90,132,132);ground.rotateX(-Math.PI/2);
const pos=ground.attributes.position,colors=[];
const shadeTurf=new T.Color(0x617951),sunTurf=new T.Color(0x98a16b),turf=new T.Color();
for(let i=0;i<pos.count;i++){
 const x=pos.getX(i),z=pos.getZ(i);
 pos.setY(i,elevation(x,z));
 const lightPatches=.12*Math.sin(x*.58+Math.sin(z*.39))*Math.cos(z*.46)+.075*Math.cos(x*.81-z*.63);
 const openSky=Math.exp(-((x+.7)*(x+.7)*.020+(z-2.7)*(z-2.7)*.035));
 const grove=Math.exp(-((x+3.7)*(x+3.7)*.028+(z+5.4)*(z+5.4)*.098));
 turf.lerpColors(shadeTurf,sunTurf,Math.min(.94,Math.max(.13,.42+lightPatches+openSky*.34-grove*.14)));
 colors.push(turf.r,turf.g,turf.b);
}
ground.computeVertexNormals();ground.setAttribute('color',new T.Float32BufferAttribute(colors,3));
const gm=new T.MeshStandardMaterial({vertexColors:true,roughness:.985});
const meadowEarth=loader.load('./assets/nordic-library/materials/trail/trail_04_color.png');
meadowEarth.colorSpace=T.SRGBColorSpace;meadowEarth.wrapS=meadowEarth.wrapT=T.RepeatWrapping;
gm.onBeforeCompile=s=>{
 s.uniforms.earthTex={value:meadowEarth};
 s.uniforms.basePath={value:new T.Color(0xa38459)};
 s.vertexShader='varying vec3 terrainP;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nterrainP=position;');
 s.fragmentShader=`varying vec3 terrainP; uniform sampler2D earthTex;uniform vec3 basePath;
 float svenLineDist(vec2 p,vec2 a,vec2 b){vec2 d=b-a;return length(p-a-d*clamp(dot(p-a,d)/dot(d,d),0.,1.));}
 `+s.fragmentShader.replace('#include <map_fragment>',`#include <map_fragment>
 vec2 p=terrainP.xz;
 float plantEdge=.58*sin(p.x*1.26+sin(p.y*1.05))*cos(p.y*1.70)+.28*sin(p.x*3.88+p.y*2.38);
 vec2 mainP=p;mainP.y-=.14*sin(p.x*.91)+.065*cos(p.x*1.71);
 float roadD=svenLineDist(mainP,vec2(-7.75,2.03),vec2(7.15,1.94))-(.50+.10*sin(p.x*.6+.6));
 float sideD=min(min(svenLineDist(p,vec2(-1.68,.14),vec2(-1.61,2.03))-.35,svenLineDist(p,vec2(4.35,-.45),vec2(4.27,2.04))-.34),
                 min(svenLineDist(p,vec2(2.45,1.20),vec2(2.37,2.01))-.27,svenLineDist(p,vec2(-1.97,1.94),vec2(-1.98,3.57))-.34));
 float road=1.-smoothstep(-.13,.26,min(roadD,sideD)+plantEdge*.143);
 float sw=1.-smoothstep(.65,1.36,length((p-vec2(-1.62,.46))/vec2(.96,.58))+plantEdge*.105);
 float well=1.-smoothstep(.54,1.28,length((p-vec2(2.45,.78))/vec2(.83,.70))+plantEdge*.14);
 float barn=1.-smoothstep(.68,1.33,length((p-vec2(4.30,-.56))/vec2(1.07,.83))+plantEdge*.12);
 float work=1.-smoothstep(.52,1.37,length((p-vec2(-3.46,-.90))/vec2(.97,.79))+plantEdge*.12);
 float wear=max(road*.96,max(max(sw*.67,well*.49),max(barn*.63,work*.50)));
 vec3 turf=diffuseColor.rgb*(1.+.034*sin(p.x*.69+p.y*.55));
 vec3 earth=mix(basePath, texture2D(earthTex,p*.59).rgb*vec3(.94,.87,.74),.21);
 diffuseColor.rgb=mix(turf,earth,wear);
 `);
};
''')
# Do not introduce another random rock field as blade gaps. This is not the
# earlier interactive-clearing rock collection, which is retained separately.
section("for(let i=0;i<90;i++){let x=(rand()-.5)*24","// No scattered green spheres",'''// Grounded, muted stone shapes only at grove margins, not across the mown turf.
for(let [x,z,size] of [[-8.1,-2.7,.22],[-7.7,-2.98,.14],[-6.9,5.9,.17],[-7.3,6.02,.22],
 [5.1,7.38,.18],[5.4,7.62,.23],[7.28,-.9,.17],[7.62,-1.04,.13],[-3.4,-6.9,.24],[5.3,-6.56,.19]]){
 const rock=mesh(new T.DodecahedronGeometry(size,0),0x8a8870,x,elevation(x,z)+size*.19,z);
 rock.scale.set(1.14,.52,.86);rock.castShadow=false;rock.rotation.y=x*.82;
}
''')
section('{let g=new T.BufferGeometry();g.setAttribute(\'position\',new T.Float32BufferAttribute([-.018,0,0', '// Soft drifting chimney smoke', '')
section('// Instanced grass blades along', '// Ground contact shadows', '''// Broad grass folds in meandering drifts and a few verges. Individual blades
// are 3D, but an entire meadow is one instanced draw with no per-blade shadows.
{
 const geo=new T.BufferGeometry(),xyz=[],faceColors=[];
 const base=new T.Color(0x738c59),tip=new T.Color(0xb1bf83);
 function triangle(a,b,c,f){
  for(const p of [a,b,c]){
   xyz.push(...p);
   const tint=base.clone().lerp(tip,Math.min(1,p[1]*2.77)).multiplyScalar(f);
   faceColors.push(tint.r,tint.g,tint.b);
  }
 }
 // Two shaded facets per bent blade with a visible central fold.
 for(let i=0;i<5;i++){
  const a=i*2.39996+.23,dx=Math.cos(a),dz=Math.sin(a),sx=-dz,sz=dx;
  const x=dx*(.035+.016*sin01(i)),z=dz*(.035+.016*cos01(i));
  const H=.225+.144*(.5+.5*Math.sin(i*5.14+.42)),W=.026+.012*(.5+.5*Math.cos(i*3.1)),bend=.119+.071*sin01(i+1);
  const L=[x+sx*W*.47,0,z+sz*W*.47],R=[x-sx*W*.47,0,z-sz*W*.47],K=[x+dx*.016,.014,z+dz*.016];
  const M=[x+dx*bend*.38,H*.56,z+dz*bend*.38],N=[M[0]+dx*W*.27,M[1]+.015,M[2]+dz*W*.27];
  const A=[M[0]+sx*W,M[1],M[2]+sz*W],B=[M[0]-sx*W,M[1],M[2]-sz*W];
  const E=[x+dx*bend,H,z+dz*bend];
  triangle(L,K,N,.93);triangle(L,N,A,.93);triangle(A,N,E,.96);
  triangle(K,R,B,1.08);triangle(K,B,N,1.08);triangle(N,B,E,1.075);
 }
 function sin01(k){return .5+.5*Math.sin(k*4.21+.4)}function cos01(k){return .5+.5*Math.cos(k*3.82+.8)}
 geo.setAttribute('position',new T.Float32BufferAttribute(xyz,3));geo.setAttribute('color',new T.Float32BufferAttribute(faceColors,3));
 geo.computeVertexNormals();
 const grassMat=new T.MeshStandardMaterial({color:0xffffff,roughness:.97,vertexColors:true,side:T.DoubleSide});
 const budget=mobile?356:520,grass=new T.InstancedMesh(geo,grassMat,budget),ob=new T.Object3D();
 const muted=new T.Color(0xb4be93),lit=new T.Color(0xefeca9),tone=new T.Color();
 let state=6238901,count=0;
 const roll=()=>((state=(state*1664525+1013904223)>>>0)/4294967296);
 const dist=(x,y,X,Y,a,b)=>{
  const dx=a-X,dy=b-Y,t=Math.max(0,Math.min(1,((x-X)*dx+(y-Y)*dy)/(dx*dx+dy*dy)));
  return Math.hypot(x-X-dx*t,y-Y-dy*t);
 };
 function allow(x,z){
  if(x>-5.10&&x<1.57&&z>3.18&&z<7.05 || Math.abs(x+1)<2.40&&z>-4.34&&z<.35 ||
   Math.abs(x-4.35)<1.86&&z>-3.72&&z<-.09 || Math.hypot(x-2.45,z-.65)<.91)return false;
  if(x>-7.98&&x<7.62&&Math.abs(z-(2+.14*Math.sin(x*.91)))<.74)return false;
  return Math.min(dist(x,z,-1.68,.14,-1.61,2.03),dist(x,z,4.35,-.45,4.27,2.04),
      dist(x,z,2.45,1.20,2.37,2.01),dist(x,z,-1.97,1.94,-1.98,3.57))>.55;
 }
 // Center, horizontal/radial reach, density, and light/shade. Seeded and stable.
 const drifts=[
  [-7.20,-1.61,1.45,2.38,43,.27],[-6.40,-4.78,1.29,.79,29,.35],
  [-3.81,-5.67,1.91,.65,35,.29],[-.52,-5.98,1.68,1.08,41,.25],
  [2.39,-5.71,1.59,.98,30,.40],[6.81,-3.86,1.33,2.30,47,.32],
  [7.37,-.99,1.10,1.92,32,.52],[-5.51,1.00,1.54,.55,37,.64],
  [4.97,3.30,1.87,.42,29,.77],[-5.82,3.13,.71,.49,16,.77],
  [-5.76,6.71,.47,1.39,28,.53],[-4.34,7.65,1.87,.48,30,.62],
  [2.09,7.04,.48,1.46,26,.70],[4.33,7.68,1.66,.69,25,.56],
  [-6.77,7.95,1.29,.57,26,.63],[6.47,6.52,.64,1.17,22,.58],
 ];
 for(let band=0;band<drifts.length;band++){
  const [X,Z,rw,rd,want,light]=drifts[band];
  const goal=Math.round(want*(mobile?.72:1));
  let success=0;
  for(let n=0;n<goal*3&&success<goal&&count<budget;n++){
   const a=roll()*6.283,r=.985*Math.sqrt(roll()),u=rw*Math.cos(a)*r,v=rd*Math.sin(a)*r;
   const x=X+u+.16*Math.sin(v*2.1+band),z=Z+v+.16*Math.sin(u*2.2-band);
   if(!allow(x,z))continue;
   const posture=.64+.46*roll()+.12*(1-r);
   ob.position.set(x,elevation(x,z)-.002,z);ob.rotation.y=roll()*6.283;
   ob.scale.set(posture*(.93+.24*roll()),posture,posture);ob.updateMatrix();
   grass.setMatrixAt(count,ob.matrix);
   tone.lerpColors(muted,lit,Math.max(0,Math.min(1,light+.21*(roll()-.5))));
   grass.setColorAt(count,tone);count++;success++;
  }
 }
 grass.count=count;grass.instanceMatrix.needsUpdate=true;if(grass.instanceColor)grass.instanceColor.needsUpdate=true;
 grass.castShadow=false;grass.receiveShadow=true;grass.computeBoundingSphere();roadGroup.add(grass);
}
''')
# Soft surface detail on the existing pine silhouettes: shade towards the spine and brighten pliant bough ends.
replace("v.push(...a,...b,...d);for(let i=0;i<3;i++)c.push(col.r*tint,col.g*tint,col.b*tint);",'''v.push(...a,...b,...d);
  for(const p of [a,b,d]){
   const edge=Math.min(1,Math.hypot(p[0],p[2])*5.5),s=tint*(.96+.105*edge);
   c.push(col.r*s,col.g*s,col.b*s);
  }''')
# Unchanged 3D crop blocks and input handlers, plus unchanged 2D dispatch logic.
for a,b in [
    ('const cropMat=','// Future clearance objects'),
    ('function plotAt','// Experimental V7 prop yard'),
    ('let t=ms*.001;for(let p of plots)','smoke.forEach'),
    ("(async()=>{let pendingRenderer;",'const scene=new T.Scene'),
]:
    i=original.index(a)
    j=original.index(b,i+len(a))
    assert html.count(original[i:j])==1, 'behavior patch is not allowed here'
assert html.count('ТЕСТ ГРАФИКИ · 05')==1
assert "farm-2d.js?v=5" in html and "version:'v18-visual-05'" in html
args.output.write_text(html)

"""v18 visual 06 WebGL: single coherent field and quiet even meadow."""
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
    if html.count(a)!=1: raise ValueError(f'Missing/repeated marker: {a[:105]}')
    html=html.replace(a,b,1)

def section(a,b,new):
    global html
    i=html.index(a)
    j=html.index(b,i+len(a))
    html=html[:i]+new+html[j:]

replace('ТЕСТ ГРАФИКИ · 05','ТЕСТ ГРАФИКИ · 06')
replace('farm-2d.js?v=5','farm-2d.js?v=6')
replace("version:'v18-visual-05'","version:'v18-visual-06'")
replace('0x617951),sunTurf=new T.Color(0x98a16b)','0x758b59),sunTurf=new T.Color(0x98a46a)')
replace('lightPatches=.12*Math.sin(x*.58+Math.sin(z*.39))*Math.cos(z*.46)+.075*Math.cos(x*.81-z*.63)',
        'lightPatches=.026*Math.sin(x*.44+Math.sin(z*.33))*Math.cos(z*.37)+.013*Math.cos(x*.59-z*.46)')
replace('.42+lightPatches+openSky*.34-grove*.14','.48+lightPatches+openSky*.092-grove*.046')
replace('diffuseColor.rgb*(1.+.034*sin(p.x*.69+p.y*.55))','diffuseColor.rgb*(1.+.014*sin(p.x*.61+p.y*.49))')
section('// Raised, ragged-edged cultivated strips','const cropMat=',r'''// One uninterrupted field across all fifteen selection cells. The visual mesh,
 // crop attachment points and invisible hit polygons use the same footprint.
const soilMat=new T.MeshStandardMaterial({color:0xb2997a,roughness:1,map:surface('soil').map,
 normalMap:surface('soil').normalMap,normalScale:new T.Vector2(.45,.45),transparent:true,depthWrite:false});
soilMat.onBeforeCompile=s=>{
 s.vertexShader='varying vec3 soilP;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nsoilP=position;');
 s.fragmentShader='varying vec3 soilP;\n'+s.fragmentShader.replace('#include <map_fragment>', `#include <map_fragment>
 vec2 field=soilP.xz;
 vec2 d=abs(field)-vec2(2.680,1.310);
 float radius=length(max(d,0.))+min(max(d.x,d.y),0.)-.111;
 float drift=.012*sin(field.x*8.1+field.y*5.8)+.008*sin(field.x*15.1-field.y*12.1);
 diffuseColor.a*=1.-smoothstep(-.037,.095,radius+drift);
 float rib=cos(field.x*21.854557-.5*6.283185+sin(field.y*4.2)*.052);
 diffuseColor.rgb*=.974+.064*rib+.015*sin(field.y*20.5+rib);
 `);
};
const field=new T.PlaneGeometry(5.77,3.02,126,62);field.rotateX(-Math.PI/2);
const fa=field.attributes.position,uv=field.attributes.uv;
function smoothJoin(value,a,b){let u=Math.min(1,Math.max(0,(value-a)/(b-a)));return u*u*(3-2*u);}
for(let i=0;i<fa.count;i++){
 const x=fa.getX(i),z=fa.getZ(i);
 const outer=(1-smoothJoin(Math.abs(x),2.64,2.881))*(1-smoothJoin(Math.abs(z),1.305,1.508));
 const crest=Math.pow(.5+.5*Math.cos(x*21.854557-Math.PI+Math.sin(z*4.2)*.052),2.05);
 fa.setY(i,.008+outer*(.041+.042*crest+.006*Math.sin(z*12.5+x*.45)+.0028*Math.sin(z*19-x*16)));
 uv.setXY(i,(x+2.885)*.88,(z+1.51)*.99);
}
field.computeVertexNormals();
const visualSoil=art(field,soilMat,-1.7,0,5,scene);visualSoil.castShadow=false;visualSoil.renderOrder=1;
''')
# Only the display offsets of shoots change. This yields 20 x 9 evenly anchored points.
replace('let x=(i-1.5)*.249,z=(j-1)*.268;', 'let x=(i-1.5)*.2875,z=(j-1)/3;')
replace("zz=z+Math.sin(k*2)*.036,base=.10,", "zz=z+Math.sin(k*2)*.036,base=.079,")
replace('// Broad grass folds in meandering drifts and a few verges. Individual blades\n// are 3D, but an entire meadow is one instanced draw with no per-blade shadows.',
        '// Quiet short grass on a jittered regular lattice; no isolated patches or shadow-speckles.')
replace('base=new T.Color(0x738c59),tip=new T.Color(0xb1bf83)','base=new T.Color(0x879a60),tip=new T.Color(0xa8b67b)')
replace('H=.225+.144*(.5+.5*Math.sin(i*5.14+.42)),W=.026+.012*(.5+.5*Math.cos(i*3.1)),bend=.119+.071*sin01(i+1)',
        'H=.121+.082*(.5+.5*Math.sin(i*5.14+.42)),W=.018+.009*(.5+.5*Math.cos(i*3.1)),bend=.075+.046*sin01(i+1)')
replace('muted=new T.Color(0xb4be93),lit=new T.Color(0xefeca9)','muted=new T.Color(0xd9dfb8),lit=new T.Color(0xefebbe)')
section(' // Center, horizontal/radial reach',' grass.count=count;', ''' // Slight per-cell offset removes repetitive diagonals without grouping the
 // clumps into discrete swaths. Near the field/path footprints, the grass ends at the actual edge.
 const step=mobile?1.12:.92,dirs=Math.ceil(22/step),rows=Math.ceil(21/step),candidates=[];
 for(let row=0;row<rows;row++)for(let col=0;col<dirs;col++){
  const x=-11+(col+((row&1)?.85:.35)+(roll()-.5)*.53)*step;
  const z=-10.5+(row+.45+(roll()-.5)*.55)*step;
  if(!allow(x,z))continue;
  // Trimming only the remote outer boundary avoids a hard rectangle at the edge of the forest.
  const boundary=(x/11.4)**2+(z/11.1)**2;
  if(boundary>1.11 || boundary>.86&&roll()<(boundary-.86)*1.8)continue;
  candidates.push([x,z,roll(),roll(),roll(),roll()]);
 }
 // Keep an even density across the entire area if device budget needs a trim.
 candidates.sort((a,b)=>a[5]-b[5]);
 for(const [x,z,shape,angle,glint] of candidates.slice(0,budget)){
  const posture=.74+.34*shape;
  const outer=Math.max(0,Math.min(1,(Math.hypot(x,z)-4.8)/7));
  ob.position.set(x,elevation(x,z)-.001,z);ob.rotation.y=angle*6.283;
  ob.scale.set(posture*(.94+.08*glint),posture,posture);ob.updateMatrix();
  grass.setMatrixAt(count,ob.matrix);
  tone.lerpColors(muted,lit,.46+.13*outer+.14*(glint-.5));
  grass.setColorAt(count,tone);count++;
 }
''')
# Guard the original WebGL plot lifecycle, world hit polygons and 2D dispatch.
for a,b in [
    ('function showStage(', '// Future clearance objects'),
    ('function plotAt','// Experimental V7 prop yard'),
    ('let t=ms*.001;for(let p of plots)','smoke.forEach'),
    ("(async()=>{let pendingRenderer;",'const scene=new T.Scene'),
    ('const treeModels=', 'const plots=[],duration='),
]:
    i=original.index(a)
    j=original.index(b,i+len(a))
    assert html.count(original[i:j])==1, f'Behavior or spruce geometry changed: {a}'
assert html.count('ТЕСТ ГРАФИКИ · 06')==1
assert html.count('const field=new T.PlaneGeometry(')==1
args.output.write_text(html)

"""Baked Canvas2D visual fallback; same house, road coordinates and plot grid as v18."""
import bpy, sys, math, random, json
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
sys.path.insert(0,str(Path(__file__).resolve().parent))
import mimir_building_kit as kit
m=kit.m
from math import cos,sin,pi,sqrt
m.rng=random.Random(336)
r=random.Random(7791)
bpy.ops.import_scene.gltf(filepath=str(Path('dist/assets/house/sven.glb').resolve()))
o=next(o for o in bpy.context.scene.objects if o.type=='MESH')
o.location=(-1,2,-.078);o.rotation_mode='XYZ';o.rotation_euler.z=-pi/2
b=m.Builder();kit.shell(b,2.71,2.46,1.54,1.11,wall=kit.dark,door=0,window=False,base=.19,over=.23)
b.obj('Barn | baseline visual volume').location=(4.35,1.9,0)
GRADE=0
segments=[((-7.7,-2),(7.15,-2),.73),((-1.68,-.14),(-1.68,-2),.46),((4.35,.4),(4.35,-2),.45),((2.45,-1.23),(2.45,-2),.34),((-1.98,-2),(-1.98,-3.53),.42)]
def decay(x,a,b):
 u=max(0,min(1,(x-a)/(b-a)));return u*u*(3-2*u)
def dseg(x,y,p,q):
 dx=q[0]-p[0];dy=q[1]-p[1];t=max(0,min(1,((x-p[0])*dx+(y-p[1])*dy)/(dx*dx+dy*dy)))
 return math.hypot(x-p[0]-dx*t,y-p[1]-dy*t)
def road(x,y):
 q=min(dseg(x,y,a,b)-w for a,b,w in segments)
 return 1-decay(q+.055*sin(x*3.4+y*2.78),-.13,.10)
def elevation(x,y):
 e=max(0,abs(x)-7.0,abs(y)-7.4)
 return min(1,e/5)*(.46+.47*sin(x*.34)*cos(y*.39)+.22*sin(y*.69))
def covered(x,y):
 return abs(x+1)<2.48 and abs(y-2)<1.65 or abs(x-4.35)<1.69 and abs(y-1.9)<1.57 or -4.79<x<1.39 and -6.83<y<-3.31
N=172;S=.24;pts=[];faces=[];mix=[]
for j in range(N):
 for i in range(N):
  x=(i-N/2)*S;y=(j-N/2)*S
  pts.append((x,y,elevation(x,y)));mix.append(road(x,y))
  if i and j:
   a=j*N+i;faces.append((a-N-1,a-N,a,a-1))
g=bpy.data.meshes.new('Meadow grade and connected paths');g.from_pydata(pts,[],faces)
ob=bpy.data.objects.new('Meadow grade and connected paths',g);bpy.context.collection.objects.link(ob)
for f in g.polygons:f.use_smooth=True
attr=g.attributes.new('path','FLOAT','POINT')
for t,v in zip(attr.data,mix):t.value=v
mat=bpy.data.materials.new('Meadow and compacted earth');mat.use_nodes=True;g.materials.append(mat)
nt=mat.node_tree;nodes=nt.nodes;p=nodes.get('Principled BSDF');p.inputs['Roughness'].default_value=.93
def link(a,x,b,y):nt.links.new(a.outputs[x],b.inputs[y])
geo=nodes.new('ShaderNodeNewGeometry');noise=nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=4.1;noise.inputs['Detail'].default_value=3;link(geo,'Position',noise,'Vector')
blend=nodes.new('ShaderNodeMixRGB');prop=nodes.new('ShaderNodeAttribute');prop.attribute_name='path';link(prop,'Fac',blend,0)
for index,cs in enumerate((((.026,.054,.018,1),(.134,.233,.055,1)),((.090,.052,.029,1),(.258,.164,.090,1))),1):
 a=nodes.new('ShaderNodeValToRGB');a.color_ramp.elements[0].position=.18;a.color_ramp.elements[1].position=.80
 for i,c in enumerate(cs):a.color_ramp.elements[i].color=c
 link(noise,'Fac',a,'Fac');link(a,'Color',blend,index)
link(blend,0,p,'Base Color')
bump=nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.34;bump.inputs['Distance'].default_value=.032
fine=nodes.new('ShaderNodeTexNoise');fine.inputs['Scale'].default_value=42;link(geo,'Position',fine,'Vector');link(fine,'Fac',bump,'Height');link(bump,0,p,'Normal')
# Crop area preserves the old 5×3 centers and uses rough furrow texture.
soil=m.textured('Warm cultivated loam','stone',(.232,.132,.073));mi=len(m.mats);m.mats.append(soil)
s=m.Builder()
for j in range(52):
 for i in range(44):
  x=-4.575+i*5.75/44;y=-6.50+j*3/52;a=5.75/44;d=3/52
  z=.040+.014*sin(j*.62+.07*i);q=.040+.014*sin((j+1)*.62+.07*i);ch=.75+.14*sin(j*.62+.07*i)+r.uniform(-.06,.06)
  s.q([(x,y,z),(x+a,y,z),(x+a,y+d,q),(x,y+d,q)],mi,ch,[(i/20,j/25),((i+1)/20,j/25),((i+1)/20,(j+1)/25),(i/20,(j+1)/25)])
s.obj('Existing 15-plot test field')
b=m.Builder()
def line(a,c,rad=.036,mat=kit.dark,n=6):b.stick(a,c,rad,rad*.91,mat,.87,n)
def fence(a,c):
 l=max(1,round(math.dist(a,c)/.79));ps=[]
 for k in range(l+1):
  x=a[0]+(c[0]-a[0])*k/l;y=a[1]+(c[1]-a[1])*k/l;ps.append((x,y))
  line((x,y,elevation(x,y)-.03),(x,y,elevation(x,y)+.68),.068,n=6)
 for p,q in zip(ps,ps[1:]):
  for z in (.24,.51):line((*p,z),(*q,z+r.uniform(-.017,.027)),.037,kit.wood)
for a,c in [((-4.78,-3.43),(-2.54,-3.43)),((-1.4,-3.43),(1.25,-3.43)),((-4.78,-3.43),(-4.78,-6.61)),((1.25,-3.43),(1.25,-6.61)),((-4.78,-6.61),(1.25,-6.61)),((-5,5),(5.9,5))]:fence(a,c)
# Same spot as the old well, beyond the main path.
x,y=2.45,-.65
for j in range(12):
 a=(cos(j*pi/6),sin(j*pi/6));c=(cos((j+1)*pi/6),sin((j+1)*pi/6))
 for z in (.105,.255,.41):line((x+a[0]*.47,y+a[1]*.47,z),(x+c[0]*.47,y+c[1]*.47,z),.085,kit.wood,8)
for s0 in (-1,1):line((x+s0*.58,y,.01),(x+s0*.58,y,1.57),.074)
line((x-.595,y,1.02),(x+.595,y,1.02),.074);line((x,y,1.03),(x,y,.47),.014,kit.cloth)
k=len(b.v);kit.roof(b,1.33,1.00,1.49,.44,kit.straw,.13)
for j in range(k,len(b.v)):
 a,c,z=b.v[j];b.v[j]=(a+x,c+y,z)
for k in range(6):
 z=.123+(k//3)*.116;x=-3.94+(k%3)*.152
 line((x,-.32,z),(x+.03,.54,z+.014),.079,kit.bark,8)
for k in range(6500):
 x=r.uniform(-14,14);y=r.uniform(-13,14)
 if covered(x,y) or road(x,y)>.29 or sin(x*.91+y*.24)+cos(y*.71-x*.44)<-.62 and r.random()<.76:continue
 for j in range(r.randint(3,6)):
  a=r.random()*2*pi;L=r.uniform(.045,.115);dx=cos(a);dy=sin(a);X=x+r.uniform(-.06,.06);Y=y+r.uniform(-.06,.06);z=elevation(X,Y)-.012
  b.add([(X-dy*.018,Y+dx*.018,z),(X+dy*.017,Y-dx*.017,z),(X+dx*L,Y+dy*L,z+r.uniform(.059,.19))],(0,1,2),kit.moss,r.uniform(.68,1.13),[(.1,0),(.5,0),(.26,1)])
for k in range(100):
 x=r.uniform(-13,13);y=r.uniform(-12,12)
 if covered(x,y) or road(x,y)>.12:continue
 b.rock((x,y,elevation(x,y)+.027),(r.uniform(.09,.28),r.uniform(.085,.23),r.uniform(.09,.17)),kit.stone,r.uniform(.63,.92))
# Clustered spruce silhouettes, clear of door, planting field and road.
spruce=len(m.mats);m.mats.append(m.textured('Spruce | deep green needles','moss',(.064,.149,.069)))
tree_sites=[(-5.35,3.38,3.56),(-4.3,4.78,3.01),(-6.45,4.81,4.24),(5.12,3.94,3.14),(6.09,4.60,3.89),(6.40,-.71,2.37),(-6.37,-.58,2.55)]
tree_sites+= [(r.uniform(-12,11),r.uniform(7.35,13.7),r.uniform(3.0,5.4)) for _ in range(15)]
for k,(x,y,h) in enumerate(tree_sites):
 z=elevation(x,y);line((x,y,z-.02),(x+.036,y,z+h*.93),.067,kit.bark,7)
 for j in range(10):
  f=.22+j*.078;rad=h*.244*(1-f)**1.10;n=11
  for u in range(n):
   a=u*2*pi/n+j*.18+k; a1=(u+1)*2*pi/n+j*.18+k
   d0=rad*(.74+.39*r.random());d1=rad*(.74+.39*r.random())
   p=(x+cos(a)*d0,y+sin(a)*d0,z+h*f-r.uniform(.03,.14))
   q=(x+cos(a1)*d1,y+sin(a1)*d1,z+h*f-r.uniform(.03,.14))
   t=(x+.027,y,z+h*(f+.205))
   b.add([p,q,t],(0,1,2),spruce,.72+r.random()*.41,[(0,0),(.48,0),(.23,.9)])
b.obj('Field edges, spruce, old well and useful details')
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=27;sc.cycles.use_denoising=False
sc.world.color=(.23,.27,.28);sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.22
m.light('Amber evening',(-7,-4,10),1650,4.5,(1,.79,.55));m.light('Blue open sky',(7,4,10),1180,8,(.69,.84,1));m.light('Soft return',(3,-7,5),350,6,(1,.92,.76))
bpy.ops.object.camera_add();cam=bpy.context.object;sc.camera=cam
t=Vector((-.23,-1.02,.6));cam.location=t+Vector((13,-14.5,16.7));cam.rotation_euler=(t-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO';cam.data.ortho_scale=16.2
sc.render.resolution_x=1020;sc.render.resolution_y=1120;sc.render.resolution_percentage=100
sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=92
def project(x,y,z):
 c=world_to_camera_view(sc,cam,Vector((x,y,z)));return [round(c.x*1020,3),round((1-c.y)*1120,3)]
bpy.context.view_layer.update()
plots=[]
for i in range(5):
 for j in range(3):
  x=-4+i*1.15;y=-(4+j)
  poly=[project(x+dx,y+dy,.07) for dx,dy in ((-.575,-.50),(.575,-.50),(.575,.50),(-.575,.50))]
  marks=[project(x+(k-1.5)*.249,y+(l-1)*.268,.074) for k in range(4) for l in range(3)]
  plots.append({'poly':poly,'stems':marks})
Path('dist/assets/farm-projection.json').write_text(json.dumps({'width':1020,'height':1120,'plots':plots,'house':project(-1,2,1.2)},separators=(',',':')))
sc.render.filepath=str(Path('dist/assets/farm-visual.jpg').resolve());bpy.ops.render.render(write_still=True)

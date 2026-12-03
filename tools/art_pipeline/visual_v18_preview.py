"""Bake the v18 Nordic courtyard with raised garden strips, meadow and spruce."""
import bpy, sys, math, random, json, os
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path(__file__).resolve().parent/'visual_v18_kit')]
import mimir_building_kit as kit
m=kit.m
from sven_spruce import spruce as add_spruce
from math import cos,sin,pi,sqrt
m.rng=random.Random(336)
r=random.Random(7791)
bpy.ops.import_scene.gltf(filepath=str(Path(os.getenv('SVEN_HOUSE_GLB','dist/assets/house/sven.glb')).resolve()))
o=next(o for o in bpy.context.scene.objects if o.type=='MESH')
o.location=(-1,2,-.078);o.rotation_mode='XYZ';o.rotation_euler.z=-pi/2
b=m.Builder();kit.shell(b,2.71,2.46,1.54,1.11,wall=kit.wood,door=0,window=False,base=.22,over=.23)
b.obj('Barn | baseline visual volume').location=(4.35,1.9,0)
GRADE=0
segments=[((-16,-2),(-5.25,-2),.66),((-5.25,-2),(6.15,-2),.73),((6.15,-2),(14.0,-1.63),.66),((-1.68,-.14),(-1.68,-2),.46),((4.35,.4),(4.35,-2),.45),((2.45,-1.23),(2.45,-2),.34),((-1.98,-2),(-1.98,-3.53),.42)]
def decay(x,a,b):
 u=max(0,min(1,(x-a)/(b-a)));return u*u*(3-2*u)
def dseg(x,y,p,q):
 dx=q[0]-p[0];dy=q[1]-p[1];t=max(0,min(1,((x-p[0])*dx+(y-p[1])*dy)/(dx*dx+dy*dy)))
 return math.hypot(x-p[0]-dx*t,y-p[1]-dy*t)
def road(x,y):
 q=min(dseg(x,y,a,b)-w for a,b,w in segments)
 return 1-decay(q+.037*sin(x*3.4+y*2.78)+.018*sin(x*10.8+y*6.4),-.14,.24)
def elevation(x,y):
 e=max(0,abs(x)-7.0,abs(y)-7.4)
 outer=min(1,e/5)*(.46+.47*sin(x*.34)*cos(y*.39)+.22*sin(y*.69))
 # Low banks belong to the meadow, never the houses, road or planting area.
 apron=decay(-y,6.73,8.47)
 bank=.28*math.exp(-((x-2.10)/2.8)**2-((y+9.45)/2.13)**2)
 shoulder=.22*math.exp(-((x+4.0)/2.1)**2-((y+8.88)/1.75)**2)
 return outer+apron*(bank+shoulder+.062*sin(x*1.01+y*1.13))
def covered(x,y):
 return abs(x+1)<2.48 and abs(y-2)<1.65 or abs(x-4.35)<1.69 and abs(y-1.9)<1.57 or math.hypot(x-2.45,y+.65)<.63 or -4.79<x<1.39 and -6.83<y<-3.31
N=200;S=.199;pts=[];faces=[];mix=[]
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
geo=nodes.new('ShaderNodeNewGeometry')
def cloud(scale,detail):
 n=nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail
 link(geo,'Position',n,'Vector');return n
noise=cloud(1.45,3.1);fine=cloud(37,2);loam=cloud(8.4,2.8)
blend=nodes.new('ShaderNodeMixRGB');prop=nodes.new('ShaderNodeAttribute');prop.attribute_name='path';link(prop,'Fac',blend,0)
for index,cs,signal in [
 (1,((.026,.054,.022,1),(.155,.207,.070,1)),noise),
 (2,((.122,.078,.043,1),(.229,.153,.084,1)),loam)]:
 a=nodes.new('ShaderNodeValToRGB');a.color_ramp.elements[0].position=.16;a.color_ramp.elements[1].position=.84
 for i,c in enumerate(cs):a.color_ramp.elements[i].color=c
 link(signal,'Fac',a,'Fac');link(a,'Color',blend,index)
sh=nodes.new('ShaderNodeMixRGB');sh.blend_type='MULTIPLY';sh.inputs[0].default_value=.16
link(blend,0,sh,1);link(fine,'Fac',sh,2);link(sh,0,p,'Base Color')
bump=nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.28;bump.inputs['Distance'].default_value=.019
link(fine,'Fac',bump,'Height');link(bump,0,p,'Normal')
# Long cultivated strips, with three contiguous plots per strip. The ploughed
# shapes taper into the earth; no vertical tray wall or foreground stone step.
soil=bpy.data.materials.new('Garden | moist loam and coarse crumbs')
soil.diffuse_color=(.154,.085,.046,1);soil.use_nodes=True
sn=soil.node_tree.nodes;sl=soil.node_tree.links;sp=sn.get('Principled BSDF');sp.inputs['Roughness'].default_value=.91
pos=sn.new('ShaderNodeNewGeometry')
def soil_noise(scale,detail):
 t=sn.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=scale;t.inputs['Detail'].default_value=detail
 sl.new(pos.outputs['Position'],t.inputs['Vector']);return t
bed_macro=soil_noise(7.5,3.3);bed_grit=soil_noise(58,2.)
cr=sn.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].position=.17
cr.color_ramp.elements[0].color=(.032,.016,.008,1);cr.color_ramp.elements[1].position=.85
cr.color_ramp.elements[1].color=(.179,.096,.045,1)
sl.new(bed_macro.outputs['Fac'],cr.inputs['Fac']);sl.new(cr.outputs['Color'],sp.inputs['Base Color'])
bn=sn.new('ShaderNodeBump');bn.inputs['Strength'].default_value=.47;bn.inputs['Distance'].default_value=.024
sl.new(bed_grit.outputs['Fac'],bn.inputs['Height']);sl.new(bn.outputs['Normal'],sp.inputs['Normal'])
def bed_level(dx,y,i):
 edge=1-decay(abs(dx)+.009*sin(12*y+i),.345,.532)
 cap=decay(y,-6.53,-6.30)*(1-decay(y,-3.71,-3.48))
 ridge=(.5+.5*cos(2*pi*(dx-.006*sin(y*8+i))/.249))**2.7
 return edge*cap*(.055+.102*ridge+.013*sin(y*13+i)+.006*sin(y*41+dx*26))-.018
vb=[];fb=[];NX,NY=29,86
for i in range(5):
 k=len(vb);cx=-4+i*1.15
 for j in range(NY):
  y=-6.55+j*3.09/(NY-1)
  for u in range(NX):
   dx=-.55+u*1.10/(NX-1)
   vb.append((cx+dx,y,bed_level(dx,y,i)))
   if u and j:
    q=k+j*NX+u;fb.append((q-NX-1,q-NX,q,q-1))
bm=bpy.data.meshes.new('Five cultivated strips with furrows');bm.from_pydata(vb,[],fb);bm.materials.append(soil)
bo=bpy.data.objects.new(bm.name,bm);bpy.context.collection.objects.link(bo)
for f in bm.polygons:f.use_smooth=True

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
# Shaded water sits inside the rim, never grass showing through.
wm=len(m.mats); m.mats.append(m.flat('Well | shaded deep water',(.031,.085,.083)))
m.mats[wm].node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.32
ring=[(x+.390*cos(j*2*pi/20),y+.390*sin(j*2*pi/20),.21) for j in range(20)]
b.add(ring,tuple(range(20)),wm,1,[(.5+.48*cos(j*2*pi/20),.5+.48*sin(j*2*pi/20)) for j in range(20)])
for s0 in (-1,1):line((x+s0*.58,y,.01),(x+s0*.58,y,1.57),.074)
line((x-.595,y,1.02),(x+.595,y,1.02),.074)
for j in range(7):
 xj=x-.08+j*.023
 for i in range(10):
  a=i*pi/5; c=(i+1)*pi/5
  line((xj,y+.082*cos(a),1.02+.082*sin(a)),(xj+.002,y+.082*cos(c),1.02+.082*sin(c)),.010,kit.cloth,4)
line((x,y-.078,1.02),(x,y-.078,.45),.012,kit.cloth)
line((x+.59,y,1.03),(x+.67,y-.21,1.09),.030,kit.iron)
line((x+.67,y-.21,1.09),(x+.82,y-.21,1.09),.039,kit.wood)
for i in range(9):
 a=i*2*pi/9; c=(i+1)*2*pi/9
 line((x+.102*cos(a),y-.078+.102*sin(a),.45),(x+.102*cos(c),y-.078+.102*sin(c),.45),.023,kit.wood,6)
 line((x+.095*cos(a),y-.078+.095*sin(a),.35),(x+.103*cos(a),y-.078+.103*sin(a),.45),.032,kit.wood,5)
k=len(b.v);kit.roof(b,1.33,1.00,1.49,.44,kit.straw,.13)
for j in range(k,len(b.v)):
 a,c,z=b.v[j];b.v[j]=(a+x,c+y,z)
for k in range(6):
 z=.123+(k//3)*.116;x=-3.94+(k%3)*.152
 line((x,-.32,z),(x+.03,.54,z+.014),.079,kit.bark,8)
for k in range(4400):
 x=r.uniform(-14,14);y=r.uniform(-13,14)
 if covered(x,y) or road(x,y)>.29 or sin(x*.91+y*.24)+cos(y*.71-x*.44)<-.62 and r.random()<.76:continue
 for j in range(r.randint(3,6)):
  a=r.random()*2*pi;L=r.uniform(.045,.115);dx=cos(a);dy=sin(a);X=x+r.uniform(-.06,.06);Y=y+r.uniform(-.06,.06);z=elevation(X,Y)-.012
  b.add([(X-dy*.018,Y+dx*.018,z),(X+dy*.017,Y-dx*.017,z),(X+dx*L,Y+dy*L,z+r.uniform(.049,.133))],(0,1,2),kit.moss,r.uniform(.68,1.13),[(.1,0),(.5,0),(.26,1)])
for k in range(138):
 x=r.uniform(-13,13);y=r.uniform(-12,12)
 if covered(x,y) or road(x,y)>.12:continue
 b.rock((x,y,elevation(x,y)+.027),(r.uniform(.09,.28),r.uniform(.085,.23),r.uniform(.09,.17)),kit.stone,r.uniform(.63,.92))
# Clustered spruce silhouettes, clear of door, planting field and road.
needle=len(m.mats);m.mats.append(m.textured('Spruce | needles and tips','moss',(.103,.193,.080)))
tree_sites=[(-5.50,3.72,3.72),(-4.3,5.01,2.84),(-6.56,5.39,3.98),(5.12,4.06,3.11),(6.1,5.12,3.77),(6.41,-.53,2.24),(-6.52,-.42,2.61)]
tree_sites+= [(r.uniform(-12,11),r.uniform(7.60,13.7),r.uniform(2.85,5.0)) for _ in range(13)]
for k,(x,y,h) in enumerate(tree_sites):
 add_spruce(b,x,y,elevation(x,y),h,needle,kit.bark,313+k*211)
# Bits of rock pressed into the road margins rather than a pavement overlay.
for k in range(78):
 x=r.uniform(-9,9);y=-2+(1 if k%2 else -1)*r.uniform(.59,.81)
 if covered(x,y):continue
 b.rock((x,y,elevation(x,y)+.004),(r.uniform(.023,.094),r.uniform(.026,.091),r.uniform(.018,.040)),kit.stone,r.uniform(.69,.91))
# Tiny clustered spring flowers kept out of traffic and crop plots.
bloom=len(m.mats);m.mats.append(m.flat('Meadow | white spring petals',(.705,.648,.430)))
for u,v in [(-3.77,.95),(3.22,-.85),(-5.42,-3.18),(5.94,.14),(-1.50,-6.92)]:
 for j in range(7):
  X=u+r.uniform(-.17,.17);Y=v+r.uniform(-.13,.13)
  if road(X,Y)>.28 or covered(X,Y):continue
  Z=elevation(X,Y);H=r.uniform(.10,.20);x=X+r.uniform(-.025,.025)
  line((X,Y,Z-.01),(x,Y,Z+H),.0046,kit.moss,4)
  for k in range(5):
   a=k*2*pi/5;c=(k+1)*2*pi/5;B=Z+H
   b.add([(x,Y,B),(x+.025*cos(a),Y+.025*sin(a),B+.006),(x+.023*cos(c),Y+.023*sin(c),B+.009)],(0,1,2),bloom,r.uniform(.82,1))
# Small clusters: feathered ferns in shade and humid broadleaf on meadow margins.
floral=random.Random(2004)
leaf_mats=[]
for name,col in [('Deep fern',(.059,.139,.028)),('Lit fern',(.168,.276,.057)),
                 ('Plantain leaf',(.061,.143,.027)),('Leaf edge',(.113,.181,.039)),
                 ('Heather',(.330,.120,.147))]:
 leaf_mats.append(len(m.mats));m.mats.append(m.flat(name,col))
def leaflet(base,direction,w,length,high,ma,mb):
 x,y,z=base;a,c=direction
 end=(x+a*length,y+c*length,z+high*.52)
 mid=(x+a*length*.54,y+c*length*.54,z+high)
 left=(mid[0]+c*w,mid[1]-a*w,mid[2]-.017)
 right=(mid[0]-c*w,mid[1]+a*w,mid[2]-.019)
 b.q([base,left,end,mid],ma);b.q([base,mid,end,right],mb)
for X,Y,mode,scale in [(-5.1,-2.99,0,.79),(-5.12,-5.18,0,.93),(-4.86,-6.85,0,.83),
                        (1.68,-5.86,1,.76),(1.76,-4.18,1,.92),(1.54,-3.43,1,.71),
                        (-5.86,.25,0,1.1),(-5.44,.65,0,.79),(5.51,-.2,1,.92),
                        (5.92,.57,0,1.01),(2.88,-.19,0,.81),(-3.56,-.87,1,.66)]:
 z=elevation(X,Y)
 for j in range(7):
  a=j*2.399+floral.uniform(-.24,.24);aa,cc=cos(a),sin(a);L=scale*floral.uniform(.25,.49)
  if mode:
   leaflet((X,Y,z+.008),(aa,cc),L*.21,L,L*.49,leaf_mats[2],leaf_mats[3]);continue
  prev=(X,Y,z-.006)
  for k in range(1,7):
   t=k/6;pt=(X+aa*L*t,Y+cc*L*t,z+L*.73*sin(t*1.96))
   line(prev,pt,.0054,leaf_mats[1],4);prev=pt
   if k in range(2,6):
    for side in (-1,1):
     a1=a+side*.92
     leaflet(pt,(cos(a1),sin(a1)),L*.050*(1-t*.63),L*.41*(1-t*.68),L*.10,leaf_mats[0],leaf_mats[1])
for X,Y in [(-5.24,-3.35),(1.63,-6.58),(-4.67,-6.94),(5.11,-.53)]:
 for j in range(5):
  x=X+floral.uniform(-.20,.20);y=Y+floral.uniform(-.15,.15);z=elevation(x,y)
  h=floral.uniform(.105,.218)
  line((x,y,z-.008),(x+.022,y,z+h),.0075,leaf_mats[1],4)
  for k in range(3):
   b.rock((x+.006*k,y,z+h*.8+k*.019),(.027-k*.003,.024-k*.003,.024),leaf_mats[4],.87+floral.random()*.16)
# A subtle low meadow outcrop breaks the flat foreground: feet buried,
# blades and young heather arc out of its moist edge rather than sit on top.
for X,Y,U in [(2.32,-8.64,1),(-4.34,-7.54,.75)]:
 for j in range(6):
  x=X+floral.uniform(-.50,.50)*U;y=Y+floral.uniform(-.35,.35)*U
  f=floral.uniform(.53,1.17)*U
  b.rock((x,y,elevation(x,y)+.040*f),(.31*f,.22*f,.15*f),kit.stone,.71+floral.random()*.14)
 for j in range(13):
  an=j*2.40;rr=floral.uniform(.39,.68)*U;x=X+cos(an)*rr;y=Y+sin(an)*rr
  z=elevation(x,y);h=floral.uniform(.12,.23)*U
  for k in range(3):
   a=an+k*1.9
   leaflet((x,y,z+.004),(cos(a),sin(a)),h*.12,h*.86,h*.62,leaf_mats[0],leaf_mats[1])
  if j%2:
   line((x,y,z),(x+.027,y,z+h),.0054,leaf_mats[1],4)
   for k in range(3):
    b.rock((x+.009*k,y,z+h*.76+k*.018),(.019,.016,.023),leaf_mats[4],.74+floral.random()*.23)
b.obj('Field edges, spruce, old well and useful details')
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=int(os.getenv('SVEN_SAMPLES','50'));sc.cycles.use_denoising=False
sc.world.color=(.24,.28,.32);sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.30
m.light('Warm daylight',(-5,-8,11),1710,5.4,(1,.86,.68));m.light('Cool open sky',(7,4,11),1300,9,(.75,.87,1));m.light('Porch bounce',(3,-8,5),500,7,(1,.93,.86))
bpy.ops.object.camera_add();cam=bpy.context.object;sc.camera=cam
t=Vector((.39,-1.25,.64));cam.location=t+Vector((13,-14.5,16.7));cam.rotation_euler=(t-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO';cam.data.ortho_scale=18.2
sc.render.resolution_x=1000;sc.render.resolution_y=1190;sc.render.resolution_percentage=100
sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=92
def project(x,y,z):
 c=world_to_camera_view(sc,cam,Vector((x,y,z)));return [round(c.x*1000,3),round((1-c.y)*1190,3)]
bpy.context.view_layer.update()
plots=[]
for i in range(5):
 for j in range(3):
  x=-4+i*1.15;y=-(4+j)
  poly=[project(x+dx,y+dy,.11) for dx,dy in ((-.575,-.50),(.575,-.50),(.575,.50),(-.575,.50))]
  marks=[project(x+(k-1.5)*.249,y+(l-1)*.268,.008+bed_level((k-1.5)*.249,y+(l-1)*.268,i)) for k in range(4) for l in range(3)]
  plots.append({'poly':poly,'stems':marks})
out=Path(os.getenv('SVEN_VISUAL_OUT','dist/assets'));out.mkdir(parents=True,exist_ok=True)
(out/'farm-projection-04.json').write_text(json.dumps({'width':1000,'height':1190,'plots':plots,'house':project(-1,2,1.2)},separators=(',',':')))
sc.render.filepath=str((out/'farm-visual-04.jpg').resolve());bpy.ops.render.render(write_still=True)

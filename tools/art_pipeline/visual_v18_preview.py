"""Bake the v18 Nordic courtyard: North Meadow materials and contact wear."""
import bpy, sys, math, random, json, os
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path(__file__).resolve().parent/'visual_v18_kit')]
import mimir_building_kit as kit
m=kit.m
from sven_spruce import spruce as add_spruce,make_needle_material
from math import cos,sin,pi,sqrt
from sven_terrain_maps import output_tiles
out=Path(os.getenv("SVEN_VISUAL_OUT","dist/assets")).resolve();out.mkdir(parents=True,exist_ok=True)
textures=output_tiles(out/"north-meadow")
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
# Distance from individual foundations; this rule is reusable for a new footprint.
def footprint(x,y,cx,cy,a,b):
 dx=abs(x-cx)-a;dy=abs(y-cy)-b
 return math.hypot(max(dx,0),max(dy,0))+min(0,max(dx,dy))
def wear_at(x,y):
 edge=.070*sin(7.1*x+4.0*y)+.040*sin(13.1*y-8.1*x)
 house=1-decay(footprint(x,y,-1.04,2.02,2.15,1.43)+edge,.01,.73)
 barn=1-decay(footprint(x,y,4.35,1.90,1.49,1.36)+edge,-.01,.65)
 well=1-decay(math.hypot(x-2.45,(y+.65)*.86)+edge,.51,1.03)
 front=1-decay(dseg(x,y,(4.35,.17),(4.35,.67))+edge,.24,.81)
 gate=1-decay(dseg(x,y,(-1.80,-.04),(-1.62,.54))+edge,.37,.87)
 return max(house*.87,barn*.92,well*.82,front*.95,gate*.90)
# Continuous, low meadow. Major color changes are cast light/shadow
# instead of painted islands. Small plant detail is rendered on both sides.
N=222;S=.181;pts=[];faces=[];mix=[]
for j in range(N):
 for i in range(N):
  x=(i-N/2)*S;y=(j-N/2)*S;r0=max(road(x,y),wear_at(x,y))
  pts.append((x,y,elevation(x,y)));mix.append(r0)
  if i and j:
   a=j*N+i;faces.append((a-N-1,a-N,a,a-1))
g=bpy.data.meshes.new('Meadow grade with glades and connected paths');g.from_pydata(pts,[],faces)
ob=bpy.data.objects.new(g.name,g);bpy.context.collection.objects.link(ob)
for f in g.polygons:f.use_smooth=True
for key,values in [('path',mix)]:
 attr=g.attributes.new(key,'FLOAT','POINT')
 attr.data.foreach_set('value',values)
mat=bpy.data.materials.new('Meadow | short turf and compacted earth');mat.use_nodes=True;g.materials.append(mat)
nt=mat.node_tree;nodes=nt.nodes;p=nodes.get('Principled BSDF');p.inputs['Roughness'].default_value=.95
def link(a,x,b,y):nt.links.new(a.outputs[x],b.inputs[y])
geo=nodes.new('ShaderNodeNewGeometry')
def cloud(scale,detail):
 n=nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail
 link(geo,'Position',n,'Vector');return n
def ramp(signal,output,stops):
 a=nodes.new('ShaderNodeValToRGB')
 el=a.color_ramp.elements;el[0].position,el[0].color=stops[0];el[1].position,el[1].color=stops[-1]
 for x,c in stops[1:-1]:el.new(x).color=c
 a.color_ramp.interpolation='EASE';link(signal,output,a,'Fac');return a
# Tileable albedo, roughness and normal textures are shared with realtime WebGL.
def mul_vector(vector,scale):
 v=nodes.new('ShaderNodeVectorMath');v.operation='MULTIPLY';v.inputs[1].default_value=scale
 link(vector,'Position',v,0);return v
def tx(stem,channel,coord):
 im=nodes.new('ShaderNodeTexImage');im.image=textures[stem,channel]
 im.extension='REPEAT';link(coord,'Vector',im,'Vector');return im
t0=mul_vector(geo,(.67,.67,.67))
te=mul_vector(geo,(.47,.47,.47))
mask=nodes.new('ShaderNodeAttribute');mask.attribute_name='path'
def blend_channels(ch):
 m=nodes.new('ShaderNodeMixRGB')
 link(mask,'Fac',m,0);link(tx('turf',ch,t0),'Color',m,1);link(tx('earth',ch,te),'Color',m,2)
 return m
base=blend_channels('color')
link(base,0,p,'Base Color')
link(blend_channels('roughness'),0,p,'Roughness')
# Blender's plane lacking UV tangents uses luminance-based microrelief here;
# the exported normal maps provide the equivalent directional detail in WebGL.
n=cloud(31,2.2);bump=nodes.new('ShaderNodeBump')
bump.inputs['Strength'].default_value=.29;bump.inputs['Distance'].default_value=.018
link(n,'Fac',bump,'Height');link(bump,0,p,'Normal')
# One uninterrupted ploughed surface with regular furrows. The five
# touch columns and three rows remain logically distinct, with no turf seams.
soil=bpy.data.materials.new('Garden | moist loam and coarse crumbs')
soil.diffuse_color=(.154,.085,.046,1);soil.use_nodes=True
sn=soil.node_tree.nodes;sl=soil.node_tree.links;sp=sn.get('Principled BSDF');sp.inputs['Roughness'].default_value=.91
pos=sn.new('ShaderNodeNewGeometry')
def soil_noise(scale,detail):
 t=sn.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=scale;t.inputs['Detail'].default_value=detail
 sl.new(pos.outputs['Position'],t.inputs['Vector']);return t
bed_macro=soil_noise(7.5,3.3);bed_grit=soil_noise(58,2.)
cr=sn.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].position=.17
cr.color_ramp.elements[0].color=(.045,.024,.012,1);cr.color_ramp.elements[1].position=.85
cr.color_ramp.elements[1].color=(.154,.084,.045,1)
sl.new(bed_macro.outputs['Fac'],cr.inputs['Fac']);sl.new(cr.outputs['Color'],sp.inputs['Base Color'])
bn=sn.new('ShaderNodeBump');bn.inputs['Strength'].default_value=.47;bn.inputs['Distance'].default_value=.024
sl.new(bed_grit.outputs['Fac'],bn.inputs['Height']);sl.new(bn.outputs['Normal'],sp.inputs['Normal'])
field_x=-1.70; furrow_pitch=1.15/4
def bed_level(x,y):
 dx=x-field_x;dy=y+5
 # A gently rolled edge, not a ledge.
 edge=1-decay(math.hypot(max(0,abs(dx)-2.62),max(0,abs(dy)-1.28)),.015,.220)
 f=(.5+.5*cos(2*pi*((x+4)-furrow_pitch/2-.004*sin(y*8))/furrow_pitch))**2.15
 return edge*(.034+.048*f+.004*sin(y*37+x*29))-.010
vb=[];fb=[];NX,NY=164,95
for j in range(NY):
 y=-6.53+j*3.06/(NY-1)
 for u in range(NX):
  x=field_x-2.89+u*5.78/(NX-1)
  vb.append((x,y,bed_level(x,y)))
  if u and j:
   q=j*NX+u;fb.append((q-NX-1,q-NX,q,q-1))
bm=bpy.data.meshes.new('One continuous ploughed field');bm.from_pydata(vb,[],fb);bm.materials.append(soil)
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
# Grow curved ribbon blades from a common root; span roughly 2-4 pixels
# across at the far camera (lit edge), never isolated black confetti.
rng=random.Random(59248)
verts=[];quads=[];tones=[]
def blade(x,y,z,h,L,w,a,green):
 dx,dy=cos(a),sin(a);sx,sy=-dy,dx
 idx=len(verts); rgb=green
 speed=.56+.39*rng.random()
 for t,wf in ((0,.52),(.31,1),(.68,.64),(1,0)):
  k=L*t**1.65;high=h*sin(t*1.43)*speed
  cx=x+dx*k;cy=y+dy*k
  shade=.85+.24*t
  verts.extend(((cx+sx*w*wf,cy+sy*w*wf,z+high),(cx-sx*w*wf,cy-sy*w*wf,z+high+.012*wf)))
  tones.extend([tuple(c*shade for c in rgb)+(1,),tuple(c*shade*.90 for c in rgb)+(1,)])
 for j in range(3):
  a0=idx+2*j
  quads.append((a0,a0+1,a0+3,a0+2) if j<2 else (a0,a0+1,a0+2))
greens=[(.101,.156,.042),(.105,.158,.044),(.098,.148,.041),(.110,.163,.047),(.101,.151,.044)]
# Stratified, jittered positions to remove isolated clumps. All size changes
# are gentle; on the far camera it reads as a continuous meadow texture.
for j in range(176):
 for i in range(188):
  x=-16.1+i*.174+rng.uniform(-.085,.085);y=-15.2+j*.178+rng.uniform(-.085,.085)
  if covered(x,y) or road(x,y)>.36 or wear_at(x,y)>.62:continue
  z=elevation(x,y)
  a0=rng.random()*2*pi
  # Make the edges extend past the camera and softly meet the far ground.
  outer=max(abs(x)-12,abs(y)-12,0)
  scarcity=1-.50*decay(outer,0,6)
  if rng.random()>scarcity:continue
  for n in range(rng.choice((2,3,3,4))):
   H=rng.uniform(.071,.125)
   L=H*rng.uniform(.65,1.32)
   X=x+rng.uniform(-.069,.069);Y=y+rng.uniform(-.069,.069)
   t=wear_at(X,Y)
   if covered(X,Y) or road(X,Y)>.38 or t>.65:continue
   H*=1-.86*t;L*=1+.55*t
   blade(X,Y,elevation(X,Y)-.012,H,L,rng.uniform(.008,.013),a0+n*2.38,
         greens[rng.randrange(len(greens))])
# Only a slightly taller transition near established woods; no thick ribbon
# along the road and no grass-free blocks across the open lawn.
saved_rng_state=rng.getstate()
rng.seed(52793)
for j in range(40):
 for i in range(91):
  x=-9.6+i*.219+rng.uniform(-.09,.09);y=3.2+j*.212+rng.uniform(-.08,.08)
  t=decay(y,3.3,5.8)
  if covered(x,y) or max(road(x,y),wear_at(x,y))>.25 or rng.random()>.48*t:continue
  for k in range(2):
   a=rng.random()*2*pi;h=rng.uniform(.115,.151)*(1+t*.23)
   blade(x+rng.uniform(-.06,.06),y+rng.uniform(-.05,.05),elevation(x,y)-.017,h,h*.79,.010,a,greens[k])
rng.setstate(saved_rng_state)
gm=bpy.data.meshes.new('Swept meadow grasses');gm.from_pydata(verts,[],quads);gm.update()
for f in gm.polygons:f.use_smooth=True
l=gm.color_attributes.new(name='Blade tint',type='FLOAT_COLOR',domain='POINT')
l.data.foreach_set('color',[c for t in tones for c in t])
leaf=bpy.data.materials.new('Meadow grasses | root to lit tip');leaf.use_nodes=True;gm.materials.append(leaf)
nd=leaf.node_tree.nodes; ll=leaf.node_tree.links;bs=nd.get('Principled BSDF')
bs.inputs['Roughness'].default_value=.96;bs.inputs['Specular IOR Level'].default_value=.22
color=nd.new('ShaderNodeVertexColor');color.layer_name='Blade tint'
ll.new(color.outputs['Color'],bs.inputs['Base Color'])
ll.new(color.outputs['Color'],bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=.12
go=bpy.data.objects.new(gm.name,gm);bpy.context.collection.objects.link(go)
# Small rocks read best together, at grass banks.
for X,Y,A,B in [(-5.46,.35,.80,.64),(6.2,1.1,.66,.59),(3.9,-3.80,.92,.62),(-4.55,-7.65,.85,.56)]:
 for k in range(7):
  x=X+rng.uniform(-A,A);y=Y+rng.uniform(-B,B)
  if covered(x,y) or road(x,y)>.12:continue
  q=rng.uniform(.076,.19);b.rock((x,y,elevation(x,y)+.013),(q,q*.87,q*.59),kit.stone,rng.uniform(.77,.99))
# Clustered spruce silhouettes, clear of door, planting field and road.
needle=len(m.mats);m.mats.append(make_needle_material(m,out/"north-meadow"))
tree_sites=[(-5.50,3.72,3.72),(-4.3,5.01,2.84),(-6.56,5.39,3.98),(5.12,4.06,3.11),(6.1,5.12,3.77),(6.41,-.53,2.24),(-6.52,-.42,2.61)]
tree_sites+= [(r.uniform(-12,11),r.uniform(7.60,13.7),r.uniform(2.85,5.0)) for _ in range(13)]
for k,(x,y,h) in enumerate(tree_sites):
 add_spruce(b,x,y,elevation(x,y),h,needle,kit.bark,313+k*211)
# Bits of rock pressed into the road margins rather than a pavement overlay.
for k in range(78):
 x=r.uniform(-9,9);y=-2+(1 if k%2 else -1)*r.uniform(.59,.81)
 if covered(x,y):continue
 b.rock((x,y,elevation(x,y)+.004),(r.uniform(.023,.094),r.uniform(.026,.091),r.uniform(.018,.040)),kit.stone,r.uniform(.69,.91))
# Broadleaf rosettes stay small and rooted: one species, two leaf tones.
# Keep the area inside the field fully agricultural, not planted with decor.
floral=random.Random(420)
dark_leaf=len(m.mats);m.mats.append(m.flat('Clover and broadleaf | shaded face',(.096,.164,.045)))
lit_leaf=len(m.mats);m.mats.append(m.flat('Clover and broadleaf | lit face',(.126,.200,.054)))
for X,Y,n in [(-4.97,.52,8),(2.97,-.78,5),(-4.97,-5.43,5),(1.58,-6.73,6),(-4.37,-7.55,7),(2.06,-8.60,6),(5.30,.16,7)]:
 for j in range(n):
  x=X+floral.uniform(-.20,.20);y=Y+floral.uniform(-.18,.18)
  if covered(x,y) or road(x,y)>.27:continue
  z=elevation(x,y)+.002
  for k in range(4):
   a=k*pi*.50+floral.uniform(-.25,.25);dx,dy=cos(a),sin(a);L=floral.uniform(.061,.121)
   X1=x+dx*L*.60;Y1=y+dy*L*.60;W=.23*L;H=z+L*.60
   l=(X1-dy*W,Y1+dx*W,H-.010);r=(X1+dy*W,Y1-dx*W,H-.009)
   mid=(X1,Y1,H);p=(x,y,z);q=(x+dx*L,y+dy*L,z+L*.28)
   b.q([p,r,q,mid],dark_leaf);b.q([p,mid,q,l],lit_leaf)
b.obj('Field edges, spruce, old well and useful details')
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=int(os.getenv('SVEN_SAMPLES','50'));sc.cycles.use_denoising=False
# Directional early-summer sun keeps shadows intentional at the far camera,
# instead of making the forest edge nearly black.
sc.world.color=(.37,.40,.44)
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.42
sun=bpy.data.lights.new('North meadow sun','SUN');sun.energy=1.58;sun.angle=math.radians(9.0);sun.color=(1,.88,.69)
so=bpy.data.objects.new('North meadow sun',sun);bpy.context.collection.objects.link(so)
so.rotation_euler=Vector((-.28,.52,-.82)).to_track_quat('-Z','Y').to_euler()
m.light('Cool skylight',(4,4,15),2640,18,(.78,.89,1))
m.light('Open front sky',(3,-8,6),460,10,(.82,.91,1))
bpy.ops.object.camera_add();cam=bpy.context.object;sc.camera=cam
t=Vector((.39,-1.25,.64));cam.location=t+Vector((13,-14.5,16.7));cam.rotation_euler=(t-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO';cam.data.ortho_scale=18.2
sc.render.resolution_x=1000;sc.render.resolution_y=1190;sc.render.resolution_percentage=int(os.getenv('SVEN_RESOLUTION','100'))
sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=92
def project(x,y,z):
 c=world_to_camera_view(sc,cam,Vector((x,y,z)));return [round(c.x*1000,3),round((1-c.y)*1190,3)]
bpy.context.view_layer.update()
plots=[]
for i in range(5):
 for j in range(3):
  x=-4+i*1.15;y=-(4+j)
  poly=[project(x+dx,y+dy,.054) for dx,dy in ((-.575,-.50),(.575,-.50),(.575,.50),(-.575,.50))]
  marks=[project(X,Y,bed_level(X,Y)+.004) for X in [x+(k-1.5)*furrow_pitch for k in range(4)] for Y in [y+(l-1)/3 for l in range(3)]]
  plots.append({'poly':poly,'stems':marks})
(out/'farm-projection-08.json').write_text(json.dumps({'width':1000,'height':1190,'plots':plots,'house':project(-1,2,1.2)},separators=(',',':')))
sc.render.filepath=str((out/'farm-visual-08.jpg').resolve());bpy.ops.render.render(write_still=True)

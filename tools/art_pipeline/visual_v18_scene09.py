"""Visual prototype 09: from farm props to a wooded Nordic clearing."""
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
textures=output_tiles(out/"clearing09-maps")
m.rng=random.Random(336)
r=random.Random(7791)
bpy.ops.import_scene.gltf(filepath=str(Path(os.getenv('SVEN_HOUSE_GLB','dist/assets/house/sven.glb')).resolve()))
o=next(o for o in bpy.context.scene.objects if o.type=='MESH')
o.location=(-1,2,-.078);o.rotation_mode='XYZ';o.rotation_euler.z=-pi/2
b=m.Builder();kit.shell(b,2.71,2.46,1.54,1.11,wall=kit.wood,door=0,window=False,base=.22,over=.23)
b.obj('Barn | baseline visual volume').location=(4.35,1.9,0)
GRADE=0
# A single wagon route curves off into the woods instead of crossing the screen like a stripe.
spine=[(-17,5.4),(-9.8,2.7),(-7.0,.45),(-5.2,-1.06),(-3.31,-1.82),
       (-1.35,-1.99),(.58,-2.09),(2.36,-1.95),(5.12,-1.84),(7.05,-2.20),(9.64,-3.70),(14,-6.8)]
segments=[(a,b,w) for a,b,w in zip(spine,spine[1:],(.64,.68,.72,.74,.79,.77,.72,.68,.65,.61,.62))]
segments += [((-1.68,-.10),(-1.68,-1.8),.49),((4.35,.4),(4.40,-1.80),.47),
             ((2.45,-1.23),(2.45,-1.9),.38),((-1.98,-1.93),(-1.98,-3.52),.45)]
def decay(x,a,b):
 u=max(0,min(1,(x-a)/(b-a)));return u*u*(3-2*u)
def dseg(x,y,p,q):
 dx=q[0]-p[0];dy=q[1]-p[1];t=max(0,min(1,((x-p[0])*dx+(y-p[1])*dy)/(dx*dx+dy*dy)))
 return math.hypot(x-p[0]-dx*t,y-p[1]-dy*t)
def road(x,y):
 q=min(dseg(x,y,a,b)-w for a,b,w in segments)
 return 1-decay(q+.037*sin(x*3.4+y*2.78)+.018*sin(x*10.8+y*6.4),-.14,.24)
def bank(x,y,cx,cy,rx,ry,h):
 return h*math.exp(-((x-cx)/rx)**2-((y-cy)/ry)**2)
def elevation(x,y):
 # Keep the existing three foundations, garden and access thresholds level.
 # The banks begin outside that level clearing and join up behind the yard.
 back=decay(y,3.15,5.25)*(.61+.28*sin(x*.44)+.14*cos(y*.62))
 west=decay(-x,4.85,8.15)*(.33+.33*cos(y*.51+x*.21))
 east=decay(x,5.68,7.8)*(.35+.32*cos(y*.77))
 fore=decay(-y,6.51,8.9)*(bank(x,y,3.66,-8.44,2.35,1.63,.82)+
                              bank(x,y,-4.7,-9.8,2.1,1.6,.75)-.23)
 outer=.35*decay(max(abs(x),abs(y)),9.5,14)*(sin(y*.5+x*.32)+.8)
 grade=(back+west+east+fore+outer)*(1-.68*road(x,y))
 return grade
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
N=210;S=.192;pts=[];faces=[];mix=[];duff=[];ruts=[]
for j in range(N):
 for i in range(N):
  x=(i-N/2)*S;y=(j-N/2)*S;r0=max(road(x,y),wear_at(x,y))
  pts.append((x,y,elevation(x,y)));mix.append(r0)
  rim=max(decay(y+.3*sin(x*.7),3.7,6.15),decay(-x+.37*sin(y*.8),4.7,8.5),
          .77*decay(x+.49*sin(y*.6),5.15,8.8),.73*decay(-y+.76*cos(x*.6),7.15,9.3))
  duff.append(min(.89,.73*rim+.17*max(0,sin(.6*x+.4*y))*rim))
  rut=min(dseg(x,y,a,b) for a,b,w in segments[:len(spine)-1])
  ruts.append((1-decay(abs(rut-.33),.039,.138))*r0*.66)
  if i and j:
   a=j*N+i;faces.append((a-N-1,a-N,a,a-1))
g=bpy.data.meshes.new('Meadow grade with glades and connected paths');g.from_pydata(pts,[],faces)
ob=bpy.data.objects.new(g.name,g);bpy.context.collection.objects.link(ob)
for f in g.polygons:f.use_smooth=True
for key,values in [('path',mix),('duff',duff),('ruts',ruts)]:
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
# Larger ecological transitions follow the shape of the site, without repainting them each tile.
soilzone=nodes.new('ShaderNodeAttribute');soilzone.attribute_name='duff'
shade=nodes.new('ShaderNodeMixRGB');shade.blend_type='MIX'
link(soilzone,'Fac',shade,0);link(tx('turf','color',t0),'Color',shade,1)
shade.inputs[2].default_value=(.065,.080,.025,1)
base=nodes.new('ShaderNodeMixRGB');link(mask,'Fac',base,0);link(shade,0,base,1)
rut=nodes.new('ShaderNodeAttribute');rut.attribute_name='ruts'
fused=nodes.new('ShaderNodeMixRGB');fused.blend_type='MULTIPLY'
link(rut,'Fac',fused,0);link(tx('earth','color',te),'Color',fused,1)
fused.inputs[2].default_value=(.80,.79,.72,1);link(fused,0,base,2)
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
# Stratified grass that stays matte and quiet across the yard. The longer
# recesses run within the shape of the banks, not through the playing area.
for j in range(150):
 for i in range(149):
  x=-14+i*.189+rng.uniform(-.087,.087);y=-15+j*.19+rng.uniform(-.087,.087)
  t=wear_at(x,y);trail=road(x,y)
  if covered(x,y) or max(t,trail)>.52:continue
  geo=max(decay(y+.22*sin(x*.7),3.8,5.62),decay(-x,4.8,7.2),decay(x,5.58,7.8),
          .82*decay(-y+.77*cos(x*.59),6.95,8.6))
  # Near the farm, relief is just above the surface, no field of dark specks.
  if rng.random()>.30+.55*geo:continue
  for k in range(2+int(geo>.6)):
   a=rng.random()*2*pi;h=rng.uniform(.042,.072)+geo*rng.uniform(.021,.151)
   h*=1-.74*max(t,trail)
   blade(x+rng.uniform(-.068,.068),y+rng.uniform(-.068,.068),elevation(x,y)-.016,
         h,h*.80,rng.uniform(.008,.013),a,greens[k])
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
# Glacial boulders sit in the banks. Small stones are shoulders of the same
# formation, not dot decorations distributed evenly across the meadow.
rocksites=[(-6.30,.86,.88),(-6.72,1.16,.55),(-6.32,2.25,.73),(-5.74,2.39,.41),
           (6.38,-.90,.72),(7.15,-1.04,.54),(5.35,-6.55,.77),(4.93,-7.17,.56),
           (-5.20,-7.18,.41),(-5.53,-7.55,.54),(-3.52,-10.89,.70),(-3.87,-10.37,.53),(2.72,6.24,.76),(1.56,6.73,1.03)]
for k,(x,y,size) in enumerate(rocksites):
 z=elevation(x,y)
 if road(x,y)>.33:continue
 b.rock((x,y,z+size*.065),(size,size*rng.uniform(.64,.95),size*.66),kit.stone,.73)
 b.rock((x+.028,y+.04,z+size*.30),(size*.52,size*.48,size*.21),kit.moss,.65)
 for n in range(3):
  a=n*2.37+1.25
  X=x+cos(a)*size*.61;Y=y+sin(a)*size*.64;h=size*rng.uniform(.12,.28)
  if road(X,Y)>.38 or covered(X,Y):continue
  b.rock((X,Y,elevation(X,Y)+h*.08),(h,h*.84,h*.54),kit.stone,.79)

# Irregular thickets in connected bands, with young trees at the edge.
needle=len(m.mats);m.mats.append(make_needle_material(m,out/"clearing09-maps"))
tree_sites=[(-6.05,3.42,4.2),(-4.62,4.92,3.38),(-7.35,4.31,4.54),(-7.68,2.72,3.05),
            (-3.48,5.89,4.19),(5.64,4.58,3.42),(7.52,2.76,4.07),(7.0,5.41,4.51),
            (7.94,1.2,3.65),(6.56,-4.67,2.39),(-6.89,-3.75,3.17),(-7.49,-5.52,4.02),
            (3.41,6.91,4.32),(-.73,6.37,3.19),(-1.93,7.3,4.71)]
treerng=random.Random(522)
for j in range(7):
 for i in range(17):
  x=-14+i*1.68+treerng.uniform(-.7,.7);y=7.4+j*1.77+treerng.uniform(-.50,.65)
  if treerng.random()<.28 or road(x,y)>.53:continue
  if min(math.hypot(x-X,y-Y) for X,Y,_ in tree_sites)<1.17:continue
  tree_sites.append((x,y,treerng.uniform(2.4,5.56)))
# Side woodland curves around the open yard instead of stopping at frame edges.
for x,y in [(-8.2,-.67),(-8.9,-2.20),(-10.3,-2.1),(-8.6,-4.7),(-6.5,-7.0),
            (-7.9,-8.1),(8.9,-4.9),(8.15,-6.5),(6.9,-7.4),(8.3,-8.6),(10,1.0),(9.7,3.0)]:
 if road(x,y)<.34:tree_sites.append((x,y,treerng.uniform(2.4,4.76)))
tree_sites += [(-4.00,-11.15,2.03),(-5.45,-11.47,2.51),(-3.55,-12.65,2.63)]
for k,(x,y,h) in enumerate(tree_sites):
 add_spruce(b,x,y,elevation(x,y),h,needle,kit.bark,313+k*211)
# Mixed cobbles sunk into both wheel tracks; the forest route stays readable.
for X,Y,wide in segments:
 for k in range(5):
  t=r.random();dx=Y[0]-X[0];dy=Y[1]-X[1];L=math.hypot(dx,dy)
  for sign in (-1,1):
   w=sign*wide*r.uniform(.72,1.05)
   x=X[0]+t*dx-dy*w/L;y=X[1]+t*dy+dx*w/L
   if covered(x,y):continue
   b.rock((x,y,elevation(x,y)-.008),(r.uniform(.037,.122),r.uniform(.034,.110),r.uniform(.023,.066)),kit.stone,r.uniform(.67,.91))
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
# Broken stony shoulder at the lower field edge. It repeats the granite
# used under the house but vegetation occupies the gaps, opening toward the lawn.
for j in range(19):
 x=-5.00+j*.238;y=-7.28-.17*j+.158*sin(j*.52)
 if j in (3,4,9,14,15,18):continue
 z=elevation(x,y);k=random.Random(534+j*6)
 v=k.uniform(.17,.43)
 b.rock((x,y,z+.011),(v,k.uniform(.15,.31),v*.45),kit.stone,k.uniform(.68,.86))
 if j in (0,6,7,12,17):
  b.rock((x+.026,y-.026,z+.07),(v*.85,.17,v*.40),kit.moss,.83)
# Fern drifts of one species in damp pockets, deliberately absent from the
# open lawn and field. Curved feathered leaves, varied height and orientation.
frng=random.Random(4312)
for cx,cy,q in [(-5.64,1.46,7),(-5.42,-7.55,6),(-2.72,-8.91,10),(-.43,-9.92,8),(-2.83,-10.65,9),(-4.65,-11.21,8),(-1.93,-12.56,6),(4.0,-7.67,9),(5.76,-6.44,6),
                (6.34,-.61,5),(-5.37,4.58,7),(1.9,5.62,7),(6.20,4.28,9)]:
 for k in range(q):
  x=cx+frng.uniform(-.72,.72);y=cy+frng.uniform(-.53,.53)
  if covered(x,y) or max(road(x,y),wear_at(x,y))>.33:continue
  z=elevation(x,y)
  for f in range(5):
   a=frng.uniform(-.21,.21)+f*1.25;dx,dy=cos(a),sin(a)
   l=frng.uniform(.23,.46);h=frng.uniform(.13,.27)
   def fw(t):
    return (x+dx*l*t,y+dy*l*t,z+h*sin(t*2.22))
   for j in range(2,9):
    t=j*.105;px,py,pz=fw(t);w=.33*l*sin(t*pi)**.94
    for sign in (-1,1):
     ex=px+dx*l*.16-sign*dy*w;ey=py+dy*l*.16+sign*dx*w
     b.q([(px,py,pz),(px+dx*.045,py+dy*.045,pz+.012),
          (ex,ey,pz-.027),(px+dx*.012-sign*dy*w*.55,py+dy*.012+sign*dx*w*.55,pz+.024)],
          lit_leaf if sign<0 else dark_leaf)
b.obj('Field edges, spruce, old well and useful details')
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=int(os.getenv('SVEN_SAMPLES','50'));sc.cycles.use_denoising=False
# Directional early-summer sun keeps shadows intentional at the far camera,
# instead of making the forest edge nearly black.
sc.world.color=(.34,.38,.44)
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.77
sun=bpy.data.lights.new('North meadow sun','SUN');sun.energy=2.5;sun.angle=math.radians(4.2);sun.color=(1,.86,.63)
so=bpy.data.objects.new('North meadow sun',sun);bpy.context.collection.objects.link(so)
so.rotation_euler=Vector((.67,.34,-.61)).to_track_quat('-Z','Y').to_euler()
m.light('Cool skylight',(4,4,15),1840,18,(.78,.89,1))
m.light('Open front sky',(3,-8,6),390,10,(.82,.91,1))
bpy.ops.object.camera_add();cam=bpy.context.object;sc.camera=cam
t=Vector((.28,-.92,.65));cam.location=t+Vector((10.4,-15.8,17.2));cam.rotation_euler=(t-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO';cam.data.ortho_scale=19.35
sc.render.resolution_x=1200;sc.render.resolution_y=1536;sc.render.resolution_percentage=int(os.getenv('SVEN_RESOLUTION','100'))
sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=90
def project(x,y,z):
 c=world_to_camera_view(sc,cam,Vector((x,y,z)));return [round(c.x*1200,3),round((1-c.y)*1536,3)]
bpy.context.view_layer.update()
plots=[]
for i in range(5):
 for j in range(3):
  x=-4+i*1.15;y=-(4+j)
  poly=[project(x+dx,y+dy,.054) for dx,dy in ((-.575,-.50),(.575,-.50),(.575,.50),(-.575,.50))]
  marks=[project(X,Y,bed_level(X,Y)+.004) for X in [x+(k-1.5)*furrow_pitch for k in range(4)] for Y in [y+(l-1)/3 for l in range(3)]]
  plots.append({'poly':poly,'stems':marks})
(out/'farm-projection-09.json').write_text(json.dumps({'width':1200,'height':1536,'plots':plots,'house':project(-1,2,1.2)},separators=(',',':')))
sc.render.filepath=str((out/'farm-visual-09.jpg').resolve());bpy.ops.render.render(write_still=True)

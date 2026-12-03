"""Sven's one-level log-house hybrid. Run Blender from the project root."""
import bpy, math, random, json, struct, os, sys
from math import sin,cos,pi
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
import mimir_level1 as m
rng=random.Random(861227)
m.rng=rng
out=Path(os.getenv("SVEN_HYBRID_OUT",str(Path(__file__).resolve().parents[2]/"assets/art-library/staging/sven-house/mimir-hybrid")))
out.mkdir(parents=True,exist_ok=True)
b=m.Builder()
# Keep the previous lights, source textures and scale comparison; lower the thatch base value.
m.mats[2]=m.textured("Old rye | smoked ochre thatch","straw",(.389,.265,.129))
m.mats[7]=m.flat("Polished incision | subdued timber edge",(.26,.158,.095))
m.mats.append(m.textured("Worn repair pine","wood",(.29,.215,.149)))
R=rng.uniform
w,d=2.58,4.18; X=w/2;Y=d/2; floor=.352;eave=1.875;rise=1.16;dY=-.68
# Real openings: each horizontal course is split at opening boundaries.
# Wall (axis is direction along the wall, sign denotes exterior), center, width, bottom, top, role
openings=[
 (1,1,dY,.78,floor+.018,floor+1.20,"door"),
 (1,1,.52,.373,.972,1.40,"open_window"),
 (1,-1,-.63,.35,.950,1.355,"shutter_window"),
 (0,-1,-.42,.31,.963,1.35,"open_window"),
 (0,1,.29,.36,.966,1.36,"shutter_window"),
]
def point(axis,s,u,z,dep=0):
 return (u,s*(Y+dep),z) if axis==0 else (s*(X+dep),u,z)
# Low continuous core with masonry bonded in two staggered courses. Top is wider than the logs.
b.prism((0,0,.168),(w+.207,d+.216,.334),3,.57)
for s in (-1,1):
 for ax,L in ((0,w+.31),(1,d+.28)):
  n=round(L/.41);du=L/n
  for j in (0,1):
   edges=[-L/2]+[-L/2+(k+(.36 if j else 0))*du for k in range(1,n)]+[L/2]
   for l,r in zip(edges,edges[1:]):
    if ax==1 and (l==edges[0] or r==edges[-1]):continue
    a=(l+r)/2+R(-.025,.025)
    q=point(ax,s,a,.105+j*.166,.121 if j==1 else .132)
    b.rock(q,((r-l)*R(1.0,1.16),.255,R(.19,.215)) if ax==0 else (.255,(r-l)*R(1.0,1.16),R(.19,.215)),3,R(.67,1))
# Separate, continuous dressed tread and fitted riser, not loose rocks under the doorway.
b.prism((X+.254,dY,.091),(.48,1.17,.182),3,.86,yaw=.014)
b.prism((X+.198,dY,.183),(.46,1.13,.073),3,1,yaw=.014)
b.prism((X+.091,dY,.268),(.19,1.015,.208),3,.82,yaw=.008)
b.prism((X+.153,dY,.362),(.284,1.08,.065),0,.79,grain=1)
# Log ends alternate short overlaps instead of using the same projection on every row.
# The hidden backing is also split so that window wells have genuine depth.
NC=9;dh=(eave-floor)/NC
for ax,L in ((0,w),(1,d)):
 for s in (-1,1):
  wallops=[q for q in openings if q[0]==ax and q[1]==s]
  levels=sorted({floor,eave,*[z for p in wallops for z in p[4:6]]})
  def segments(l,r,hits,margin=0):
   bounds=[l]
   for op in sorted(hits,key=lambda a:a[2]):
    bounds.extend([op[2]-op[3]/2+margin,op[2]+op[3]/2-margin])
   bounds.append(r)
   return [(a,c) for a,c in zip(bounds[::2],bounds[1::2]) if c-a>.02]
  for bottom,top in zip(levels,levels[1:]):
   hits=[op for op in wallops if op[4]<(bottom+top)/2<op[5]]
   for l,r in segments(-L/2,L/2,hits):
    p=point(ax,s,(l+r)/2,(bottom+top)/2,-.041)
    b.prism(p,(r-l,.128,top-bottom+.013) if ax==0 else (.128,r-l,top-bottom+.013),0,.71,grain=0 if ax==0 else 1)
  for n in range(NC):
   z=floor+(n+.52)*dh+(.016 if ax==1 else -.008); rr=dh*R(.54,.60)
   hits=[op for op in wallops if z+rr>op[4]+.026 and z-rr<op[5]-.026]
   over=.078 if (n+ax)%2==0 else .018
   for l,r in segments(-L/2-over,L/2+over,hits,-.016):
    p=point(ax,s,l,z+R(-.009,.009));q=point(ax,s,r,z+R(-.009,.009))
    b.stick(p,q,rr,rr*R(.92,1.045),0,R(.68,.96)*(.89+.11*n/(NC-1)),8)
  b.prism(point(ax,s,0,eave-.047,-.014),(L+.054,.186,.120) if ax==0 else (.186,L+.054,.120),1,.86)
# Recessed joinery without projecting sill. Lower jamb is flush and no wider than the opening.
def insert(op):
 ax,s,u,w0,z0,z1,role=op
 yaw=(0 if s==-1 else pi) if ax==0 else (pi/2 if s==1 else -pi/2)
 x,y,_=point(ax,s,u,0);C,S=cos(yaw),sin(yaw);h=z1-z0;mid=(z1+z0)/2
 def P(a,p,z):return (x+C*a-S*p,y+S*a+C*p,z)
 def q(a,p,z,D,mi,sh=1,gr=2):b.prism(P(a,p,z),D,mi,sh,yaw=yaw,grain=gr)
 if role=="door":
  q(0,.017,mid,(w0+.016,.102,h+.025),1,.68)
  for i in range(5):q((i-2)*w0/5,-.029,mid,(w0/5-.007,.065,h-.028),0,R(.66,.88))
  for t in (-1,1):q(t*(w0/2+.046),-.037,mid,(.132,.163,h+.095),1,.91)
  q(0,-.047,z1+.067,(w0+.244,.18,.139),1,.83,0)
  px,py,pz=P(0,-.140,z1+.071);m.rune_row(b,px,py,pz,5,.079,yaw)
  for Z in (z0+.247,z1-.251):q(-w0*.18,-.071,Z,(w0*.65,.042,.053),5,.85,0)
  q(w0*.26,-.086,mid,(.042,.048,.094),5,.88)
  return
 q(0,.067,mid,(w0+.106,.051,h+.113),1,.65)
 q(0,.037,mid,(w0-.003,.033,h-.012),5,.82)
 for t in (-1,1):
  q(t*(w0*.5-.025),.016,mid,(.053,.066,h+.026),1,.94)
 for z0a in (z0+.027,z1-.023):
  q(0,.016,z0a,(w0-.033,.066,.054),1,.85,0)
 if role=="shutter_window":
  for i in range(3):q((i-1)*w0*.257,.003,mid,(w0*.249,.033,h-.104),0,R(.67,.93))
 else:
  q(0,.004,mid,(.031,.034,h-.095),0,.91)
  q(0,.005,mid,(w0-.13,.034,.028),0,.88,0)
for op in openings:insert(op)
# One thatched roof with a slightly wider weather-side eave. No second roof or balcony.
Wplus=X+.431;Wminus=X+.303;D=Y+.26
def pt(s,t,v,off=0):
 W=Wplus if s>0 else Wminus
 return(s*W*t,-D+2*D*v,eave+rise*(1-t)+.023*sin(v*pi)*sin(t*pi)+off)
for s in (-1,1):
 for j in range(21):
  v=j/21;V=(j+1)/21
  b.q([pt(s,0,v,-.042),pt(s,1,v,-.042),pt(s,1,V,-.042),pt(s,0,V,-.042)],1,.71,[(0,v),(1,v),(1,V),(0,V)],s<0)
 for layer in range(7):
  a=max(0,layer/7-.027);q=(layer+1)/7
  for j in range(32):
   v=j/32;V=(j+1)/32
   def t(z):return q+(.012*sin(z*377)+.010*sin(z*87)+.014 if layer==6 else 0)
   def g(z):return .071+.012*(6-layer)+.003*sin(z*133+layer*.77)+.006*sin(z*32)
   A=pt(s,a,v,g(v));B=pt(s,t(v),v,g(v)+.006);C=pt(s,t(V),V,g(V)+.006);E=pt(s,a,V,g(V))
   b.q([A,B,C,E],2,.90+.052*sin(v*34+layer*.21),[(v*1.78,a*1.24),(v*1.78,q*1.24),(V*1.78,q*1.24),(V*1.78,a*1.24)],s<0)
   if layer==6:
    b.q([B,pt(s,1,v,-.044),pt(s,1,V,-.044),C],2,.74,[(v*1.78,.58),(v*1.78,.74),(V*1.78,.74),(V*1.78,.58)],s<0)
 for end in (0,1):
  for j in range(15):
   a=j/15;q=(j+1)/15
   b.q([pt(s,a,end,-.040),pt(s,q,end,-.040),pt(s,q,end,.072+.072*(1-q)),pt(s,a,end,.072+.072*(1-a))],2,.84,[(a*1.62,.28),(q*1.62,.28),(q*1.62,.52),(a*1.62,.52)],(s>0)==(end==0))
  b.stick(pt(s,0,end,-.03),pt(s,1,end,-.023),.061,.061,1,.86,7)
b.stick(pt(1,0,0,.136),pt(1,0,1,.136),.067,.064,2,.83,8)
for q in (-D,D):b.prism((0,q,eave+rise+.048),(.120,.102,.136),2,.87,grain=1)
for s in (-1,1):
 for j in range(18):
  x=(j+.5)*w/18-X; W=Wplus if x>0 else Wminus; top=eave+rise*(1-abs(x)/W)+.003
  b.prism((x,s*(Y+.020),(eave+top-.063)/2),(w/18+.006,.138,top-eave+.062),0,R(.64,.88),grain=2)
# Free-standing-looking round posts along the side walls, physically seated against the eave beam.
# Rings are built with depressed radii at the motif: the braid is geometric, not a painted decal.
def carved_column(x,y,z0,z1,rad,carve=True):
 axes=44
 # A pair of interleaving incisions: the rings follow the actual angular path of the
 # cutter. Each channel has two walls and a low ring through its center, not a decal.
 rows=[(0,0,0),(.026,0,0),(.069,0,0),(.097,0,.006),(.110,0,0),
       (.181,0,0),(.193,0,.011),(.205,0,0),
       (.333,1,0),(.346,1,.022),(.358,1,0),
       (.472,-1,0),(.485,-1,.022),(.497,-1,0),
       (.622,0,0),(.634,0,.011),(.646,0,0),(.806,0,0),
       (.914,0,0),(.926,0,.007),(.937,0,0),(.974,0,0),(1,0,0)]
 rings=[];hs=[]
 for h,meander,cut in rows:
  ring=[];loc=[]
  for j in range(axes):
   t=j*2*pi/axes
   hh=h+meander*.050*(2/pi)*math.asin(sin(3*t+.36))
   radius=rad*(.95+.022*sin(t*3)+.008*sin(t*5)+.044*(1-hh))-cut
   ring.append((x+cos(t)*radius+.010*sin(hh*3.6),y+sin(t)*radius,z0+hh*(z1-z0)))
   loc.append(hh)
  rings.append(ring);hs.append(loc)
 for i in range(len(rings)-1):
  for j in range(axes):
   k=(j+1)%axes; c1=rows[i][2]; c2=rows[i+1][2]
   shade=.91-(.20 if c1>0 else .14 if c2>0 else 0)
   b.q([rings[i][j],rings[i][k],rings[i+1][k],rings[i+1][j]],1,shade,[(hs[i][j],j/axes),(hs[i][k],(j+1)/axes),(hs[i+1][k],(j+1)/axes),(hs[i+1][j],j/axes)])
 for i in (0,-1):
  faces=list(range(axes)) if i==-1 else list(reversed(range(axes)))
  b.add([rings[i][q] for q in faces],list(range(axes)),1,.78,[(.5+.43*cos(q*2*pi/axes),.5+.43*sin(q*2*pi/axes)) for q in faces])
for s in (-1,1):
 xp=s*(X+.181);Xp=Wplus if s>0 else Wminus
 roof_at=eave+rise*(1-abs(xp)/Xp)-.050
 b.prism((xp,0,roof_at-.042),(.157,d+.133,.118),1,.82,grain=1)
 for j in (-1,1):
  yp=j*(Y-.315)
  b.rock((xp,yp,.176),(.36,.368,.235),3,.82)
  if s>0:
   carved_column(xp,yp,.247,roof_at-.006,.118,True)
  else:
   b.stick((xp,yp,.247),(xp+.008,yp,roof_at-.008),.092,.085,1,.89,9)
# Three small signs of an inhabited home, in addition to the carved wall posts.
# 1. Dry firewood stacked under the long eave at the back. Removable into scene props later.
for row,N in enumerate((3,2)):
 for j in range(N):
  y=1.30+(j-(N-1)/2)*.135;z=.088+row*.117
  b.stick((X+.075,y,z),(X+.533+R(-.035,.035),y+R(-.035,.035),z+.016),.059,.067,0,R(.69,.90),6)
# 2. Muted bundle of drying herbs on the doorway's left. One hook, no floating decoration.
hx=X+.13; hy=dY-.61
b.stick((X+.025,hy,1.32),(hx,hy,1.335),.015,.014,5,.91,5)
for j in range(7):
 p=(hx+R(-.015,.015),hy+R(-.020,.020),1.32)
 end=(hx+R(.004,.064),hy+R(-.105,.084),1.06+R(-.059,.080))
 b.stick(p,end,.008,.006,4,R(.77,1),4)
 for n in range(2):
  A=(p[0]+(end[0]-p[0])*(.52+n*.27),p[1]+(end[1]-p[1])*(.52+n*.27),p[2]+(end[2]-p[2])*(.52+n*.27))
  b.add([A,(A[0]+.018,A[1]-.031,A[2]-.044),(A[0]+.025,A[1]+.018,A[2]-.063)],(0,1,2),4,.88)
b.stick((hx,hy-.042,1.298),(hx,hy+.042,1.297),.012,.012,7,.78,5)
# 3. Small old repair over a split on the front wall, fastened to both sides.
for j,z in enumerate((.665,.815)):
 b.prism((.62+j*.035,-Y-.107,z),(.44,.047,.106),10,.78,grain=0)
 for dx in (-.155,.154):b.prism((.62+j*.035+dx,-Y-.137,z),(.022,.015,.026),5,.91)
# Moisture staining and low moss where stone meets the ground, kept away from the threshold.
for j in range(25):
 ax=j%2;s=-1 if j%5 in (0,1) else 1;u=R(-.47,.47)*(w if ax==0 else d)
 if ax==1 and s==1 and abs(u-dY)<.66:continue
 p=point(ax,s,u,R(.057,.135),.218)
 b.rock(p,(.16,.115,.081) if ax==0 else (.115,.16,.078),4,R(.69,.94))
for ax,s,u in ((0,-1,-1.0),(1,1,1.76),(0,1,.85),(1,-1,-1.65)):
 x,y,z=point(ax,s,u,.012,.265)
 for j in range(8):
  a=R(0,2*pi);L=R(.12,.25);H=R(.14,.28);c=cos(a);s0=sin(a);t=R(.012,.023)
  b.add([(x,y,z),(x+c*L*.57-s0*t,y+s0*L*.57+c*t,z+H*.68),(x+c*L,y+s0*L,z+H),(x+c*L*.55+s0*t,y+s0*L*.55-c*t,z+H*.63)],(0,1,2,3),4,R(.74,1),[(.2,0),(.1,.6),(.4,1),(.7,.6)])
# Very low stone smoke vent, not a competing silhouette.
xx=-.47;yy=.63;Z=eave+rise*(1-abs(xx)/Wminus)
for j in range(2):b.rock((xx,yy,Z+.071+j*.096),(.273,.30,.133),3,.78)
b.rock((xx,yy,Z+.286),(.35,.34,.092),3,.90)
b.prism((xx,yy,Z+.332),(.179,.153,.012),5,.85)
obj=b.obj("Sven | weathered log longhouse")
obj["source"]="variant A walls + variant B proportions, side entrance"
obj["status"]="candidate, not installed"
bpy.ops.object.select_all(action="DESELECT");obj.select_set(True);bpy.context.view_layer.objects.active=obj
obj.data.calc_loop_triangles()
model=out/"mimir_log_hybrid.glb"
bpy.ops.export_scene.gltf(filepath=str(model),export_format="GLB",use_selection=True,export_image_format="JPEG",export_jpeg_quality=88,export_extras=True,export_vertex_color="ACTIVE",export_all_vertex_colors=False)
raw=model.read_bytes()
magic,v,total,ln,typ=struct.unpack_from("<4sIII4s",raw)
assert magic==b"glTF" and v==2 and total==len(raw) and typ==b"JSON"
g=json.loads(raw[20:20+ln])
assert len(g["meshes"])==1 and all("bufferView" in im for im in g["images"]) and not g.get("extensionsRequired")
assert len(obj.data.loop_triangles)<=12000 and total<8000000
qa=dict(triangles=len(obj.data.loop_triangles),bytes=total,primitives=len(g["meshes"][0]["primitives"]),embedded_maps=len(g["images"]),glb_roundtrip=False,browser="not tested",ios="not tested")
print("HYBRID_QA",qa,flush=True)
# Render a fresh re-import so appearance (including GLB texture references) is tested.
bpy.data.objects.remove(obj,do_unlink=True)
bpy.ops.import_scene.gltf(filepath=str(model))
objects=[q for q in bpy.context.scene.objects if q.type=="MESH"]
assert len(objects)==1 and all(math.isfinite(a) for u in objects[0].data.vertices for a in u.co)
objects[0].data.calc_loop_triangles()
assert len(objects[0].data.loop_triangles)==qa["triangles"]
qa["glb_roundtrip"]=True
(out/"qa.json").write_text(json.dumps(qa,indent=2),encoding="utf-8")
sc=bpy.context.scene;sc.render.engine="CYCLES";sc.cycles.samples=int(os.getenv("SVEN_SAMPLES","48"));sc.cycles.use_denoising=False
sc.world.color=(.25,.25,.28);sc.view_settings.view_transform="AgX"
sc.render.image_settings.file_format="PNG";sc.render.image_settings.color_mode="RGB";sc.render.resolution_percentage=100
m.rng=random.Random(217);m.yard()
m.light("Warm afternoon",(-4,-5,8),1450,5,(1,.87,.72));m.light("Blue sky",(6,-1,7),950,7,(.74,.85,1));m.light("Soft rim",(-2,6,5),1150,5,(1,.83,.62));m.light("Front bounce",(1,-7,3.4),440,7,(1,.94,.79))
bpy.ops.object.camera_add();cam=bpy.context.object;sc.camera=cam;cam.data.type="ORTHO"
m.save_view(sc,cam,(7.8,-9.8,8),7.16,748,out,"game")
if not os.getenv("SVEN_QUICK"):
 m.save_view(sc,cam,(-7,10,7),7.16,572,out,"back")
 # Closer, lower view of the actual entrance and side columns for comparison.
 target=Vector((1.42,-.58,1.02));cam.location=(6.65,-2.8,2.64);cam.rotation_euler=(target-cam.location).to_track_quat("-Z","Y").to_euler();cam.data.ortho_scale=3.65
 sc.render.resolution_x=720;sc.render.resolution_y=628;sc.render.filepath=str(out/"joinery.png");bpy.ops.render.render(write_still=True)

"""Build Sven's exterior: blender -b -t 4 --python tools/art_pipeline/sven_house.py"""
import bpy, math, random, os, sys
from pathlib import Path
from mathutils import Vector
from math import sin, cos, pi
random.seed(119)
R=random.uniform
root=Path(os.environ.get("SVEN_ROOT", ".")).resolve()
out=Path(os.environ.get("SVEN_OUTPUT", root/"assets/art-library/staging/sven-house")).resolve()
out.mkdir(parents=True,exist_ok=True)
tex=root/"assets/nordic-library/materials"
names=["dark_timber/dark_timber_03","shingles/shingles_03","granite/granite_03","oak/oak_03"]
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
import numpy as np
# 4 authored color tiles plus four custom accents; gutters prevent atlas bleeding.
palette=[(.55,.24,.077,1),(.097,.075,.058,1),(.122,.145,.063,1),(.25,.074,.045,1)]
data=np.zeros((256,512,4),dtype=np.float32)
for i in range(8):
 x,y=i%4*128,i//4*128
 if i<4:
  p=Path(os.environ["SVEN_TEX"])/(names[i].split("/")[-1]+"_color.png") if "SVEN_TEX" in os.environ else tex/(names[i]+"_color.png")
  image=bpy.data.images.load(str(p));image.scale(128,128)
  buf=np.empty(128*128*4,dtype=np.float32);image.pixels.foreach_get(buf)
  data[y:y+128,x:x+128,:]=buf.reshape(128,128,4)
 else: data[y:y+128,x:x+128,:]=palette[i-4]
atlas=bpy.data.images.new("Sven House | V7 color atlas",512,256,alpha=False)
atlas.pixels.foreach_set(data.ravel());atlas.update();atlas.pack()
mat=bpy.data.materials.new("Sven House | V7 Atlas");mat.use_nodes=True
n=mat.node_tree.nodes;ln=mat.node_tree.links
p=n.get("Principled BSDF");p.inputs["Roughness"].default_value=.88
im=n.new("ShaderNodeTexImage");im.image=atlas;im.extension='EXTEND'
col=n.new("ShaderNodeVertexColor");col.layer_name="Patina"
mix=n.new("ShaderNodeMixRGB");mix.blend_type="MULTIPLY";mix.inputs[0].default_value=1
ln.new(im.outputs["Color"],mix.inputs[1]);ln.new(col.outputs["Color"],mix.inputs[2]);ln.new(mix.outputs[0],p.inputs["Base Color"])
verts=[];faces=[];mapping=[]
def poly(v,f,tile,shade=1,uv=None):
 start=len(verts);verts.extend(v)
 for a in f:
  faces.append(tuple(start+i for i in a)); mapping.append((tile,shade,[uv[i] for i in a] if uv else [(0,0),(1,0),(1,1),(0,1)][:len(a)]))
def box(pos,dim,tile=0,shade=1,axis=None,angle=0,variation=.0):
 x,y,z=pos;w,d,h=[v/2 for v in dim]; V=[(-w,-d,-h),(w,-d,-h),(w,d,-h),(-w,d,-h),(-w,-d,h),(w,-d,h),(w,d,h),(-w,d,h)]
 if axis is None: axis=max(range(3),key=lambda i:dim[i])
 t=R(-variation,variation)
 v=[(x+a*cos(angle)-b*sin(angle)+t*c,y+a*sin(angle)+b*cos(angle),z+c) for a,b,c in V]
 for a,norm in [((0,3,2,1),2),((4,5,6,7),2),((0,1,5,4),1),((1,2,6,5),0),((2,3,7,6),1),((3,0,4,7),0)]:
  axes=[i for i in range(3) if i!=norm];u=axis if axis in axes else axes[0];vv=next(i for i in axes if i!=u)
  vspan=min(1,max(.14,dim[vv]/max(dim[u],.01)*1.45)); q=R(.03,max(.03,.96-vspan))
  uv=[(.04+.91*(V[j][u]/dim[u]+.5),q+vspan*(V[j][vv]/dim[vv]+.5)) for j in a]
  poly([v[j] for j in a],[(0,1,2,3)],tile,shade,uv)
def beam(a,b,th,tile=0,shade=1,depth=None):
 a,b=Vector(a),Vector(b); d=(b-a).normalized(); u=d.cross(Vector((0,1,0))).normalized()
 if u.length<.05: u=d.cross(Vector((1,0,0))).normalized()
 v=d.cross(u).normalized(); u*=th/2;v*=(depth or th)/2
 points=[tuple(q+i*u+j*v) for q in (a,b) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 for f in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:
  poly([points[i] for i in f],[(0,1,2,3)],tile,shade,[(.05,.18),(.05,.54),(.95,.54),(.95,.18)])
def stone(x,y,z,w,d,h,ang=0,tone=None):
 tone=tone if tone is not None else R(.62,1.0)
 # eight-corner faceted masonry, lighter shoulders; sits on a continuous low sill.
 ring=[(-.38,-.5),(.39,-.5),(.5,-.31),(.5,.32),(.36,.5),(-.36,.5),(-.5,.29),(-.5,-.3)]
 V=[]
 for lev,s in [(-.5,.89),(.16,1),(.5,.72)]:
  for a,b in ring:
   u=a*w*s;v=b*d*s;V.append((x+u*cos(ang)-v*sin(ang),y+u*sin(ang)+v*cos(ang),z+lev*h+R(-.025,.025)*h))
 for k in range(2):
  for i in range(8):
   a=(8*k+i,8*k+(i+1)%8,8*(k+1)+(i+1)%8,8*(k+1)+i)
   u=R(0,.42);v=R(.05,.40)
   poly([V[j] for j in a],[(0,1,2,3)],2,tone*(.85+.1*k),[(u,v),(u+.43,v),(u+.43,v+.29),(u,v+.29)])
 poly(V[16:],[(0,1,2,3,4,5,6,7)],2,tone,[(.52+a*.7,.52+b*.64) for a,b in ring])
 poly(V[:8],[(7,6,5,4,3,2,1,0)],2,tone*.66,[(.52+a*.7,.52+b*.64) for a,b in ring])
def base(cx,cy,w,d,z=.34):
 box((cx,cy,z*.45),(w*.98,d*.96,z*.9),2,.52)
 for j in range(2):
  for s in (-1,1):
   for axis,run,dep in [(0,w,d),(1,d,w)]:
    N=round(run/.62); step=run/N
    for i in range(N):
     a=-run/2+(i+.5)*step
     dz=(j+.52)*z/2
     if axis==0: stone(cx+a+R(-.06,.06),cy+s*(dep/2-.055),dz,step*R(.9,1.08),.20,z*.53,R(-.08,.08))
     else:
      if i in (0,N-1): continue
      stone(cx+s*(dep/2-.045),cy+a+R(-.06,.06),dz,.20,step*R(.9,1.08),z*.53,R(-.08,.08))
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sven_house_roof import roof_surface_height as profile
def roof(cx,cy,w,d,e,r,n=9,m=8,turn=False):
 X=w/2;Y=d/2
 def gp(x,y,z): return (cx+(y if turn else x),cy+(-x if turn else y),z)
 for s in (-1,1):
  def edge(y): return X*(1-.085*(y/Y)**2)
  def pt(u,y,top=0):return gp(s*u*edge(y),y,profile(u,e,r)+.075*(y/Y)**2+top)
  for row in range(m):
   u0=max(0,(row-.12)/m);u1=(row+1)/m
   for seg in range(4):
    a=-Y+2*Y*seg/4;b=-Y+2*Y*(seg+1)/4
    v=[pt(u0,a,-.056),pt(u1,a,-.056),pt(u1,b,-.056),pt(u0,b,-.056)]
    if s==-1:v.reverse()
    poly(v,[(0,1,2,3)],1,.49)
   cuts=[-Y]+[-Y+(k+(row%2)*.47)*2*Y/n for k in range(1,n)]+[Y]
   for j,(a,b) in enumerate(zip(cuts,cuts[1:])):
    a+=.009;b-=.009;u=R(-.016,.013);uend=min(1.0,u1+u);ustart=max(0,u0+u)
    a0=a+R(-.018,.018);b0=b+R(-.018,.018)
    q=[pt(ustart,a0,.041),pt(uend,a,.030),pt(uend,b,.030),pt(ustart,b0,.042)]
    low=[(x,y,z-.043) for x,y,z in q]
    f=[(0,1,2,3),(1,5,6,2),(2,6,7,3),(0,4,5,1)]
    if s==-1:f=[x[::-1] for x in f]
    t=R(.05,.34);k=R(.04,.25)
    poly(q+low,f,1,R(.66,1),[(t,k),(t+.38,k),(t+.38,k+.54),(t,k+.54)]*2)
  for end in (-1,1):
   for a,b in zip([0,.24,.52,.77],[.24,.52,.77,1.04]):
    aa=pt(a,end*(Y+.015),.031);bb=pt(b,end*(Y+.015),.041)
    beam(aa,bb,.105,0,.87)
  beam(pt(1,-Y,.034),pt(1,Y,.034),.094,0,.78)
 beam(gp(0,-Y-.15,e+r+.115),gp(0,Y+.15,e+r+.115),.12,0,1)
def wall(cx,cy,w,d,h,b=.30,skip_side=None):
 box((cx,cy,b+.02),(w,d,.12),0,.63)
 for side in (-1,1):
  for axial,len0 in [(0,w),(1,d)]:
   if axial==1 and side==skip_side:continue
   for i in range(round(len0/.19)):
    N=round(len0/.19); st=len0/N;coord=-len0/2+(i+.5)*st
    dz=R(-.015,.021); fin=h-b
    if axial==0:box((cx+coord,cy+side*d/2,b+fin/2+dz),(st*.992,.16,fin),0,R(.68,.97),axis=2,variation=.025)
    else:box((cx+side*w/2,cy+coord,b+fin/2+dz),(.16,st*.992,fin),0,R(.66,.95),axis=2)
   if axial==0:
    for z in (b+.12,h-.07):box((cx,cy+side*(d/2+.032),z),(w+.04,.19,.16),3,.73,axis=0)
   else:
    for z in (b+.12,h-.07):box((cx+side*(w/2+.032),cy,z),(.19,d+.04,.16),3,.73,axis=1)
 for a in (-1,1):
  for bb in (-1,1):
   beam((cx+a*w/2,cy+bb*d/2,b-.025),(cx+a*w/2,cy+bb*d/2,h+.08),.22,0,1)
def gable(cx,cy,w,d,e,r,turn=False):
 for end in (-1,1):
  y=end*d/2
  for i in range(18):
   x=(i+0.5)/18*w-w/2; xx=abs(x)+w/36
   z=profile(min(1,xx/(w/2+.28)),e,r)-.027
   if z<=e-.08:continue
   c=e-.12+(z-e+.12)/2
   if turn:box((cx+y,cy-x,c),(.13,w/18*.985,z-e+.12),0,R(.73,1),axis=2)
   else:box((cx+x,cy+y,c),(w/18*.985,.13,z-e+.12),0,R(.73,1),axis=2)
def facade(x,y,z,w,h,kind="window",angle=0):
 # local negative Y is the outside face; color slots add glass and iron.
 def b(a,depth,c,W,D,H,t,shade=1):
  box((x+a*cos(angle)-depth*sin(angle),y+a*sin(angle)+depth*cos(angle),z+c),(W,D,H),t,shade,angle=angle)
 if kind=="door":
  b(0,0,0,w+.15,.18,h+.13,0,.75)
  for i in range(6):b((i-2.5)*w/6,-.095,0,w/6*.97,.09,h,3,R(.63,1))
  for off in (-.27,.32):b(0,-.15,off*h,w,.04,.067,5,.88)
  b(w*.29,-.185,-.02,.065,.055,.1,5,1)
 else:
  b(0,0,0,w+.13,.17,h+.13,3,.78)
  b(0,-.091,0,w,.04,h,4,.86)
  for a in (-1,1):b(a*w/2,-.118,0,.043,.055,h+.07,0)
  for a in (-1,0,1):b(0,-.118,a*h/2,w,.055,.044,0)
  b(0,-.119,0,.043,.06,h,0)
  b(0,-.1,-h/2-.05,w+.19,.24,.078,3,.88)
base(0,0,2.75,3.25);wall(0,0,2.75,3.25,2.17);gable(0,0,2.75,3.25,2.2,1.48)
roof(0,0,3.42,3.97,2.2,1.48,9,8)
# Right-hand wing: roof ridge runs at a right angle to the main house.
base(1.66,.56,2.05,1.70,.27);wall(1.66,.56,2.05,1.70,1.54,.26)
gable(1.66,.56,1.7,2.05,1.56,.85,True);roof(1.66,.56,2.17,2.42,1.56,.85,7,6,True)
facade(.35,-1.725,1.01,.61,1.26,"door")
facade(-.82,-1.725,1.23,.45,.56)
facade(0,-1.71,2.77,.30,.37)
facade(-.66,1.726,1.21,.40,.51,angle=pi)
facade(-1.46,-.26,1.18,.48,.56,angle=-pi/2)
facade(2.76,.57,.97,.43,.46,angle=pi/2)
# Porch and its stone steps; keep the entry clear from gameplay camera.
for j in range(3):
 box((.35,-2.665+j*.20,.067+j*.05),(1.30-j*.07,.37,.134+j*.10),2,.88)
 for i in range(3):stone(.35+(i-1)*.38,-2.80+j*.2,.058+j*.049,.36,.17,.115,R(-.05,.05),R(.73,.98))
box((.35,-2.03,.287),(1.31,.72,.13),3,.72)
for s in (-1,1):
 x=.35+s*.54
 stone(x,-2.35,.35,.23,.22,.15,tone=.88)
 beam((x,-2.35,.37),(x,-2.35,1.87),.132,0,.95)
 beam((x,-2.35,1.49),(x-s*.23,-2.35,1.84),.075,3,.90)
roof(.35,-2.16,1.49,1.18,1.83,.46,4,4)
# Shallow upper balcony, same visual signature as the production house.
box((-.21,-1.88,2.25),(1.15,.48,.09),0,.83)
for x in (-.72,.30):
 beam((x,-1.73,1.95),(x,-2.05,2.21),.077,0,.90)
for i in range(7):beam((-.72+i*.169,-2.085,2.28),(-.72+i*.169,-2.085,2.49),.042,3,.73)
beam((-.78,-2.087,2.49),(.36,-2.087,2.49),.059,0,.91)
# Warm stone chimney; dark inset on the cap, no FX or interactive dependencies.
box((-.77,.35,3.23),(.43,.44,1.46),2,.52)
for row in range(7):
 z=2.58+row*.196
 for s in (-1,1):
  for j in range(2):
   d=(j-.5)*.21+R(-.013,.013)
   stone(-.77+d,.35+s*.19,z,.22,.14,.185,R(-.1,.1),R(.57,.85))
   stone(-.77+s*.19,.35+d,z,.145,.22,.185,R(-.1,.1),R(.59,.86))
box((-.77,.35,3.97),(.55,.54,.10),2,.83);box((-.77,.35,4.025),(.30,.28,.018),5,.74)
# Selective muted ivy along porch side, modelled as simple pointed leaves.
for s in (-1,1):
 for i in range(10 if s<0 else 5):
  z=.36+i*.103;x=.35+s*.83+.04*sin(i*.75)
  if i: beam((x,-1.739,z),(x-.063*cos(i*.75),-1.739,z+.106),.015,0,.82)
  q=R(.05,.102);sign=(-1)**i
  poly([(x,-1.763,z),(x+sign*q,-1.778,z+.016),(x+sign*q*.91,-1.760,z+.089),(x+sign*q*.19,-1.754,z+.061)],[(0,1,2),(0,2,3)],6,R(.62,.98))
mesh=bpy.data.meshes.new("Sven house | exterior");mesh.from_pydata(verts,[],faces);mesh.update()
ob=bpy.data.objects.new("Sven_House",mesh);bpy.context.collection.objects.link(ob);mesh.materials.append(mat)
mesh.uv_layers.new(name="Atlas UV");mesh.color_attributes.new(name="Patina",type="BYTE_COLOR",domain="CORNER")
uv=mesh.uv_layers["Atlas UV"];clr=mesh.color_attributes["Patina"]
mesh.color_attributes.active_color=clr
for f,(tile,shade,pts) in zip(mesh.polygons,mapping):
 for loop,(u,v) in zip(f.loop_indices,pts):
  uv.data[loop].uv=((tile%4*128+3+u*122)/512,(tile//4*128+3+v*122)/256)
  clr.data[loop].color=(shade,shade*.99,shade*.97,1)
# Merge coincident corners and correct consistent outward winding on closed elements.
import bmesh
bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00004);bm.to_mesh(mesh);bm.free();mesh.update()
ob["role"]="exterior_staging_only";ob["source"]="v19.html, v5.6 proportions";ob["license_inputs"]="Project V7 materials"
bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
mesh.calc_loop_triangles();print("QA_SOURCE triangles=",len(mesh.loop_triangles),"dimensions=",tuple(round(a,3) for a in ob.dimensions),flush=True)
bpy.ops.export_scene.gltf(filepath=str(out/"sven_house.glb"),export_format="GLB",use_selection=True,export_image_format="JPEG",export_jpeg_quality=84,export_extras=True,export_vertex_color="ACTIVE",export_all_vertex_colors=False)
bpy.context.preferences.filepaths.save_version=0; bpy.ops.wm.save_as_mainfile(filepath=str(out/"sven_house.blend"),compress=True)
sc=bpy.context.scene;sc.render.engine="CYCLES";sc.cycles.samples=96;sc.cycles.use_denoising=False
sc.world.color=(.24,.26,.28)
sc.view_settings.view_transform="AgX"
sc.render.image_settings.file_format="PNG"
sc.render.resolution_x=sc.render.resolution_y=540;sc.render.resolution_percentage=100
def simple(name,color):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);return m
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.026));bpy.context.object.data.materials.append(simple("Preview ground",(.15,.19,.14)))
def light(name,pos,power,sz,color):
 bpy.ops.object.light_add(type="AREA",location=pos);o=bpy.context.object;o.name=name;o.data.energy=power;o.data.shape='DISK';o.data.size=sz;o.data.color=color
 o.rotation_euler=(Vector((0,0,1.3))-o.location).to_track_quat('-Z','Y').to_euler()
light("Cool daylight",(-4,-6,10),1400,7,(1,.89,.72));light("Sky fill",(7,-1,6),820,8,(.75,.85,1));light("Rim",(-3,6,7),950,7,(1,.77,.52))
bpy.ops.object.camera_add();cam=bpy.context.object;sc.camera=cam;cam.data.type='ORTHO'
for name,xyz,scale in [("sven_house_front",(8.6,-10.3,8.1),7.5),("sven_house_back",(-8.7,10,7.7),7.5),("sven_house_game",(10,-10,12.9),8.1)]:
 cam.location=xyz;cam.rotation_euler=(Vector((.45,-.08,1.76))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale
 if name=="sven_house_game":sc.render.resolution_x=sc.render.resolution_y=256
 sc.render.filepath=str(out/(name+".png"));bpy.ops.render.render(write_still=True)

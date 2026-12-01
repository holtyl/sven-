import bpy, math, pathlib, json, random
from mathutils import Vector
root=pathlib.Path("assets/art-library/staging/batch50-v5")
root.mkdir(parents=True,exist_ok=True)
names=["crate","chest","bucket","tub","trough","stool","bench","table","shelf","ladder","fence","gate","woodpile","plank_stack","log_stack","stump","rock","boulder","cairn","millstone","mortar","pestle","clay_pot","jug","bowl","cup","plate","basket","sack","hay_bale","wheat_bundle","flax_bundle","rope_coil","cart","wheel","handcart","plow","rake","hoe","shovel","axe","hammer","anvil","forge","well","drying_rack","workbench","signpost","torch","lantern"]
bpy.ops.wm.read_factory_settings(use_empty=True)
def material(name,c,metal=0):
 m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True;p=m.node_tree.nodes.get("Principled BSDF");p.inputs["Base Color"].default_value=(*c,1);p.inputs["Roughness"].default_value=.85;p.inputs["Metallic"].default_value=metal;return m
wood=material("Oak",(.25,.13,.065));dark=material("Dark oak",(.105,.055,.028));iron=material("Iron",(.12,.13,.13),.65);stone=material("Stone",(.26,.27,.25));clay=material("Clay",(.36,.17,.09));flax=material("Flax",(.43,.35,.22));hay=material("Straw",(.48,.36,.12))
# Use the approved barrel V6 material algorithm, with distinct material families.
import numpy as np
bark=material("Rough bark",(.13,.075,.038));endwood=material("Growth rings",(.43,.25,.12));aged=material("Weathered boards",(.24,.20,.15));fresh=material("Fresh timber",(.38,.23,.12))
N=512
y,x=np.mgrid[0:N,0:N]/N
def attach(mat,name,arr,linear=False):
 im=bpy.data.images.new(mat.name+" "+name,width=N,height=N,alpha=True)
 if linear:im.colorspace_settings.name="Non-Color"
 rgba=np.ones((N,N,4),dtype=np.float32);rgba[:,:,:3]=arr;im.pixels.foreach_set(rgba.ravel());im.pack()
 nodes=mat.node_tree.nodes;t=nodes.new("ShaderNodeTexImage");t.image=im;return t
for mat,kind in [(wood,"wood"),(dark,"wood"),(aged,"wood"),(fresh,"wood"),(bark,"bark"),(endwood,"rings"),(iron,"metal"),(stone,"stone"),(clay,"clay"),(flax,"cloth"),(hay,"hay")]:
 rng=np.random.default_rng(52+sum(ord(ch) for ch in mat.name));noise=rng.random((N,N))
 warp=x+.012*np.sin(y*11+x*17)+.004*np.sin(y*39+x*30)
 phase=warp*32+1.5*np.sin(warp*13)+.3*np.sin(y*8)
 grain=np.power(.5+.5*np.sin(2*np.pi*phase),9)
 fine=np.sin(2*np.pi*(warp*91+.5*np.sin(y*15)))
 wear=.5+.5*np.sin(x*19+y*8)*np.sin(y*14-x*7)
 knots=np.zeros_like(x)
 for cx,cy in rng.uniform(.1,.9,(3,2)):
  r=np.sqrt(((x-cx)*2.8)**2+((y-cy)*.55)**2);knots+=np.exp(-r*18)*(.5+.5*np.cos(r*180))
 g=np.clip(.49-.045*grain+.009*fine+.24*wear-.38*knots+.035*noise-.19*np.exp(-y*8)-.10*np.exp(-(1-y)*14),.09,.85)
 if kind=="wood":
  tint={"Oak":[.40,.28,.18],"Dark oak":[.26,.18,.11],"Weathered boards":[.38,.34,.27],"Fresh timber":[.53,.36,.20]}.get(mat.name,[.40,.28,.18]);rgb=g[:,:,None]*np.array(tint)
 elif kind=="rings":
  r=np.sqrt((x-.5)**2+(y-.5)**2);g=.55+.13*np.sin(2*np.pi*(r*25+.35*np.sin(r*38)))+.04*noise;rgb=g[:,:,None]*np.array([.64,.43,.24])
 elif kind=="bark":
  g=np.clip(.35+.14*wear-.22*grain+.09*noise+.12*np.sin(warp*83+np.sin(y*17)),.08,.8);rgb=g[:,:,None]*np.array([.37,.25,.16])
 elif kind=="metal":
  rust=np.clip(.5+.24*np.sin(x*37+y*24)*np.sin(y*45-x*21)+.18*noise,0,1);rgb=np.stack([.12+rust*.12,.13+rust*.045,.13+rust*.015],axis=-1);g=noise
 else:
  g=np.clip(.48+.14*wear+.09*noise+.05*np.sin(x*173+y*83)*np.sin(y*117),.1,.9)
  if kind=="hay":g=np.clip(.48+.17*np.sin(2*np.pi*(warp*95+.5*np.sin(y*13)))+.09*noise,.1,.9)
  if kind=="cloth":g=.5+.12*np.sin(x*600)*np.sin(y*600)+.06*noise
  rgb=g[:,:,None]*np.array(mat.diffuse_color[:3])*1.6
 nodes=mat.node_tree.nodes;links=mat.node_tree.links;p=nodes.get("Principled BSDF")
 t=attach(mat,"color",rgb);links.new(t.outputs["Color"],p.inputs["Base Color"])
 dy,dx=np.gradient(g);v=np.stack([-dx*1.5,-dy*1.5,np.ones_like(g)],axis=-1);v/=np.linalg.norm(v,axis=-1,keepdims=True)
 t=attach(mat,"normal",v*.5+.5,True);b=nodes.new("ShaderNodeNormalMap");links.new(t.outputs["Color"],b.inputs["Color"]);links.new(b.outputs["Normal"],p.inputs["Normal"])
 rough=np.clip(.83+.12*(g-.5),.4,.98) if kind!="metal" else np.clip(.67+.18*(g-.5),.4,.95)
 t=attach(mat,"roughness",np.repeat(rough[:,:,None],3,axis=2),True);links.new(t.outputs["Color"],p.inputs["Roughness"])
# Replace selected procedural surfaces with licensed ambientCG maps.
import urllib.request, zipfile, io
cache=pathlib.Path("/tmp/sven-pbr");cache.mkdir(exist_ok=True)
sources={"Oak":"Wood049","Dark oak":"Wood037","Weathered boards":"Wood037","Fresh timber":"Wood048","Iron":"Metal008"}
for mat in [wood,dark,aged,fresh,iron]:
 asset=sources[mat.name];folder=cache/asset
 if not folder.exists():
  req=urllib.request.Request("https://ambientcg.com/get?file="+asset+"_1K-JPG.zip",headers={"User-Agent":"SvenGame/1.0"})
  data=urllib.request.urlopen(req,timeout=90).read()
  with zipfile.ZipFile(io.BytesIO(data)) as z:
   folder.mkdir(exist_ok=True)
   for entry in z.namelist():
    if entry.lower().endswith(".jpg") and any(tag in entry for tag in ["_Color","_NormalGL","_Roughness"]):
     (folder/pathlib.Path(entry).name).write_bytes(z.read(entry))
 nodes=mat.node_tree.nodes;links=mat.node_tree.links;p=nodes.get("Principled BSDF")
 for node in list(nodes):
  if node.type in ["TEX_IMAGE","NORMAL_MAP"]:nodes.remove(node)
 for tag in ["Color","NormalGL","Roughness"]:
  files=list(folder.glob("*_"+tag+".jpg"));assert files,(asset,tag)
  im=bpy.data.images.load(str(files[0]),check_existing=False)
  if tag!="Color":im.colorspace_settings.name="Non-Color"
  im.scale(512 if tag=="Color" else 256,512 if tag=="Color" else 256)
  im.pack()
  t=nodes.new("ShaderNodeTexImage");t.image=im
  if tag=="Color":links.new(t.outputs["Color"],p.inputs["Base Color"])
  elif tag=="Roughness":links.new(t.outputs["Color"],p.inputs["Roughness"])
  else:
   n=nodes.new("ShaderNodeNormalMap");n.inputs["Strength"].default_value=.65;links.new(t.outputs["Color"],n.inputs["Color"]);links.new(n.outputs["Normal"],p.inputs["Normal"])
(root/"material-sources.json").write_text(json.dumps({"license":"CC0","provider":"ambientCG","materials":sources},indent=2))
def box(loc,dim,m,rot=0):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.dimensions=dim;o.rotation_euler.y=rot;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m);mod=o.modifiers.new("Worn edges","BEVEL");mod.width=min(dim)*.09;mod.segments=1;bpy.ops.object.modifier_apply(modifier=mod.name);return o
def cyl(loc,r,d,m,n=16,rot=(0,0,0)):
 bpy.ops.mesh.primitive_cylinder_add(vertices=n,radius=r,depth=d,location=loc,rotation=rot);o=bpy.context.object;o.data.materials.append(m)
 if m==endwood:
  uv=o.data.uv_layers.active
  for p in o.data.polygons:
   for li in p.loop_indices:
    v=o.data.vertices[o.data.loops[li].vertex_index].co;uv.data[li].uv=(.5+v.x/(2*r),.5+v.y/(2*r))
 return o
def rod(a,b,r,m,n=8):
 a,b=Vector(a),Vector(b);o=cyl((a+b)/2,r,(b-a).length,m,n);o.rotation_euler=(b-a).to_track_quat("Z","Y").to_euler();return o
def vessel(profile,m,n=24):
 v=[(r*math.cos(i*math.tau/n),r*math.sin(i*math.tau/n),z) for z,r in profile for i in range(n)]
 f=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(profile)-1) for i in range(n)]
 me=bpy.data.meshes.new("Lathe");me.from_pydata(v,[],f);me.update();o=bpy.data.objects.new("Vessel",me);bpy.context.collection.objects.link(o);me.materials.append(m)
 uv=me.uv_layers.new(name="UVMap")
 for p in me.polygons:
  for li in p.loop_indices:
   vi=me.loops[li].vertex_index;uv.data[li].uv=(vi%n/n,vi//n/max(1,len(profile)-1))
 for p in me.polygons:p.use_smooth=True
 return o
def wheel(x,y,z,r):
 for i in range(8):
  a=i*math.tau/8;rod((x,y,z),(x+r*math.cos(a),y,z+r*math.sin(a)),.025,wood)
 bpy.ops.mesh.primitive_torus_add(major_segments=24,minor_segments=6,location=(x,y,z),major_radius=r,minor_radius=.035,rotation=(math.pi/2,0,0));bpy.context.object.data.materials.append(dark)
def build(k):
 if k in ["crate","chest","trough","tub"]:
  w=.9 if k=="trough" else .65
  box((0,0,.06),(w,.48,.12),wood)
  for s in [-1,1]:
   for j in range(3):
    box((0,s*.24,.14+j*.12),(w,.045,.115),wood);box((s*w/2,0,.14+j*.12),(.045,.48,.115),wood)
  if k=="chest":
   box((0,0,.49),(w+.04,.53,.09),dark)
   for x in [-.2,.2]:box((x,-.27,.28),(.055,.025,.44),iron)
 elif k in ["bucket","clay_pot","jug","bowl","cup","plate","mortar","basket"]:
  h,r={"bucket":(.5,.28),"clay_pot":(.55,.29),"jug":(.7,.24),"bowl":(.19,.3),"cup":(.27,.12),"plate":(.06,.33),"mortar":(.25,.2),"basket":(.36,.32)}[k]
  m=wood if k=="bucket" else stone if k=="mortar" else flax if k=="basket" else clay
  top=r*.55 if k=="jug" else r
  vessel([(0,0),(0,r*.65),(h*.35,r),(h,top),(h,top-.025),(h*.35,r-.035),(.035,r*.6),(.035,0)],m)
  if k=="bucket":
   for z in [.13,.38]:vessel([(z,r+.004),(z+.045,r+.004)],iron)
  if k in ["jug","cup"]:
   for i in range(12):
    a=-math.pi/2+i*math.pi/12;b=-math.pi/2+(i+1)*math.pi/12
    rod((top+.13*math.cos(a),0,h*.64+h*.23*math.sin(a)),(top+.13*math.cos(b),0,h*.64+h*.23*math.sin(b)),.028,m)
  if k in ["bucket","basket"]:
   for i in range(12):
    a=i*math.pi/12;b=(i+1)*math.pi/12
    rod((r*math.cos(a),0,h+r*.7*math.sin(a)),(r*math.cos(b),0,h+r*.7*math.sin(b)),.018,dark)
 elif k in ["stool","bench","table","workbench","shelf"]:
  w=.42 if k=="stool" else 1.05;d=.42 if k in ["stool","table","workbench"] else .32;h=.42 if k in ["stool","bench"] else .8
  for x in [-w*.4,w*.4]:
   for y in [-d*.4,d*.4]:box((x,y,h/2),(.075,.075,h),dark)
  for j in range(3):box((0,(j-1)*d/3,h),(w,d/3-.006,.075),wood)
  if k in ["shelf","workbench"]:box((0,0,.22),(w,d,.06),wood)
  if k=="shelf":box((0,0,1.2),(w,d,.06),wood);[box((x,0,.95),(.07,d,.55),dark) for x in [-w*.45,w*.45]]
 elif k in ["ladder","fence","gate","drying_rack","signpost"]:
  h=1.2 if k in ["ladder","drying_rack","signpost"] else .65
  for x in [-.4,.4]:box((x,0,h/2),(.09,.09,h),dark)
  for j in range(5 if k=="ladder" else 2):box((0,0,.18+j*(h-.25)/(5 if k=="ladder" else 2)),(.85,.07,.065),wood)
  if k=="gate":rod((-.4,0,.1),(.4,0,.6),.045,wood)
  if k=="signpost":box((0,0,.95),(.75,.07,.25),wood)
  if k=="drying_rack":
   for x in [-.25,0,.25]:box((x,0,.65),(.14,.035,.32),flax)
 elif k in ["woodpile","plank_stack","log_stack","stump"]:
  if k=="stump":cyl((0,0,.18),.28,.36,bark,16);cyl((0,0,.365),.26,.015,endwood,16)
  else:
   for j in range(3):
    for i in range(3-j):
     x=(i-(2-j)/2)*.2
     if k=="plank_stack":box((x,0,.045+j*.08),(.19,.8,.075),fresh if i%2 else aged)
     else:cyl((x,0,.11+j*.17),.105,.65,bark,14,(math.pi/2,0,0));cyl((x,-.328,.11+j*.17),.098,.008,endwood,14,(math.pi/2,0,0))
 elif k in ["rock","boulder","cairn","millstone"]:
  if k=="millstone":cyl((0,0,.12),.4,.24,stone,24);cyl((0,0,.25),.06,.12,dark)
  else:
   for j in range(3 if k=="cairn" else 1):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1,location=(0,0,.18+j*.22));o=bpy.context.object;o.scale=(.4/(1+j*.3),.29/(1+j*.3),.25/(1+j*.3));o.data.materials.append(stone)
 elif k in ["sack","hay_bale","wheat_bundle","flax_bundle","rope_coil"]:
  if k=="sack":vessel([(0,0),(0,.2),(.12,.29),(.35,.27),(.5,.12),(.55,.07),(.6,.11),(.62,0)],flax);cyl((0,0,.55),.08,.025,dark)
  elif k=="hay_bale":
   box((0,0,.22),(.7,.45,.44),hay)
   rng=random.Random(71)
   for i in range(65):
    x=rng.uniform(-.33,.33);y=rng.uniform(-.21,.21)
    rod((x,y,.438),(x+rng.uniform(-.035,.035),y+rng.uniform(-.035,.035),.45+rng.uniform(0,.025)),.006,hay,4)
   for x in [-.22,.22]:
    for a,b in [((x,-.23,.03),(x,-.23,.44)),((x,-.23,.44),(x,.23,.44)),((x,.23,.44),(x,.23,.03))]:rod(a,b,.012,flax,6)
  elif k=="rope_coil":
   for j in range(4):
    bpy.ops.mesh.primitive_torus_add(major_segments=24,minor_segments=6,location=(0,0,.025+j*.035),major_radius=.22-j*.025,minor_radius=.024);bpy.context.object.data.materials.append(flax)
  else:
   for i in range(16):
    a=i*2.4;rod((.08*math.cos(a),.08*math.sin(a),0),(.17*math.cos(a),.17*math.sin(a),.6+(i%3)*.04),.014,hay if k=="wheat_bundle" else flax)
   cyl((0,0,.25),.13,.035,dark)
 elif k in ["cart","wheel","handcart","plow"]:
  if k=="wheel":wheel(0,0,.36,.33)
  else:
   box((0,0,.4),(.85,.55,.09),wood)
   for y in [-.33,.33]:wheel(0,y,.3,.28)
   for y in [-.2,.2]:rod((.3,y,.4),(1,y,.5),.035,dark)
   if k=="cart":
    for y in [-.25,.25]:box((0,y,.58),(.85,.06,.3),wood)
   if k=="plow":box((-.3,0,.15),(.3,.17,.12),iron,.4)
 elif k in ["pestle","rake","hoe","shovel","axe","hammer","torch"]:
  rod((0,0,.02),(.35,0,.85),.035,wood)
  if k=="rake":
   box((.35,0,.85),(.09,.48,.06),dark)
   for y in [-.2,-.1,0,.1,.2]:box((.35,y,.79),(.035,.035,.14),iron)
  elif k=="torch":cyl((.35,0,.87),.075,.18,flax)
  elif k=="pestle":cyl((.35,0,.85),.065,.14,wood)
  elif k=="axe":
   box((.35,0,.85),(.13,.085,.09),iron)
   me=bpy.data.meshes.new("Forged axe blade");me.from_pydata([(x,y,z) for y in [-.025,.025] for x,z in [( .35,.81),(.56,.72),(.60,.97),(.35,.89)]],[],[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]);me.update();o=bpy.data.objects.new("Blade",me);bpy.context.collection.objects.link(o);me.materials.append(iron)
  elif k=="shovel":box((.35,0,.85),(.19,.045,.29),iron)
  elif k=="hoe":box((.43,0,.85),(.22,.16,.045),iron)
  else:box((.35,0,.85),(.25,.085,.09),iron)
 elif k in ["anvil","forge","well","lantern"]:
  if k=="anvil":
   cyl((0,0,.17),.23,.34,dark,16)
   box((0,0,.36),(.34,.25,.08),iron);box((0,0,.44),(.22,.17,.14),iron);box((-.05,0,.54),(.48,.24,.1),iron)
   bpy.ops.mesh.primitive_cone_add(vertices=16,radius1=.115,radius2=.012,depth=.34,location=(.32,0,.54),rotation=(0,math.pi/2,0));bpy.context.object.data.materials.append(iron)
  elif k=="well":
   vessel([(0,.32),(0,.46),(.46,.46),(.46,.32),(0,.32)],stone,32)
   for j in range(3):
    for i in range(12):
     a=i*math.tau/12;o=box((.42*math.cos(a),.42*math.sin(a),.08+j*.15),(.15,.24,.145),stone);o.rotation_euler.z=a+j*.08
   for x in [-.47,.47]:box((x,0,.65),(.09,.09,1.3),wood)
   rod((-.47,0,1.05),(.47,0,1.05),.06,dark)
  elif k=="forge":
   box((0,0,.18),(.8,.65,.36),stone)
   box((0,0,.37),(.68,.53,.06),dark)
   for x in [-.33,.33]:box((x,0,.48),(.12,.58,.22),stone)
   box((0,.25,.55),(.7,.13,.36),stone)
   box((0,.22,.82),(.38,.29,.3),stone)
   box((0,.22,1.02),(.25,.24,.22),stone)
   for i in range(9):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=.065,location=((i%3-1)*.12,(i//3-1)*.1,.42));bpy.context.object.data.materials.append(dark)
   rod((.38,0,.45),(.67,0,.45),.035,iron,8)
  else:
   box((0,0,.05),(.25,.25,.1),iron);box((0,0,.38),(.25,.25,.07),iron)
   for x in [-.1,.1]:
    for y in [-.1,.1]:box((x,y,.22),(.025,.025,.32),iron)
   cyl((0,0,.15),.06,.17,flax)
 else:raise ValueError(k)
s=bpy.context.scene;s.render.engine="CYCLES";s.cycles.device="CPU";s.cycles.samples=12;s.cycles.use_denoising=True;s.render.resolution_x=384;s.render.resolution_y=384;s.render.resolution_percentage=100
s.world=bpy.data.worlds.new("World");s.world.color=(.3,.3,.3)
for pos,power in [((3,-4,5),650),((-3,2,4),450)]:
 bpy.ops.object.light_add(type="AREA",location=pos);o=bpy.context.object;o.data.energy=power;o.data.size=4;o.rotation_euler=(-o.location).to_track_quat("-Z","Y").to_euler()
bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.type="ORTHO";s.camera=cam
for idx,k in enumerate(names,1):
 for o in list(s.objects):
  if o.type=="MESH":bpy.data.objects.remove(o,do_unlink=True)
 build(k)
 objs=[o for o in s.objects if o.type=="MESH"];assert objs
 bpy.ops.object.select_all(action="DESELECT")
 for o in objs:o.select_set(True)
 bpy.context.view_layer.objects.active=objs[0];bpy.ops.object.join()
 o=bpy.context.object;bpy.context.view_layer.update()
 if k in ["axe"]: 
  bpy.ops.object.mode_set(mode="EDIT");bpy.ops.mesh.select_all(action="SELECT");bpy.ops.uv.smart_project(island_margin=.02);bpy.ops.object.mode_set(mode="OBJECT")
 pts=[o.matrix_world@Vector(p) for p in o.bound_box];lo=Vector(tuple(min(p[i] for p in pts) for i in range(3)));hi=Vector(tuple(max(p[i] for p in pts) for i in range(3)));center=(lo+hi)/2
 ident=f"{idx:02d}_{k}"
 bpy.ops.export_scene.gltf(filepath=str(root/(ident+".glb")),export_format="GLB",use_selection=True)
 (root/(ident+".json")).write_text(json.dumps({"category":"prop","name":k,"visual":"pending"}))
 cam.data.ortho_scale=max(hi-lo)*1.75
 for view,pos in [("front",(2,-3,1.5)),("back",(-2,3,1.5)),("game",(2,-3,4))]:
  cam.location=center+Vector(pos);cam.rotation_euler=(center-cam.location).to_track_quat("-Z","Y").to_euler();s.render.filepath=str(root/(ident+"_"+view+".png"));bpy.ops.render.render(write_still=True)
(root/"manifest.json").write_text(json.dumps({"count":len(names),"names":names,"status":"draft"},indent=2))

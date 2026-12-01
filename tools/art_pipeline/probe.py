import bpy, pathlib, json, struct, math, random
import numpy as np
from mathutils import Vector
root=pathlib.Path("assets/art-library/pipeline-test")
root.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
random.seed(52)
N=512
y,x=np.mgrid[0:N,0:N]/N
rng=np.random.default_rng(52)
warp=x+.012*np.sin(y*11+x*17)+.004*np.sin(y*39+x*30)
phase=warp*32+1.5*np.sin(warp*13)+.3*np.sin(y*8)
grain=np.power(.5+.5*np.sin(2*np.pi*phase),9)
fine=np.sin(2*np.pi*(warp*91+.5*np.sin(y*15)))
wear=.5+.5*np.sin(x*19+y*8)*np.sin(y*14-x*7)
knots=np.zeros_like(x)
for cx,cy in [(.24,.32),(.72,.68),(.48,.13)]:
    r=np.sqrt(((x-cx)*2.8)**2+((y-cy)*.55)**2)
    knots+=np.exp(-r*18)*(.5+.5*np.cos(r*180))
noise=rng.random((N,N))
g=np.clip(.49-.045*grain+.009*fine+.24*wear-.38*knots+.035*noise-.19*np.exp(-y*8)-.10*np.exp(-(1-y)*14),.09,.85)
def image(name,arr,linear=False):
    im=bpy.data.images.new(name,width=N,height=N,alpha=True)
    if linear: im.colorspace_settings.name='Non-Color'
    rgba=np.ones((N,N,4),dtype=np.float32);rgba[:,:,:3]=arr
    im.pixels.foreach_set(rgba.ravel());im.filepath_raw=str(root/(name+".png"));im.file_format='PNG';im.save();im.pack();return im
def mat(name,color,rough,metal=0,tex=None,normal=None):
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;p=n.get("Principled BSDF");p.inputs["Base Color"].default_value=(*color,1);p.inputs["Roughness"].default_value=rough;p.inputs["Metallic"].default_value=metal
    if tex:
        t=n.new("ShaderNodeTexImage");t.image=tex;m.node_tree.links.new(t.outputs["Color"],p.inputs["Base Color"])
    if normal:
        t=n.new("ShaderNodeTexImage");t.image=normal;b=n.new("ShaderNodeNormalMap");m.node_tree.links.new(t.outputs["Color"],b.inputs["Color"]);m.node_tree.links.new(b.outputs["Normal"],p.inputs["Normal"])
    return m
def normalmap(name,h,strength):
    dy,dx=np.gradient(h);v=np.stack([-dx*strength,-dy*strength,np.ones_like(h)],axis=-1);v/=np.linalg.norm(v,axis=-1,keepdims=True);return image(name,v*.5+.5,True)
woodtex=image("barrel_v6_oak_color",g[:,:,None]*np.array([.34,.235,.145]))
woodnorm=normalmap("barrel_v6_oak_normal",g,1.3)
wood=mat("Aged oak",(.2,.1,.05),.86,tex=woodtex,normal=woodnorm)
rust=np.clip(.5+.24*np.sin(x*37+y*24)*np.sin(y*45-x*21)+.18*noise,0,1)
irontex=image("barrel_v6_iron_color",np.stack([.12+rust*.12,.13+rust*.045,.13+rust*.015],axis=-1))
iron=mat("Oxidized forged iron",(.12,.12,.12),.67,.8,irontex,normalmap("barrel_v6_iron_normal",noise,1.2))
dark=mat("Dark seams",(.045,.025,.012),.95)
def mesh(name,v,f,uv,material):
    me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update();ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob);me.materials.append(material)
    layer=me.uv_layers.new()
    for p in me.polygons:
        for li in p.loop_indices: layer.data[li].uv=uv[me.loops[li].vertex_index]
    return ob
def radius(z):return .34+.105*math.sin(math.pi*z)**.85
# Single closed barrel shell, seams baked into color.
seam=np.exp(-((np.minimum((x*22)%1,1-(x*22)%1))/.035)**2)
g2=np.clip(g*(1-.40*seam)+.025*np.sin(np.floor(x*22)*8),.06,.9)
woodtex=image("barrel_v6_shell_color",g2[:,:,None]*np.array([.40,.28,.18]))
wood=mat("Aged fitted oak",(.2,.1,.05),.86,tex=woodtex,normal=normalmap("barrel_v6_shell_normal",g2,1.5))
v=[];uv=[]
for j in range(9):
    z=j/8
    for k in range(45):
        a=k/44*2*math.pi;r=radius(z)
        v.append((r*math.cos(a),r*math.sin(a),z));uv.append((k/44,z))
ob=mesh("Closed oak shell",v,[(j*45+k,j*45+k+1,(j+1)*45+k+1,(j+1)*45+k) for j in range(8) for k in range(44)],uv,wood)
for p in ob.data.polygons:p.use_smooth=True
for z in [.10,.31,.69,.90]:
    v=[];uv=[]
    for j in range(2):
        zz=z+(j-.5)*.073
        for k in range(45):
            a=k/44*2*math.pi
            q=zz*8; lo=int(q); t=q-lo
            shell_r=(1-t)*radius(lo/8)+t*radius((lo+1)/8)
            r=shell_r+.003
            v.append((r*math.cos(a),r*math.sin(a),zz));uv.append((k/44*3,j))
    ob=mesh("Flat iron band",v,[(k,k+1,k+46,k+45) for k in range(44)],uv,iron)
    for p in ob.data.polygons:p.use_smooth=True
# Closed circular lid with baked plank seams
lidseam=np.exp(-(np.minimum((x*7)%1,1-(x*7)%1)/.025)**2)
lidtex=image("barrel_v6_lid_color",np.clip(g*(1-.55*lidseam),.06,1)[:,:,None]*np.array([.42,.30,.19]))
lidmat=mat("Oak lid boards",(.2,.1,.05),.9,tex=lidtex)
for z,material in [(0,dark),(.985,lidmat)]:
    v=[(0,0,z)]+[(radius(z)*math.cos(k*2*math.pi/44),radius(z)*math.sin(k*2*math.pi/44),z) for k in range(44)]
    uv=[(.5+xx/.72,.5+yy/.72) for xx,yy,zz in v]
    mesh("Closed cap",v,[(0,1+k,1+(k+1)%44) if z else (0,1+(k+1)%44,1+k) for k in range(44)],uv,material)
# Apply geometry and consolidate into one mesh while preserving materials.
bpy.ops.object.select_all(action='DESELECT')
for ob in list(bpy.context.scene.objects):
    if ob.type=='MESH':
        bpy.context.view_layer.objects.active=ob
        for mod in list(ob.modifiers): bpy.ops.object.modifier_apply(modifier=mod.name)
        ob.select_set(True)
bpy.ops.object.join()
bpy.context.object.name="Aged Nordic barrel"
bpy.ops.export_scene.gltf(filepath=str(root/"barrel_v6.glb"),export_format="GLB")
data=(root/"barrel_v6.glb").read_bytes()
magic,version,length=struct.unpack_from('<4sII',data);assert magic==b'glTF' and version==2 and length==len(data)
# Reimport actual exported asset before rendering, so textures and geometry are tested.
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.gltf(filepath=str(root/"barrel_v6.glb"))
objects=[o for o in bpy.context.scene.objects if o.type=='MESH']
assert objects and any(m and m.use_nodes and any(n.type=='TEX_IMAGE' for n in m.node_tree.nodes) for o in objects for m in o.data.materials)
triangles=sum(len(o.data.loop_triangles) for o in objects if not o.data.calc_loop_triangles())
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.015));bpy.context.object.data.materials.append(mat("Studio floor",(.12,.13,.12),.95))
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=16;s.render.resolution_x=640;s.render.resolution_y=640;s.render.resolution_percentage=100
s.world=bpy.data.worlds.new("Studio");s.world.use_nodes=True;s.world.node_tree.nodes.get("Background").inputs[0].default_value=(.35,.38,.43,1);s.world.node_tree.nodes.get("Background").inputs[1].default_value=.45
for pos,power,size in [((2,-3,4),450,3),((-3,-1,2),160,3),((1,3,3),300,2)]:
    bpy.ops.object.light_add(type='AREA',location=pos);o=bpy.context.object;o.data.energy=power;o.data.size=size;o.rotation_euler=(Vector((0,0,.5))-o.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.type='ORTHO';cam.data.ortho_scale=1.55;s.camera=cam
for name,pos in [('front',(2,-3,1.8)),('back',(-2,3,1.8)),('game',(2,-3,4))]:
    cam.location=pos;cam.rotation_euler=(Vector((0,0,.5))-cam.location).to_track_quat('-Z','Y').to_euler();s.render.filepath=str(root/("barrel_v6_"+name+".png"));bpy.ops.render.render(write_still=True)
(root/"barrel_v6_report.json").write_text(json.dumps({"status":"export_reimport_passed","bytes":len(data),"triangles":triangles,"mesh_objects":len(objects),"visual_qa":"pending","game_runtime":"not_tested"},indent=2))

# Independent batch of farm props, shared materials and camera.
batch=root.parent/"staging"/"farm-props-50";batch.mkdir(parents=True,exist_ok=True)
def cube(name,loc,scale,material,bevel=.015):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=scale;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(material)
    if bevel:
        m=o.modifiers.new("Worn edges","BEVEL");m.width=bevel;m.segments=1
    return o
def cylinder(name,loc,r,depth,material,vertices=16,rotation=(0,0,0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices,radius=r,depth=depth,location=loc,rotation=rotation);o=bpy.context.object;o.name=name;o.data.materials.append(material);return o
# Reuse imported barrel materials, not orphaned original datablocks.
wood=bpy.data.materials.get("Aged fitted oak") or wood
iron=bpy.data.materials.get("Oxidized forged iron") or iron
cloth=mat("Coarse flax",(.29,.22,.13),.95)
bark=mat("Weathered bark",(.12,.075,.04),.95)
endwood=mat("Cut wood",(.42,.28,.15),.88)
s.render.resolution_x=384;s.render.resolution_y=384;s.cycles.samples=8
for idx in range(50):
    asset=["crate","bucket","sack","firewood","barrel"][idx%5]
    variant=idx//5
    ident=f"{idx+1:02d}_{asset}"
    for o in list(bpy.context.scene.objects):
        if o.type=="MESH" and o.name!="Plane":bpy.data.objects.remove(o,do_unlink=True)
    if asset=="crate":
        for i in range(4):
            z=.085+i*.15
            for side in [-1,1]:
                cube("Side plank",(0,side*.34,z),(.72,.055,.145),wood)
                cube("End plank",(side*.34,0,z),(.055,.62,.145),wood)
        cube("Base",(0,0,.035),(.68,.68,.07),wood)
        for a in [-1,1]:
            for b in [-1,1]:cube("Corner brace",(a*.32,b*.32,.31),(.085,.085,.62),wood)
    elif asset=="bucket":
        v=[];uv=[]
        for z,r in [(0,.23),(.45,.30),(.45,.265),(.045,.20)]:
            for k in range(25):
                a=k*math.tau/24;v.append((r*math.cos(a),r*math.sin(a),z));uv.append((k/24,z))
        mesh("Hollow bucket",v,[(j*25+k,j*25+k+1,(j+1)*25+k+1,(j+1)*25+k) for j in range(3) for k in range(24)],uv,wood)
        cylinder("Bottom",(0,0,.025),.23,.05,wood,24)
        for z in [.09,.37]:
            v=[];uv=[]
            for j in range(2):
                zz=z+(j-.5)*.045;r=.23+.07*zz/.45+.002
                for k in range(25):
                    a=k*math.tau/24;v.append((r*math.cos(a),r*math.sin(a),zz));uv.append((k/24,j))
            mesh("Hoop",v,[(k,k+1,k+26,k+25) for k in range(24)],uv,iron)
        cu=bpy.data.curves.new("Bail","CURVE");cu.dimensions="3D";cu.bevel_depth=.014;cu.bevel_resolution=1;sp=cu.splines.new("POLY");sp.points.add(16)
        for i,p in enumerate(sp.points):
            a=math.pi*i/16;p.co=(.30*math.cos(a),0,.40+.31*math.sin(a),1)
        o=bpy.data.objects.new("Iron handle",cu);bpy.context.collection.objects.link(o);o.data.materials.append(iron);bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.convert(target="MESH")
    elif asset=="sack":
        v=[];uv=[]
        for j,(z,r) in enumerate([(0,.12),(.04,.24),(.18,.29),(.36,.27),(.50,.19),(.56,.08),(.61,.12),(.65,.11)]):
            for k in range(25):
                a=k*math.tau/24;rr=r*(1+.055*math.sin(a*5+j*.4));v.append((rr*math.cos(a),rr*.82*math.sin(a),z));uv.append((k/24,z))
        o=mesh("Gathered linen sack",v,[(j*25+k,j*25+k+1,(j+1)*25+k+1,(j+1)*25+k) for j in range(7) for k in range(24)],uv,cloth)
        for p in o.data.polygons:p.use_smooth=True
        cylinder("Tied neck",(0,0,.56),.087,.035,wood)
        cylinder("Folded top",(0,0,.645),.108,.012,cloth)
    elif asset=="firewood":
        for row,n in enumerate([3,2,1]):
            for i in range(n):
                xx=(i-(n-1)/2)*.22;zz=.11+row*.18
                cylinder("Split log",(xx,0,zz),.112,.67,bark,9,(math.pi/2,0,0))
                for side in [-1,1]:cylinder("Cut end",(xx,side*.337,zz),.105,.008,endwood,9,(math.pi/2,0,0))
    else:
        bpy.ops.import_scene.gltf(filepath=str(root/"barrel_v6.glb"))
    # Vary proportions and construction scale, keeping material family consistent.
    sx=1+((variant%5)-2)*.075;sy=1+((variant//5)*2-1)*.09;sz=1+((variant*3%7)-3)*.055
    for o in bpy.context.scene.objects:
        if o.type=="MESH" and o.name!="Plane":
            o.location.x*=sx;o.location.y*=sy;o.location.z*=sz
            o.scale.x*=sx;o.scale.y*=sy;o.scale.z*=sz
    bpy.ops.object.select_all(action="DESELECT")
    for o in bpy.context.scene.objects:
        if o.type=="MESH" and o.name!="Plane":o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.export_scene.gltf(filepath=str(batch/(ident+".glb")),export_format="GLB",use_selection=True)
    (batch/(ident+".json")).write_text(json.dumps({"category":"prop"}))
    for name,pos in [('front',(2,-3,1.8)),('back',(-2,3,1.8)),('game',(2,-3,4))]:
        cam.location=pos;cam.rotation_euler=(Vector((0,0,.32))-cam.location).to_track_quat('-Z','Y').to_euler();s.render.filepath=str(batch/(ident+"_"+name+".png"));bpy.ops.render.render(write_still=True)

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
g=np.clip(.49-.095*grain+.018*fine+.19*wear-.30*knots+.035*noise-.19*np.exp(-y*8)-.10*np.exp(-(1-y)*14),.09,.85)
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
woodtex=image("barrel_v3_oak_color",g[:,:,None]*np.array([.34,.235,.145]))
woodnorm=normalmap("barrel_v3_oak_normal",g,1.3)
wood=mat("Aged oak",(.2,.1,.05),.86,tex=woodtex,normal=woodnorm)
rust=np.clip(.5+.24*np.sin(x*37+y*24)*np.sin(y*45-x*21)+.18*noise,0,1)
irontex=image("barrel_v3_iron_color",np.stack([.12+rust*.12,.13+rust*.045,.13+rust*.015],axis=-1))
iron=mat("Oxidized forged iron",(.12,.12,.12),.67,.8,irontex,normalmap("barrel_v3_iron_normal",noise,1.2))
dark=mat("Dark seams",(.045,.025,.012),.95)
def mesh(name,v,f,uv,material):
    me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update();ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob);me.materials.append(material)
    layer=me.uv_layers.new()
    for p in me.polygons:
        for li in p.loop_indices: layer.data[li].uv=uv[me.loops[li].vertex_index]
    return ob
def radius(z):return .34+.105*math.sin(math.pi*z)**.85
for i in range(22):
    a=2*math.pi*i/22;d=math.pi/22-.001
    v=[];uv=[]
    for j in range(17):
        z=j/16
        for k in range(5):
            t=k/4;ang=a+(2*t-1)*d;r=radius(z)+.001*math.sin(i*4+j*.3)
            v.append((r*math.cos(ang),r*math.sin(ang),z));uv.append((t*.27+(i*.137)% .70,z))
    ob=mesh("Oak stave %02d"%i,v,[(j*5+k,j*5+k+1,(j+1)*5+k+1,(j+1)*5+k) for j in range(16) for k in range(4)],uv,wood)
    for p in ob.data.polygons:p.use_smooth=True
    m=ob.modifiers.new("Solid oak","SOLIDIFY");m.thickness=.026
    m=ob.modifiers.new("Worn edges","BEVEL");m.width=.003;m.segments=2
for z in [.10,.31,.69,.90]:
    v=[];uv=[]
    for j in range(2):
        zz=z+(j-.5)*.073
        for k in range(97):
            a=k/96*2*math.pi;r=radius(zz)+.012+.0015*math.sin(a*17)
            v.append((r*math.cos(a),r*math.sin(a),zz));uv.append((k/96*3,j))
    ob=mesh("Wide flat forged hoop",v,[(k,k+1,k+98,k+97) for k in range(96)],uv,iron)
    for p in ob.data.polygons:p.use_smooth=True
    m=ob.modifiers.new("Iron thickness","SOLIDIFY");m.thickness=.012
    m=ob.modifiers.new("Rounded edge","BEVEL");m.width=.003;m.segments=2
    for a in [.3,3.44]:
        r=radius(z)+.024
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=6,radius=.013,location=(r*math.cos(a),r*math.sin(a),z))
        ob=bpy.context.object;ob.scale=(1,1,.8);ob.data.materials.append(iron)
# Recessed lid with separate fitted boards and UVs aligned along grain
bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=.323,depth=.035,location=(0,0,.953))
bpy.context.object.data.materials.append(dark)
for i in range(7):
    x0=-.315+i*.09+.002;x1=x0+.086
    v=[];uv=[]
    for xx in [x0,x1]:
        yy=math.sqrt(max(0,.321**2-xx**2))
        for sy in [-1,1]:
            v.append((xx,sy*yy,.978));uv.append(((xx+.32)*1.5,(sy*yy+.32)*1.5))
    ob=mesh("Lid board",v,[(0,2,3,1)],uv,wood);m=ob.modifiers.new("Board thickness","SOLIDIFY");m.thickness=.018
# Dark continuous backing prevents daylight between fitted staves.
v=[];uv=[]
for j in range(17):
    z=j/16
    for k in range(65):
        a=k/64*2*math.pi;r=radius(z)-.012
        v.append((r*math.cos(a),r*math.sin(a),z));uv.append((k/64,z))
mesh("Sealed barrel interior",v,[(j*65+k,j*65+k+1,(j+1)*65+k+1,(j+1)*65+k) for j in range(16) for k in range(64)],uv,dark)
# Apply geometry and consolidate into one mesh while preserving materials.
bpy.ops.object.select_all(action='DESELECT')
for ob in list(bpy.context.scene.objects):
    if ob.type=='MESH':
        bpy.context.view_layer.objects.active=ob
        for mod in list(ob.modifiers): bpy.ops.object.modifier_apply(modifier=mod.name)
        ob.select_set(True)
bpy.ops.object.join()
bpy.context.object.name="Aged Nordic barrel"
bpy.ops.export_scene.gltf(filepath=str(root/"barrel_v3.glb"),export_format="GLB")
data=(root/"barrel_v3.glb").read_bytes()
magic,version,length=struct.unpack_from('<4sII',data);assert magic==b'glTF' and version==2 and length==len(data)
# Reimport actual exported asset before rendering, so textures and geometry are tested.
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.gltf(filepath=str(root/"barrel_v3.glb"))
objects=[o for o in bpy.context.scene.objects if o.type=='MESH']
assert objects and any(m and m.use_nodes and any(n.type=='TEX_IMAGE' for n in m.node_tree.nodes) for o in objects for m in o.data.materials)
triangles=sum(len(o.data.loop_triangles) for o in objects if not o.data.calc_loop_triangles())
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.015));bpy.context.object.data.materials.append(mat("Studio floor",(.12,.13,.12),.95))
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=32;s.render.resolution_x=640;s.render.resolution_y=640;s.render.resolution_percentage=100
s.world=bpy.data.worlds.new("Studio");s.world.use_nodes=True;s.world.node_tree.nodes.get("Background").inputs[0].default_value=(.35,.38,.43,1);s.world.node_tree.nodes.get("Background").inputs[1].default_value=.45
for pos,power,size in [((2,-3,4),450,3),((-3,-1,2),160,3),((1,3,3),300,2)]:
    bpy.ops.object.light_add(type='AREA',location=pos);o=bpy.context.object;o.data.energy=power;o.data.size=size;o.rotation_euler=(Vector((0,0,.5))-o.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.type='ORTHO';cam.data.ortho_scale=1.55;s.camera=cam
for name,pos in [('front',(2,-3,1.8)),('back',(-2,3,1.8)),('game',(2,-3,4))]:
    cam.location=pos;cam.rotation_euler=(Vector((0,0,.5))-cam.location).to_track_quat('-Z','Y').to_euler();s.render.filepath=str(root/("barrel_v3_"+name+".png"));bpy.ops.render.render(write_still=True)
(root/"barrel_v3_report.json").write_text(json.dumps({"status":"export_reimport_passed","bytes":len(data),"triangles":triangles,"mesh_objects":len(objects),"visual_qa":"pending","game_runtime":"not_tested"},indent=2))

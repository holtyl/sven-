import bpy, pathlib, json, struct
root=pathlib.Path("assets/art-library/pipeline-test")
root.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
import math, random
random.seed(72)
def material(name,c):
    m=bpy.data.materials.new(name); m.use_nodes=True
    m.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value=(*c,1)
    m.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value=.85
    return m
wood=material("Weathered oak",(.19,.095,.043))
cut=material("End grain",(.46,.28,.12))
iron=material("Dark forged iron",(.075,.08,.075))
stone=[material("Granite "+str(i),(.19+i*.025,.20+i*.023,.18+i*.02)) for i in range(5)]
def mesh(name,verts,faces,mat):
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.update()
    ob=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(ob); ob.data.materials.append(mat); return ob
# Coopered barrel: curved individual staves with gaps and bevels.
for i in range(18):
    a=2*math.pi*i/18; d=math.pi/18-.008
    levels=[(0,.34),(.12,.39),(.48,.44),(.84,.39),(.96,.34)]
    v=[(r*math.cos(a+s*d)-.85,r*math.sin(a+s*d),z) for z,r in levels for s in [-1,1]]
    ob=mesh("Oak stave",v,[(j,j+1,j+3,j+2) for j in range(0,8,2)],wood)
    mod=ob.modifiers.new("Thickness","SOLIDIFY");mod.thickness=.035
    mod=ob.modifiers.new("Soft edges","BEVEL");mod.width=.008;mod.segments=2
for z,r in [(.12,.393),(.29,.429),(.67,.429),(.84,.393)]:
    bpy.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=.022,major_segments=48,minor_segments=8,location=(-.85,0,z))
    bpy.context.object.data.materials.append(iron)
bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=.33,depth=.035,location=(-.85,0,.925))
bpy.context.object.data.materials.append(cut)
# Irregular stone cairn, individual geometry rather than shared cube.
for i in range(7):
    z=.12+i*.105
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1,location=(.65+random.uniform(-.07,.07),.1,z))
    ob=bpy.context.object;ob.name="Weathered granite"
    r=.34-i*.027
    for p in ob.data.vertices:
        p.co*=random.uniform(.88,1.12)
    ob.scale=(r,r*.8,.11);ob.rotation_euler.z=random.random()*6.28
    ob.data.materials.append(stone[i%5])

bpy.ops.export_scene.gltf(filepath=str(root/"probe.glb"),export_format="GLB")
from mathutils import Vector
bpy.ops.object.camera_add(location=(3,-4,3))
cam=bpy.context.object
cam.rotation_euler=(Vector((0,0,.45))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type="ORTHO"
cam.data.ortho_scale=3.4
bpy.context.scene.camera=cam
bpy.ops.object.light_add(type='AREA',location=(2,-3,5))
bpy.context.object.data.energy=700
bpy.context.object.data.shape='DISK'
bpy.context.object.data.size=4
s=bpy.context.scene
s.render.engine='CYCLES'
s.cycles.samples=32
s.render.resolution_x=768
s.render.resolution_y=768
s.render.resolution_percentage=100
s.world=bpy.data.worlds.new("Studio")
s.world.use_nodes=True
s.world.node_tree.nodes.get("Background").inputs[0].default_value=(.25,.28,.32,1)
s.world.node_tree.nodes.get("Background").inputs[1].default_value=.45
s.render.filepath=str(root/"render.png")
bpy.ops.render.render(write_still=True)
data=(root/"probe.glb").read_bytes()
magic,version,length=struct.unpack_from('<4sII',data)
assert magic==b'glTF' and version==2 and length==len(data)
assert (root/"render.png").read_bytes().startswith(b'\x89PNG\r\n\x1a\n')
(root/"report.json").write_text(json.dumps({"status":"asset_prototype_only","glb_bytes":len(data),"render":"render.png","visual_qa":"not_reviewed"},indent=2))

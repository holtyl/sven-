import bpy, pathlib, json, struct
root=pathlib.Path("assets/art-library/pipeline-test")
root.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_cube_add(size=1)
obj=bpy.context.object
obj.name="PipelineProbe_NotProduction"
mat=bpy.data.materials.new("Probe")
mat.diffuse_color=(0.3,0.18,0.08,1)
obj.data.materials.append(mat)
bpy.ops.export_scene.gltf(filepath=str(root/"probe.glb"),export_format="GLB")
from mathutils import Vector
bpy.ops.object.camera_add(location=(3,-4,3))
cam=bpy.context.object
cam.rotation_euler=(-cam.location).to_track_quat('-Z','Y').to_euler()
bpy.context.scene.camera=cam
bpy.ops.object.light_add(type='AREA',location=(2,-3,5))
bpy.context.object.data.energy=700
bpy.context.object.data.shape='DISK'
bpy.context.object.data.size=4
s=bpy.context.scene
s.render.engine='CYCLES'
s.cycles.samples=16
s.render.resolution_x=512
s.render.resolution_y=512
s.render.resolution_percentage=100
s.render.filepath=str(root/"render.png")
bpy.ops.render.render(write_still=True)
data=(root/"probe.glb").read_bytes()
magic,version,length=struct.unpack_from('<4sII',data)
assert magic==b'glTF' and version==2 and length==len(data)
assert (root/"render.png").read_bytes().startswith(b'\x89PNG\r\n\x1a\n')
(root/"report.json").write_text(json.dumps({"status":"technical_probe_only","glb_bytes":len(data),"render":"render.png","visual_qa":"not_reviewed"},indent=2))

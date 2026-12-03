import bpy, json, math, struct, os
from pathlib import Path
out=Path(os.environ["SVEN_OUT"])
report=[]
for f in sorted(out.glob("*/*.glb")):
 raw=f.read_bytes()
 magic,ver,size,m,typ=struct.unpack_from("<4sIII4s",raw)
 assert magic==b"glTF" and ver==2 and size==len(raw) and typ==b"JSON"
 g=json.loads(raw[20:20+m])
 assert len(g["meshes"])==1 and all("bufferView" in x for x in g.get("images",[]))
 assert len(g.get("images",[]))>=6 and not g.get("extensionsRequired")
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=str(f))
 obs=[o for o in bpy.context.scene.objects if o.type=="MESH"]
 assert len(obs)==1
 o=obs[0];o.data.calc_loop_triangles()
 tris=len(o.data.loop_triangles)
 assert 0<tris<=12000 and size<=8000000
 assert all(math.isfinite(a) for p in o.data.vertices for a in p.co)
 assert all(o.dimensions[i]>1 for i in range(3))
 report.append(dict(name=f.stem,blender_roundtrip=True,triangles=tris,bytes=size,meshes=1,primitives=len(g["meshes"][0]["primitives"]),embedded_maps=len(g["images"]),only_default_gltf_capabilities=True,browser="not tested",ios="not tested"))
assert len(report)==4
(out/"qa.json").write_text(json.dumps(report,indent=2))

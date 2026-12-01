import bpy, pathlib, json, struct, math
import numpy as np
root=pathlib.Path("assets/art-library")
spec=json.loads(pathlib.Path("tools/art_pipeline/production-standard.json").read_text())
for batch in sorted((root/"staging").glob("*")):
    if not batch.is_dir(): continue
    results=[]
    for p in sorted(batch.glob("*.glb")):
        item={"id":p.stem,"technical_pass":False,"visual":"pending","runtime":"pending"}
        try:
            data=p.read_bytes()
            magic,version,size=struct.unpack_from("<4sII",data)
            assert magic==b"glTF" and version==2 and size==len(data)
            bpy.ops.wm.read_factory_settings(use_empty=True)
            bpy.ops.import_scene.gltf(filepath=str(p))
            meshes=[o for o in bpy.context.scene.objects if o.type=="MESH"]
            assert meshes
            count=0
            for o in meshes:
                o.data.calc_loop_triangles();count+=len(o.data.loop_triangles)
                assert all(math.isfinite(v) for vert in o.data.vertices for v in vert.co)
            category=json.loads(p.with_suffix(".json").read_text())["category"]
            budget=spec["budgets"][category]
            assert 0<count<=budget["triangles"] and size<=budget["bytes"]
            for view in spec["required_views"]:
                im=bpy.data.images.load(str(batch/(p.stem+"_"+view+".png")))
                assert min(im.size)>=256
                bpy.data.images.remove(im)
            item.update(technical_pass=True,triangles=count,bytes=size,meshes=len(meshes),category=category)
        except Exception as e: item["error"]=str(e) or "Budget or validity check failed"
        results.append(item)
    (batch/"qa.json").write_text(json.dumps(results,indent=2))
    # Contact sheet of actual gameplay renders, never an artistic approval.
    paths=[batch/(r["id"]+"_game.png") for r in results if (batch/(r["id"]+"_game.png")).exists()]
    if paths:
        tile=192;cols=min(5,len(paths));rows=math.ceil(len(paths)/cols)
        sheet=np.ones((rows*tile,cols*tile,4),dtype=np.float32)*.12;sheet[:,:,3]=1
        for i,p in enumerate(paths):
            im=bpy.data.images.load(str(p));im.scale(tile,tile)
            a=np.empty(tile*tile*4,dtype=np.float32);im.pixels.foreach_get(a)
            y=(rows-1-i//cols)*tile;x=i%cols*tile;sheet[y:y+tile,x:x+tile]=a.reshape(tile,tile,4);bpy.data.images.remove(im)
        im=bpy.data.images.new("Contact sheet",width=cols*tile,height=rows*tile,alpha=True)
        im.pixels.foreach_set(sheet.ravel());im.filepath_raw=str(batch/"contact.png");im.file_format="PNG";im.save()

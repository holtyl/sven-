"""Sven house-specific GLB probes. Run from the repo root after export."""
import bpy,math,json,os
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[2]
file=Path(os.getenv('SVEN_AUDIT_GLB',str(root/'assets/art-library/staging/sven-house/mimir-rune-entry/mimir_log_rune_entry.glb')))
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.gltf(filepath=str(file))
o=next(q for q in bpy.context.scene.objects if q.type=='MESH')
m=o.data;m.calc_loop_triangles()
sg=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
def ray(p,d):
 hit,loc,n,face,*_=sg.ray_cast(dg,Vector(p),Vector(d),distance=12)
 return [o.data.materials[m.polygons[face].material_index].name,[round(q,4) for q in loc]] if hit else None
a={'mesh_count':sum(o.type=='MESH' for o in sg.objects),'nonfinite_positions':sum(not math.isfinite(v) for p in m.vertices for v in p.co),'degenerate_triangles':sum(t.area<1e-9 for t in m.loop_triangles)}
# At camera height under the eave; hit both jambs and lintel, with the old door between.
a['door_rays']={k:ray((3,y,z),(-1,0,0)) for k,y,z in [('left',-1.14,.91),('right',-.214,.91),('lintel',-.68,1.63),('door',-.68,.97)]}
# Confirm four corners of the improved entry-side window hit the jamb material, rather than a hole or backing.
a['window_corner_rays']={k:ray((3,y,z),(-1,0,0)) for k,y,z in [('lower_left',.52-.181,.985),('upper_left',.52-.181,1.384),('lower_right',.52+.181,.985),('upper_right',.52+.181,1.384)]}
assert a['mesh_count']==1 and a['nonfinite_positions']==0 and a['degenerate_triangles']==0,a
assert all('incised' in a['door_rays'][k][0] for k in ('left','right','lintel')),a
assert 'Pine' in a['door_rays']['door'][0],a
assert all('Oak' in v[0] for v in a['window_corner_rays'].values()),a
print(json.dumps(a,indent=2))
file.with_name('visual-qa-probes.json').write_text(json.dumps(a,indent=2)+'\n',encoding='utf-8')

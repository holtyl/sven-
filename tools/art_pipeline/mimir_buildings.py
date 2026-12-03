"""Revised Nordic buildings, based on Sven's house, without runtime bindings."""
import bpy,sys,os,math,random,struct,json,hashlib,re
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
import mimir_building_kit as kit
from mimir_buildings_coastal import fisherman,seahouse,shipyard
from mimir_buildings_work import dairy,smithy,carpenter
from mimir_buildings_rural import animalpen,hunter
from mimir_grounded_yard import yard
m=kit.m
base=Path(__file__).resolve().parents[2]
out=Path(os.getenv('SVEN_BUILDINGS_OUT',base/'assets/art-library/staging/sven-buildings/mimir-02'));out.mkdir(parents=True,exist_ok=True)
plans=[
 ('D01','fisherman-house','Дом рыбака','fishing-dwelling',fisherman),
 ('D02','coastal-house','Береговой дом','coastal-dwelling',seahouse),
 ('D03','hunter-cabin','Хижина охотника','woodland-dwelling',hunter),
 ('D04','dairy','Сыроварня','dairy-production-building',dairy),
 ('D05','smithy','Кузница','metalworking-production-building',smithy),
 ('D06','carpentry-house','Плотницкая','woodworking-production-building',carpenter),
 ('D07','animal-pen','Загон с укрытием','animal-enclosure-building',animalpen),
 ('D08','shipyard','Верфь','shipbuilding-workyard',shipyard),
]
grade=.075
def world_bounds(o):
 return [o.matrix_world@Vector(p) for p in o.bound_box]
def export(o,f):
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
 bpy.ops.export_scene.gltf(filepath=str(f),export_format='GLB',use_selection=True,export_image_format='JPEG',export_jpeg_quality=87,export_extras=True,export_vertex_color='ACTIVE',export_all_vertex_colors=False)
def load_glb(f):
 prior=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(f))
 obs=[o for o in bpy.data.objects if o not in prior and o.type=='MESH'];assert len(obs)==1
 return obs[0]
def inspect(b,o,id):
 bpy.context.view_layer.update(); inv=o.matrix_world.inverted()
 def cast(origin,direction):
  d=(inv.to_3x3()@Vector(direction)).normalized()
  ok,h,n,f=o.ray_cast(inv@Vector(origin),d,distance=3.0)
  assert ok,(id,tuple(origin))
  p=o.matrix_world@h
  return p,o.data.materials[o.data.polygons[f].material_index].name
 doors=[]
 for d in getattr(b,'sven_doors',[]):
  # Several heights across the leaf, plus a ray through the middle of the lintel.
  # Mechanical target: front leaf less than 45 mm ahead of the log centre,
  # i.e. clearly inside the outer log perimeter, and no missing top face.
  x,y,z=d['x'],d['face_y'],d['mid_z']
  hits=[]
  for off in (-.25,0,.25):
   for dz in (-.34,.05,.33):
    p,mt=cast((x+d['clear']*off,y-.33,z+dz*d['height']),(0,1,0))
    hits.append(y-p.y)
  lintel,mt=cast((x,y-.33,z+d['height']/2-d['head']*.42),(0,1,0))
  assert .003<min(hits) and max(hits)<.076 and abs(y-lintel.y)<.090,(id,hits,lintel)
  doors.append({'recorded':True,'leaf_face_projection_from_log_center_m':[round(min(hits),4),round(max(hits),4)],'lintel_continuity':True})
 roofs=[]
 for q in getattr(b,'sven_roofs',[]):
  mats=[]
  for side in (-1,1):
   p,label=cast((side*q['width']*.61,-q['depth']*.17,q['eave']+q['rise']+1),(0,0,-1))
   mats.append(label)
  assert len(set(mats))==1 and re.sub(r'\.\d{3}$', '', mats[0])==q['material'],(id,mats)
  roofs.append({'same_surface_both_slopes':True,'material':mats[0]})
 return {'doors':doors,'gable_roofs':roofs}
records=[];models=[]
for i,(id,slug,name,role,fn) in enumerate(plans):
 m.rng=random.Random(86941+i*173)
 b=m.Builder();fn(b);o=b.obj(id+' | '+name)
 o['sven_id']=id;o['role']=role;o['ground_z_m']=grade
 p=out/(id+'-'+slug+'.glb');export(o,p);bpy.data.objects.remove(o,do_unlink=True)
 src=p.read_bytes();magic,v,total,jl,typ=struct.unpack_from('<4sIII4s',src)
 assert (magic,v,total,typ)==(b'glTF',2,len(src),b'JSON')
 blob=json.loads(src[20:20+jl]);assert len(blob['meshes'])==1 and all('bufferView' in im for im in blob['images']) and not blob.get('extensionsRequired')
 o=load_glb(p);o.data.calc_loop_triangles()
 n=len(o.data.loop_triangles);bad=sum(t.area<1e-10 for t in o.data.loop_triangles)
 assert n<12000 and total<8_000_000 and not bad,(id,n,total,bad)
 assert all(math.isfinite(x) for v in o.data.vertices for x in v.co)
 records.append(dict(id=id,name=name,role=role,source='new',file=p.name,triangles=n,bytes=total,images=len(blob['images']),bbox=[round(d,4) for d in o.dimensions],grade_m=grade,bounds_min_z_m=round(min(c.z for c in world_bounds(o)),6),reimport=True,joint_probes=inspect(b,o,id),sha256=hashlib.sha256(src).hexdigest()))
 models.append(o)
(out/'manifest.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('BUILD_QA',[(d['id'],d['triangles']) for d in records],flush=True)
if os.getenv('SVEN_BUILDINGS_QA_ONLY'):sys.exit(0)
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=int(os.getenv('SVEN_SAMPLES','28'));sc.cycles.use_denoising=False
sc.world.color=(.235,.237,.25);sc.view_settings.view_transform='AgX'
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.render.resolution_percentage=100
# Review yard is separate and never exported. The ground plane levels immediately
# beneath the structure to expose true supports rather than masking gaps with grass.
yard(m,grade,-.68,[(0,0,3.05,3.60)])
m.light('Warm daylight',(-4,-5,8),1630,5.3,(1,.87,.72))
m.light('Sky',(6,-1,7),1110,7,(.75,.86,1))
m.light('Weathered rim',(-2,6,5),1030,5,(1,.90,.78))
m.light('Door fill',(4,-5,3),290,6,(1,.92,.83))
bpy.ops.object.camera_add();cam=bpy.context.object;sc.camera=cam;cam.data.type='ORTHO'
def view(file,target,vec,scale,w,h):
 t=Vector(target);cam.location=t+Vector(vec);cam.rotation_euler=(t-cam.location).to_track_quat('-Z','Y').to_euler()
 cam.data.ortho_scale=scale
 sc.render.resolution_x=w;sc.render.resolution_y=h;sc.render.filepath=str(out/(file+'.png'));bpy.ops.render.render(write_still=True)
for o in models:o.location=(45,45,0)
for i,o in enumerate(models):
 if os.getenv('SVEN_ONLY_BUILDING') and plans[i][0]!=os.getenv('SVEN_ONLY_BUILDING'):continue
 o.location=(0,0,0);bpy.context.view_layer.update();bounds=world_bounds(o)
 mid=sum(bounds,Vector())/8;dims=o.dimensions;mid.z=max(.27,mid.z*.89)
 size=max(4.1,dims.x*.84+dims.y*.45+dims.z*.46,max(dims)*.98+.6)
 if plans[i][0]=='D08':size*=1.05
 view('game-'+plans[i][0],mid,(7.6,-9.5,7.9),size,660,598)
 view('back-'+plans[i][0],mid,(-7.1,9.25,7.1),size*.98,520,478)
 # Low exterior view targeted at the approach, to expose seams hidden from above.
 view('entry-'+plans[i][0],(mid.x,mid.y-.36,max(.49,mid.z*.72)),(3.0,-9.0,3.8),size*.92,580,518)
 o.location=(45,45,0)

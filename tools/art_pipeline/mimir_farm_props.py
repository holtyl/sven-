"""First small farm-prop batch. No changes to live asset bindings."""
import bpy, bmesh, math, sys, json, struct, random, os, hashlib
from pathlib import Path
from mathutils import Vector
from math import sin,cos,pi
base=Path(__file__).resolve().parents[2];sys.path.insert(0,str(Path(__file__).resolve().parent))
import mimir_level1 as m
from mimir_farm_materials import make
from mimir_rune_trim import atlas
out=Path(os.getenv("SVEN_PROPS_OUT",base/'assets/art-library/staging/sven-props/mimir-farm-01'));out.mkdir(parents=True,exist_ok=True)
V7=base/'assets/art-library/staging/batch50-v7'
m.mats[0]=m.textured('Pine | worn farm boards','wood',(.315,.195,.112))
m.mats[1]=m.textured('Oak | aged dark grain','wood',(.254,.151,.086))
clay,leather,wicker,linen,bronze,soap=range(len(m.mats),len(m.mats)+6)
m.mats.extend([make('Clay | fired ochre, incised shoulder','clay',(.47,.242,.125),21),make('Hide | oiled, saddle-stitched','leather',(.292,.137,.063),310,.79),make('Willow | crossed fibres','wicker',(.421,.286,.131),187),make('Linen | handloom','linen',(.448,.413,.313),23),make('Bronze | aged edges','bronze',(.44,.286,.115),73,.67,.56),make('Soapstone | grey veins','soapstone',(.245,.265,.234),104,.88)])
m.mats[5]=m.flat('Iron | smithed dark',(.069,.066,.056))
trim,trimUV=atlas(m.mats[1],header_word="salt");trim.name="Oak | salt mark";mark=len(m.mats);m.mats.append(trim)
wax=len(m.mats);m.mats.append(make("Wax | muted raw beeswax","wax",(.598,.489,.285),620,.93))
plain_clay=len(m.mats);m.mats.append(make('Clay | grey hearth slip','soapstone',(.281,.178,.114),630))
def cyl(b,x,y,profile,mi,shade=1,n=20,seed=1):
 r=random.Random(seed);st=[r.uniform(.971,1.028) for _ in range(n)]
 rows=[]
 minz=min(z for rad,z in profile);maxz=max(z for rad,z in profile)
 for idx,(rad,z) in enumerate(profile):
  rad=max(.0015,rad)
  rows.append([(x+rad*st[j]*cos(j*2*pi/n),y+rad*st[j]*sin(j*2*pi/n),z+.003*sin(j*4*pi/n)*min(1,rad/.065)) for j in range(n)])
 for k in range(len(rows)-1):
  a,b0=rows[k:k+2];u=(profile[k][1]-minz)/(maxz-minz);v=(profile[k+1][1]-minz)/(maxz-minz)
  if abs(v-u)<.015:v=u+.015
  for j in range(n):
   j2=(j+1)%n
   b.q([a[j],a[j2],b0[j2],b0[j]],mi,shade*(.94+.06*st[j]),[(j/n,u),((j+1)/n,u),((j+1)/n,v),(j/n,v)])
def ball(b,x,y,z,rad,mi,shade=1,n=10):
 cyl(b,x,y,[(.001,z-rad),(.71*rad,z-.68*rad),(rad,z),(.71*rad,z+.68*rad),(.001,z+rad)],mi,shade,n)
def tube(b,pts,rs,mi,shade=1,ns=7):
 ends=[]
 for k,p in enumerate(pts):
  p=Vector(p);v=(Vector(pts[min(len(pts)-1,k+1)])-Vector(pts[max(0,k-1)])).normalized()
  axis=v.cross(Vector((0,1,0)))
  if axis.length<.05:axis=v.cross(Vector((1,0,0)))
  axis.normalize();sc=v.cross(axis).normalized()
  ends.append([tuple(p+rs[k]*(cos(t*2*pi/ns)*axis+sin(t*2*pi/ns)*sc)) for t in range(ns)])
 for k,(a,z) in enumerate(zip(ends,ends[1:])):
  for j in range(ns):
   j2=(j+1)%ns;b.q([a[j],a[j2],z[j2],z[j]],mi,shade,[(k/(len(pts)-1),j/ns),(k/(len(pts)-1),(j+1)/ns),((k+1)/(len(pts)-1),(j+1)/ns),((k+1)/(len(pts)-1),j/ns)])
 for ii in (0,-1):
  order=list(range(ns));order=order if ii<0 else order[::-1]
  b.add([ends[ii][j] for j in order],list(range(ns)),mi,shade,[(.5+.4*cos(j*2*pi/ns),.5+.4*sin(j*2*pi/ns)) for j in order])
def pin(b,x,y,z,h=.012,mi=bronze):
 b.prism((x,y,z),(.022,.016,h),mi,.92,taper=.18)
def flatgrip(b,at,width,drop):
 x,y,z=at
 pts=[(x-width*.5,y,z),(x-width*.44,y-.039,z-drop*.57),(x-width*.23,y-.055,z-drop),(x+width*.23,y-.055,z-drop),(x+width*.44,y-.039,z-drop*.57),(x+width*.5,y,z)]
 # Rounded strap, not a painted handle.
 tube(b,pts,[.021,.023,.026,.026,.023,.021],leather,.91,7)
 for s in (-1,1):pin(b,x+s*width*.5,y-.014,z,.021)
def planks(b,w,d,z,thick,rows,shade=.91,axis=0):
 for j in range(rows):
  yy=(j-(rows-1)/2)*d/rows
  if axis==0:b.prism((0,yy,z),(w,d/rows-.003,thick),0,shade+.055*sin(j*2.1),grain=0,taper=.03)
  else:b.prism((yy,0,z),(d/rows-.003,w,thick),0,shade+.055*sin(j*2.1),grain=1,taper=.03)
def chest(b):
 w,d=.68,.40
 for x in (-.302,.302):
  for y in (-.168,.168):b.prism((x,y,.069),(.075,.077,.138),1,.84,taper=.09)
 for j in range(4):
  z=.105+j*.065
  for y in (-.19,.19):b.prism((0,y,z),(w,.042,.063),0,.81+j*.035,grain=0)
  for x in (-.321,.321):b.prism((x,0,z),(.042,.35,.063),0,.83+j*.035,grain=1)
 planks(b,.72,.444,.365,.064,3,.92)
 for x in (-.235,.235):
  b.prism((x,0,.401),(.051,.428,.017),1,.80,grain=1)
  for y in (-.159,.159):pin(b,x,y,.412)
  b.prism((x,.21,.341),(.046,.019,.073),5,.83)
 b.prism((0,-.219,.282),(.105,.040,.064),bronze,.84,taper=.17)
 flatgrip(b,(0,-.231,.270),.191,.055)
def cupboard(b):
 for x in (-.215,.215):
  for y in (-.15,.15):
   b.prism((x,y,.305),(.075,.082,.610),1,.89,taper=-.055)
 for x in (-.238,.238):
  for j in range(3):b.prism((x,0,.248+.119*j),(.039,.317,.114),0,.82+.047*j,grain=1)
 for yy in (-.162,.153):
  for j in range(3):b.prism((0,yy,.251+.118*j),(.399,.036,.116),1,.80+.05*j,grain=0)
 planks(b,.55,.433,.619,.049,3,.93)
 planks(b,.459,.335,.145,.036,3,.85)
 for j in range(3):b.prism(((j-1)*.127,-.19,.365),(.123,.034,.363),0,.89+.05*j,grain=2)
 for z in (.211,.516):b.prism((0,-.208,z),(.404,.041,.043),1,.94,grain=0)
 # Geometric carved braid on its face. Long segments give real relief at grazing angles.
 for i in range(10):
  a=-.15+i*.03
  b.stick((a,-.229,.516),(a+.024,-.229,.505 if i%2 else .527),.0037,.0037,6,.85,4)
 for z in (.23,.50):b.prism((-.177,-.233,z),(.067,.015,.032),5,.88)
 flatgrip(b,(.092,-.219,.394),.124,.035)
def hamper(b):
 p=[(0,.025),(.194,.025),(.221,.085),(.245,.205),(.254,.326),(.251,.352),(.233,.352),(.226,.321),(.205,.194),(.172,.071),(0,.062)]
 cyl(b,0,0,p,wicker,.91,24)
 cyl(b,0,0,[(.226,.336),(.257,.340),(.260,.360),(.24,.376),(.197,.391),(.146,.402),(0,.409)],wicker,.95,24,13)
 for z,r in ((.073,.215),(.331,.248),(.369,.252)):
  cyl(b,0,0,[(r-.008,z-.013),(r+.008,z-.008),(r+.009,z+.006),(r-.007,z+.011)],1,.8,24)
 tube(b,[(-.071,0,.404),(-.059,0,.433),(-.032,0,.457),(.032,0,.457),(.059,0,.433),(.071,0,.404)],[.016,.018,.02,.02,.018,.016],leather,.87,7)
def basin(b):
 cyl(b,0,0,[(0,.024),(.179,.024),(.185,.048),(.216,.087),(.252,.155),(.252,.168),(.229,.184),(.217,.170),(.193,.108),(.158,.061),(0,.058)],soap,.9,30)
 for s in (-1,1):
  b.prism((s*.227,0,.146),(.086,.091,.049),soap,.91,taper=.18)
def saltbox(b):
 w=.303;d=.232
 for j in range(3):
  z=.055+j*.058
  for y in (-.10,.10):
   f=len(b.p)
   b.prism((0,y,z),(w,.039,.057),1,.83+j*.048,grain=0)
   if j==1 and y<0:
    u,v,U,V=trimUV['header']
    b.p[f+2]=(mark,.92,[(u,v),(U,v),(U,V),(u,V)])
  for x in (-.137,.137):b.prism((x,0,z),(.041,.17,.057),0,.84+j*.043,grain=1)
 planks(b,.316,.24,.214,.041,3,.92)
 b.prism((0,0,.254),(.139,.045,.043),1,.83,grain=0,taper=.22)
 for x in (-.105,.105):pin(b,x,-.086,.24)
def keeper(b):
 cyl(b,0,0,[(0,.012),(.121,.012),(.140,.034),(.128,.047),(.073,.069),(.048,.137),(.064,.159),(.073,.184),(.064,.192),(.047,.181),(.041,.152),(0,.148)],bronze,.9,22)
 cyl(b,0,0,[(0,.151),(.033,.151),(.034,.208),(.032,.266),(.029,.306),(.018,.316),(0,.316)],wax,1,14,8)
 b.stick((0,0,.314),(.007,.003,.334),.0031,.0028,5,.94,5)
 tube(b,[(-.086,0,.051),(-.136,0,.083),(-.159,0,.124),(-.135,0,.16),(-.091,0,.164),(-.068,0,.137)],[.013]*6,bronze,.88,6)
def grainmeasure(b):
 cyl(b,0,0,[(0,.019),(.128,.019),(.149,.046),(.165,.140),(.165,.157),(.148,.163),(.139,.145),(.116,.056),(0,.049)],0,.96,22)
 for i in range(11):
  a=2*pi*i/11
  b.stick((.143*cos(a),.143*sin(a),.037),(.160*cos(a),.160*sin(a),.147),.004,.004,1,.76,5)
 for z,r in ((.055,.153),(.134,.164)):
  cyl(b,0,0,[(r-.005,z-.011),(r+.004,z-.01),(r+.006,z+.007),(r-.004,z+.009)],5,.90,22)
 b.prism((0,-.218,.119),(.077,.123,.042),1,.91,grain=1,taper=.13)
def crock(b):
 cyl(b,0,0,[(0,.018),(.122,.018),(.155,.054),(.177,.112),(.181,.192),(.165,.264),(.145,.297),(.148,.311),(.137,.321),(.125,.317),(.125,.289),(.149,.215),(.152,.130),(.120,.067),(0,.067)],plain_clay,.89,26)
 cyl(b,0,0,[(.125,.286),(.151,.282),(.156,.289),(.151,.306),(.132,.314),(.121,.307)],clay,.92,26)
 for s in (-1,1):
  pts=[(s*.163,0,.243),(s*.189,0,.238),(s*.209,0,.205),(s*.197,0,.160),(s*.175,0,.147)]
  tube(b,pts,[.015,.019,.020,.017,.014],plain_clay,.94,7)
def rework(id):
 p=V7/({'jug':'24_jug','bench':'07_bench'}[id]+'.glb')
 assert p.is_file(),p
 old=set(bpy.data.objects)
 bpy.ops.import_scene.gltf(filepath=str(p))
 raw=[o for o in bpy.data.objects if o not in old and o.type=='MESH']
 assert raw
 bpy.ops.object.select_all(action='DESELECT')
 for o in raw:o.select_set(True)
 bpy.context.view_layer.objects.active=raw[0]
 if len(raw)>1:bpy.ops.object.join()
 o=bpy.context.object;bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
 if id=='jug':
  # Audit found visible crevices between short original handle segments.
  # Weld for component classification, keep the lathed body and rebuild a continuous handle.
  q=bmesh.new();q.from_mesh(o.data);bmesh.ops.remove_doubles(q,verts=list(q.verts),dist=1e-5)
  live=set(q.verts);components=[]
  while live:
   seed=live.pop();stack=[seed];part=[seed]
   while stack:
    v=stack.pop()
    for e in v.link_edges:
     r=e.other_vert(v)
     if r in live:live.remove(r);stack.append(r);part.append(r)
   components.append(part)
  assert len(components)==2
  handle=max(components,key=lambda part:min(v.co.x for v in part))
  bmesh.ops.delete(q,geom=handle,context='VERTS')
  q.to_mesh(o.data);q.free()
 coords=[v.co for v in o.data.vertices];lo=[min(v[i] for v in coords) for i in range(3)];hi=[max(v[i] for v in coords) for i in range(3)]
 for v in coords:
  v.x-=(lo[0]+hi[0])*.5;v.y-=(lo[1]+hi[1])*.5;v.z-=lo[2]
 for j,slot in enumerate(o.material_slots):
  slot.material=m.mats[clay if id=='jug' else (1 if 'dark' in slot.name.lower() else 0)]
 if not o.data.color_attributes.active_color:
  c=o.data.color_attributes.new(name='Patina',type='BYTE_COLOR',domain='CORNER')
  for d in c.data:d.color=(.91,.91,.91,1)
  o.data.color_attributes.active_color=c
 else:o.data.color_attributes.active_color.name='Patina'
 bm=bmesh.new();bm.from_mesh(o.data)
 remove=[f for f in bm.faces if f.calc_area()<1e-10]
 bmesh.ops.delete(bm,geom=remove,context='FACES')
 bm.to_mesh(o.data);bm.free();o.data.update();o['v7_removed_degenerate_faces']=len(remove)
 if id=='jug':
  b=m.Builder()
  tube(b,[(.142,0,.614),(.188,0,.618),(.233,0,.579),(.262,0,.517),(.274,0,.446),(.262,0,.377),(.232,0,.310),(.197,0,.280)],[.023,.027,.028,.028,.029,.027,.026,.024],plain_clay,.99,10)
  knob=b.obj('Continuous clay handle')
  bpy.ops.object.select_all(action='DESELECT');o.select_set(True);knob.select_set(True);bpy.context.view_layer.objects.active=o
  bpy.ops.object.join()
 return o
plans=[
 ('A01','jug','Кувшин',None,'V7:24_jug','глина с узором, заново вылепленная ручка'),
 ('A02','bench','Скамья',None,'V7:07_bench','сосна сиденья и тёмный дуб опор'),
 ('A03','storage-chest','Сундук с ременной ручкой',chest,'replacement:V7:02_chest','потёртые доски, клёпки, кожа'),
 ('A04','farm-cupboard','Приставная тумба',cupboard,'new','дуб, резьба, кожаная ручка'),
 ('A05','lidded-hamper','Корзина с крышкой',hamper,'new','плетёная лоза и кожаный захват'),
 ('A06','wash-basin','Каменный таз',basin,'new','мягкий серый камень, чаша и два ушка'),
 ('A07','salt-box','Ящичек для соли',saltbox,'new','дуб, деревянная ручка и резьба'),
 ('A08','candlestick','Подсвечник',keeper,'new','тёмная бронза с патиной и неполированный воск'),
 ('A09','grain-measure','Мерка для зерна',grainmeasure,'new','дерево и два железных обруча'),
 ('A10','hearth-crock','Горшок для очага',crock,'replacement:V7:23_clay_pot','копчёная глина, открытое горло и два ушка'),
]
def export(o,f):
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
 bpy.ops.export_scene.gltf(filepath=str(f),export_format='GLB',use_selection=True,export_image_format='JPEG',export_jpeg_quality=88,export_extras=True,export_vertex_color='ACTIVE',export_all_vertex_colors=False)
def test_import(f):
 before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(f))
 objs=[q for q in bpy.data.objects if q not in before and q.type=='MESH'];assert len(objs)==1
 return objs[0]
if __name__ == "__main__":
 models=[];record=[]
 for n,(k,slug,title,fn,src,use) in enumerate(plans):
  m.rng=random.Random(211+n*47)
  if fn:
   b=m.Builder();fn(b);o=b.obj(title)
   ground=min(v.co.z for v in o.data.vertices)
   for v in o.data.vertices:v.co.z-=ground
  else:o=rework(slug)
  o.name=k+' '+title;o['sven_id']=k;o['source']=src
  f=out/(k+'-'+slug+'.glb')
  export(o,f);bpy.data.objects.remove(o,do_unlink=True)
  raw=f.read_bytes();magic,ver,size,jl,tag=struct.unpack_from('<4sIII4s',raw);assert (magic,ver,size,tag)==(b'glTF',2,len(raw),b'JSON')
  g=json.loads(raw[20:20+jl]);assert len(g['meshes'])==1 and all('bufferView' in x for x in g.get('images',[]))
  o=test_import(f);o.data.calc_loop_triangles();tt=len(o.data.loop_triangles)
  assert tt<=1500 and len(raw)<2_500_000 and all(all(math.isfinite(v) for v in p.co) for p in o.data.vertices),(k,tt,len(raw))
  # The final GLB may not contain zero-area triangles.
  deg=sum(t.area < 1e-10 for t in o.data.loop_triangles)
  assert not deg,(k,deg)
  record.append(dict(id=k,name=title,source=src,style=use,file=f.name,triangles=tt,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),images=len(g.get('images',[])),bbox=[round(x,3) for x in o.dimensions],origin_ground=round(min(v.co.z for v in o.data.vertices),5),v7_removed_degenerate_faces=o.get('v7_removed_degenerate_faces',0),reimport=True))
  models.append(o)
 (out/'manifest.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
 print('FARM_QA',json.dumps(record,ensure_ascii=False),flush=True)
 if os.getenv('SVEN_PROPS_QA_ONLY'):sys.exit(0)
 from mimir_grounded_yard import yard
 sc=bpy.context.scene
 sc.render.engine='CYCLES';sc.cycles.samples=int(os.getenv('SVEN_SAMPLES','24'));sc.cycles.use_denoising=False
 sc.world.color=(.255,.255,.27);sc.view_settings.view_transform='AgX'
 sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.render.resolution_percentage=100

 m.light('Key',(-4,-7,9),2040,6,(1,.87,.74));m.light('Sky fill',(5,-3,7),1340,8,(.78,.87,1));m.light('Rim',(0,6,6),1150,5,(1,.88,.75))
 bpy.ops.object.camera_add();cam=bpy.context.object;sc.camera=cam;cam.data.type='ORTHO'
 def view(name,target,offset,scale,w,h):
  t=Vector(target);cam.location=t+Vector(offset);cam.rotation_euler=(t-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale
  sc.render.resolution_x=w;sc.render.resolution_y=h;sc.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True)
 # All ten assets share camera distance, yard, lighting and scale.
 poses={0:(2.22,-1.74),1:(2.05,.51),2:(2.68,1.14),3:(-.22,-2.78),4:(1.30,-2.91),5:(2.76,-1.92),6:(.68,-2.97),7:(-.24,-2.82),8:(1.92,-2.70),9:(2.71,1.86)}
 review_positions=[((n%5-2)*1.29,(n//5-.5)*1.37) for n in range(10)]
 reserve=[(x,y,.36,.36) for x,y in review_positions]+[(x,y,.36,.36) for x,y in poses.values()]+[(0,0,.73,.45)]
 yard(m,-.018,-.68,reserve)
 for pose,o in zip(review_positions,models):o.location=(*pose,-.020)
 view('collection',(0,0,.25),(0,-6.2,7.0),6.8,1250,680)
 view('rear',(0,0,.23),(0,6.2,6.3),6.8,1050,590)
 for o in models:o.location=(20,20,0)
 for i,o in enumerate(models):
  o.location=(0,0,-.020);largest=max(o.dimensions)
  view('detail-'+plans[i][0],(0,0,o.dimensions.z*.42),(2,-4,2.65),max(.50,largest*1.42),480,430)
  o.location=(20,20,0)
 # Visual proof in a small yard, with the approved-shaped house and only round-tripped GLBs.
 house=test_import(base/'assets/art-library/staging/sven-house/mimir-rune-entry/mimir_log_rune_entry.glb');house.location=(0,0,-.095)
 for i,o in enumerate(models):
  x,y=poses[i]
  o.location=(x,y,.618 if i==7 else -.020)
  o.rotation_mode='XYZ';o.rotation_euler.z=pi/2 if i==1 else random.Random(38+i).uniform(-.18,.18)
 view('yard-proof',(0.30,-.24,1.08),(8.0,-10.0,8.35),7.96,1050,1170)

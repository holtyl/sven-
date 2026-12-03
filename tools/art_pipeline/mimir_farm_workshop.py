"""Farm workshop: dairy, woven work and beekeeping. Twelve distinct roles."""
import sys,os,math,random,json,hashlib,struct
from pathlib import Path
from math import pi,sin,cos
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
import mimir_farm_props as f
m=f.m
from mimir_farm_materials import make
base=Path(__file__).resolve().parents[2]
out=Path(os.getenv('SVEN_PROPS_OUT',base/'assets/art-library/staging/sven-props/mimir-farm-02'));out.mkdir(parents=True,exist_ok=True)
nm=len(m.mats);m.mats.append(make('Wool | untreated sheep fleece','linen',(.506,.463,.350),818))
def p(b,x,y,z,w,d,h,i=0,s=.9):b.prism((x,y,z),(w,d,h),i,s,taper=.025)
def line(b,a,z,r=.018,i=1,n=6):b.stick(a,z,r,r*.91,i,.88,n)
def panel(b,ps,i=1,s=.9,rev=False):b.q(ps,i,s,[(0,0),(1,0),(1,1),(0,1)],rev)
def churn(b):
 f.cyl(b,0,0,[(0,.018),(.164,.018),(.178,.062),(.166,.67),(.164,.691),(.146,.685),(.141,.123),(0,.08)],0,.96,25)
 for k,z in enumerate((.112,.494,.641)):
  r=.181-k*.005;f.cyl(b,0,0,[(r-.009,z-.013),(r,z-.009),(r+.004,z+.01),(r-.009,z+.014)],5,.88,24)
 f.cyl(b,0,0,[(.013,.677),(.166,.677),(.17,.693),(.158,.714),(.019,.713),(.013,.70)],1,.91,24)
 line(b,(0,0,.64),(0,0,1.035),.02,0,10)
 line(b,(-.08,0,1.035),(.08,0,1.035),.022,1,9)
 for j in range(15):
  a=2*pi*j/15;line(b,(.176*cos(a),.176*sin(a),.062),(.163*cos(a),.163*sin(a),.652),.0028,1,4)
def press(b):
 for x in (-.36,.33):
  for y in (-.193,.193):
   p(b,x,y,.095,.08,.078,.19,1)
 p(b,0,0,.206,.82,.44,.075,1)
 for x in (-.365,.334):p(b,x,0,.36,.075,.112,.34,1)
 p(b,-.114,0,.354,.257,.245,.036,0)
 f.cyl(b,-.125,0,[(.103,.237),(.12,.242),(.121,.315),(.115,.329),(.098,.327),(.093,.248)],f.wicker,.87,18)
 line(b,(-.116,0,.354),(-.116,0,.535),.033,1)
 a,z=(-.40,0,.546),(.582,0,.63)
 line(b,a,z,.04,0,8)
 p(b,-.366,0,.471,.096,.116,.119,1)
 line(b,(-.365,-.08,.505),(-.365,.08,.505),.014,5)
 line(b,(.53,0,.624),(.53,0,.335),.012,f.linen)
 b.rock((.53,0,.267),(.178,.146,.175),3,.91)
def sieve(b):
 f.cyl(b,0,0,[(.14,.038),(.15,.040),(.188,.121),(.194,.14),(.178,.151),(.172,.129),(.134,.052)],0,.96,25)
 for j in range(-6,7):
  y=j*.022; l=math.sqrt(.135**2-y*y)
  line(b,(-l,y,.052),(l,y,.052),.0045,f.wicker,5)
 for j in range(-6,7):
  x=j*.022;l=math.sqrt(.135**2-x*x)
  line(b,(x,-l,.057),(x,l,.057),.0045,f.wicker,5)
 p(b,0,-.228,.109,.074,.176,.033,1)
def drain(b):
 for x in (-.205,.205):
  p(b,x,0,.032,.053,.384,.064,1)
 for i in range(11):
  x=(i-5)*.043
  p(b,x,0,.077,.028,.427,.026,0,.89+.065*sin(i*1.6))
 for y in (-.177,.177):p(b,0,y,.101,.506,.049,.023,1)
 for x in (-.205,.205):
  for y in (-.178,.178):f.pin(b,x,y,.114,.01,5)
def mold(b):
 p(b,0,0,.037,.29,.208,.074,1)
 for x in (-.114,.114):p(b,x,0,.081,.056,.206,.068,0)
 for y in (-.080,.080):p(b,0,y,.081,.174,.043,.069,0)
 panel(b,[(-.082,-.060,.075),(.082,-.060,.075),(.082,.060,.075),(-.082,.060,.075)],1,.80)
 for j in range(7):
  y=(j-3)*.014;r=.041*(1-.07*abs(j))
  line(b,(-r,y,.076),(r,y,.076),.0023,6,4)
 p(b,0,-.139,.066,.083,.09,.034,1)
def skep(b):
 f.cyl(b,0,0,[(0,.024),(.228,.024),(.248,.047),(.243,.08),(.234,.20),(.204,.342),(.166,.424),(.109,.480),(.048,.503),(0,.513)],f.wicker,1,24)
 # Strongly spaced spiral-binding relief made of reduced curved bands.
 for k,z in enumerate((.042,.10,.16,.22,.28,.34,.40,.45,.488)):
  r=(.245,.241,.237,.230,.218,.206,.18,.142,.085)[k]
  f.cyl(b,0,0,[(r-.005,z-.010),(r+.006,z-.003),(r+.005,z+.008),(r-.007,z+.011)],f.wicker,.77+.1*sin(k*1.3),15)
 p(b,0,-.231,.074,.10,.016,.065,1,.75)
 p(b,0,-.274,.051,.121,.115,.025,0)
 # Painted-on cavity would be unclear; collar has a recessed dark face and real projecting landing.
 p(b,0,-.244,.081,.069,.010,.041,5,.59)
def spindle(b):
 line(b,(0,0,.01),(0,0,.372),.012,0,9)
 f.cyl(b,0,0,[(.011,.076),(.069,.074),(.076,.086),(.065,.105),(.012,.108)],f.soap,.93,18)
 f.cyl(b,0,0,[(.014,.11),(.039,.128),(.045,.169),(.040,.203),(.024,.222),(.014,.236)],nm,.91,16)
 line(b,(0,0,.37),(.008,.002,.383),.004,5)
def distaff(b):
 p(b,0,0,.033,.34,.34,.066,1)
 for j in range(4):
  a=j*pi/2
  line(b,(0,0,.11),(.173*cos(a),.173*sin(a),.043),.024,1)
 line(b,(0,0,.064),(0,0,.84),.022,0,8)
 for j in range(6):
  a=j*pi/3
  path=[(0,0,.46),(.065*cos(a),.065*sin(a),.59),(.08*cos(a),.08*sin(a),.72),(0,0,.809)]
  f.tube(b,path,[.010,.011,.01,.008],0,.84,6)
 f.cyl(b,0,0,[(.032,.54),(.108,.585),(.113,.678),(.081,.745),(.039,.767)],nm,.96,18)
 for z,r in ((.585,.108),(.724,.094)):f.cyl(b,0,0,[(r-.005,z-.012),(r+.009,z-.011),(r+.009,z+.01),(r-.007,z+.012)],f.leather,.90,15)
def loom(b):
 # Uprights lean back into broad feet; lower and upper beams carry tension.
 for x in (-.47,.47):
  p(b,x,0,.071,.112,.452,.143,1)
  line(b,(x,-.03,.12),(x,.10,1.42),.054,1,8)
  line(b,(x,-.20,.105),(x,.032,.627),.037,0,7)
 line(b,(-.52,.088,1.34),(.52,.088,1.34),.043,0,9)
 line(b,(-.49,.009,.53),(.49,.009,.53),.032,0,8)
 panel(b,[(-.363,.040,.91),(.363,.040,.91),(.363,.054,1.306),(-.363,.054,1.306)],f.linen,.94)
 panel(b,[(-.363,.055,.91),(.363,.055,.91),(.363,.069,1.306),(-.363,.069,1.306)],f.linen,.92,True)
 for j in range(13):
  x=(j-6)*.058
  line(b,(x,.061,.917),(x,.015,.604),.004,nm,5)
  b.rock((x,.015,.578),(.045,.038,.070),f.plain_clay,.94)
 for x in (-.47,.47):
  for z in (.53,1.34):b.prism((x,-.011 if z<1 else .077,z),(.023,.18,.023),5,.74,grain=1)
def comb(b):
 p(b,0,0,.041,.33,.157,.082,0)
 for y in (-.045,.006,.055):
  for j in range(8):
   x=(j-3.5)*.031
   line(b,(x,y,.076),(x+.004,y+.004,.167+.007*sin(j)),.0041,5,5)
 line(b,(0,-.073,.051),(0,-.254,.039),.023,1,8)
def needle_case(b):
 f.cyl(b,0,0,[(0,.016),(.032,.016),(.039,.033),(.038,.179),(.034,.194),(.025,.194),(.024,.04),(0,.026)],f.soap,.95,16)
 f.cyl(b,0,0,[(.026,.164),(.035,.171),(.036,.191),(.034,.215),(.028,.231),(0,.241)],0,.95,16)
 for z in (.056,.153):
  f.cyl(b,0,0,[(.036,z-.009),(.042,z-.006),(.042,z+.006),(.036,z+.010)],f.leather,.92,16)
 f.tube(b,[(.033,0,.202),(.061,0,.20),(.072,.013,.179),(.060,.023,.158),(.038,.020,.16)],[.005]*5,f.linen,.90,5)
def warp(b):
 # A keeper rod with spare perforated loom weights, not interchangeable stones.
 for x in (-.17,.17):
  p(b,x,0,.035,.060,.181,.07,1);p(b,x,.0,.113,.045,.047,.137,1)
 line(b,(-.203,0,.187),(.203,0,.187),.015,0,9)
 for i in range(5):
  x=(i-2)*.057
  for y,z in ((.017,.183),(-.015,.159)):
   line(b,(x,y,z),(x,y,.09),.004,f.linen)
  b.rock((x,0,.077),(.051,.072,.111),f.plain_clay,.87+.08*sin(i*2))
plans=[
 ('B01','plunge-churn','Маслобойка','dairy-churning',churn),
 ('B02','lever-cheese-press','Рычажный пресс','dairy-pressing',press),
 ('B03','curd-strainer','Сито для творога','dairy-straining',sieve),
 ('B04','cheese-draining-board','Решётка для сырной головки','dairy-draining',drain),
 ('B05','butter-mould','Форма для масла','dairy-moulding',mold),
 ('B06','straw-bee-skep','Соломенный улей','beekeeping-skep',skep),
 ('B07','drop-spindle','Ручное веретено','textile-spinning',spindle),
 ('B08','standing-distaff','Стоячая кудельница','textile-fibre-holding',distaff),
 ('B09','upright-loom','Вертикальный ткацкий станок','textile-weaving',loom),
 ('B10','wool-comb','Гребень для шерсти','textile-combing',comb),
 ('B11','needle-case','Игольник','textile-needle-storage',needle_case),
 ('B12','warp-weight-keeper','Подставка для ткацких грузиков','textile-weight-storage',warp),
]
objs=[];record=[]
for i,(id,slug,name,role,fn) in enumerate(plans):
 m.rng=random.Random(2077+i*157);b=m.Builder();fn(b);o=b.obj(name)
 ground=min(v.co.z for v in o.data.vertices)
 for v in o.data.vertices:v.co.z-=ground
 o.name=id+' '+name;o['sven_id']=id;o['role']=role
 loc=out/(id+'-'+slug+'.glb');f.export(o,loc);bpy.data.objects.remove(o,do_unlink=True)
 data=loc.read_bytes();magic,v,total,ln,typ=struct.unpack_from('<4sIII4s',data)
 g=json.loads(data[20:20+ln]);assert (magic,v,total,typ)==(b'glTF',2,len(data),b'JSON') and len(g['meshes'])==1
 assert not g.get('extensionsRequired') and all('bufferView' in im for im in g['images'])
 o=f.test_import(loc);o.data.calc_loop_triangles();tri=o.data.loop_triangles
 assert len(tri)<=1500 and total<2500000 and all(x.area>1e-10 for x in tri),(id,len(tri))
 assert all(all(math.isfinite(c) for c in vert.co) for vert in o.data.vertices)
 record.append(dict(id=id,name=name,role=role,source='new',file=loc.name,triangles=len(tri),bytes=total,images=len(g['images']),sha256=hashlib.sha256(data).hexdigest(),bbox=list(o.dimensions),reimport=True))
 objs.append(o)
(out/'manifest.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('NEW_PROPS_QA',[(z['id'],z['triangles']) for z in record],flush=True)
if os.getenv('SVEN_PROPS_QA_ONLY'):sys.exit(0)
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=int(os.getenv('SVEN_SAMPLES','22'));sc.cycles.use_denoising=False
sc.world.color=(.21,.216,.225);sc.view_settings.view_transform='AgX'
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.render.resolution_percentage=100
floor=m.Builder()
floor.q([(-18,-18,-.004),(18,-18,-.004),(18,18,-.004),(-18,18,-.004)],8,.72,[(0,0),(7,0),(7,7),(0,7)])
floor.obj('Level cloth-neutral testing ground')
m.light('Key',(-3,-6,7),1490,5,(1,.86,.72));m.light('Sky',(5,-2,6),1010,6,(.76,.86,1));m.light('Rim',(0,5,6),920,5,(1,.91,.76))
bpy.ops.object.camera_add();cam=bpy.context.object;sc.camera=cam;cam.data.type='ORTHO'
def view(n,t,delta,scale,x,y):
 t=Vector(t);cam.location=t+Vector(delta);cam.rotation_euler=(t-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale
 sc.render.resolution_x=x;sc.render.resolution_y=y;sc.render.filepath=str(out/(n+'.png'));bpy.ops.render.render(write_still=True)
def rest(o,id,x,y):
 o.location=(x,y,0)
 if id=='B07':
  o.rotation_mode='XYZ';o.rotation_euler=(0,pi/2,.31)
  bpy.context.view_layer.update()
  o.location.z=-min((o.matrix_world@v.co).z for v in o.data.vertices)
for o in objs:o.location=(60,60,0)
for i,o in enumerate(objs):
 rest(o,plans[i][0],0,0);bpy.context.view_layer.update()
 t=sum((o.matrix_world@Vector(c) for c in o.bound_box),Vector())/8;s=max(o.dimensions)*1.52
 view('front-'+plans[i][0],t,(2.3,-4.7,2.35),s,330,322)
 view('rear-'+plans[i][0],t,(-2.5,4.6,2.40),s,290,282)
 o.location=(60,60,0)
# All new roles at one scale in the approved camera style.
for i,o in enumerate(objs):rest(o,plans[i][0],(i%4-1.5)*1.28,(i//4-1)*1.24)
view('scale-check',(0,0,.25),(6.1,-8.3,8.40),6.95,1080,850)

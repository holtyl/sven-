"""Four starter cottages. Blender 4.3+, no network dependencies. SVEN_OUT overrides staging directory."""
import bpy, numpy as np, math, random, os, json, sys
from pathlib import Path
from mathutils import Vector
from math import sin,cos,pi,sqrt
out=Path(os.environ.get("SVEN_OUT",str(Path(__file__).resolve().parents[2]/"assets/art-library/staging/sven-house/mimir-level1")))
bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
bpy.context.preferences.filepaths.save_version=0
N=256
Y,X=np.mgrid[0:N,0:N]/N
gen=np.random.default_rng(117)
def cloud(w,h):
 a=gen.random((h,w));u=X*w;v=Y*h;i=u.astype(int);j=v.astype(int);s=u-i;t=v-j
 s=s*s*(3-2*s);t=t*t*(3-2*t)
 return (1-t)*((1-s)*a[j,i]+s*a[j,(i+1)%w])+t*((1-s)*a[(j+1)%h,i]+s*a[(j+1)%h,(i+1)%w])
def textured(name,key,col):
 m=bpy.data.materials.new(name);m.use_nodes=True
 p=m.node_tree.nodes.get("Principled BSDF");p.inputs["Roughness"].default_value=.94
 n=cloud(8,9);n2=cloud(22,25);n3=cloud(71,81)
 if key=="wood":
  # Grain extends along U. Warped flow, knots, checks and wet discoloration.
  phase=Y+.023*sinarr(X*12+Y*8)+.014*sinarr(X*36+Y*12)
  knots=np.zeros_like(X)
  for cx,cy in [(.17,.29),(.74,.65),(.48,.83)]:
   rr=np.sqrt(((X-cx)*.51)**2+((Y-cy)*1.55)**2)
   influence=np.exp(-rr*27)
   phase+=.034*sinarr(rr*78)*influence
   knots+=np.exp(-rr*61)*.36
  rid=.035*sinarr(phase*240)+.05*sinarr(phase*590)
  check=np.maximum(0,sinarr(phase*123+cloud(8,25)*1.8)-.972)
  a=.73+.23*cloud(6,25)+.14*n2+.093*n3+rid-knots-9*check
  height=np.clip(.50+.55*rid-1.7*check,0,1)
 elif key=="straw":
  u=X+.004*sinarr(Y*17+X*18)+.008*sinarr(Y*7+X*5)
  grain=cloud(202,3)*.64+cloud(76,5)*.23+cloud(38,4)*.18
  stalk=np.maximum(0,sinarr(u*1100+cloud(66,8)*2)-.55)
  a=.53+.56*grain+.12*n2+.07*n3+.25*stalk
  a*=.90+.19*cloud(12,8)
  height=.44+.26*grain+.18*stalk
 elif key=="stone":
  a=.73+.36*n+.16*n2+.19*n3
  height=.27+.21*n+.23*n2+.20*n3
 else:
  a=.71+.32*n+.24*n2+.19*n3;height=.41+.3*n2
 base=np.clip(np.asarray(col)[None,None,:]*a[:,:,None],0,1)
 def write(label,pixels,linear=False):
  im=bpy.data.images.new(name+label,N,N,alpha=False)
  if linear: im.colorspace_settings.name="Non-Color"
  im.pixels.foreach_set(np.concatenate((pixels,np.ones((N,N,1),np.float32)),axis=2).astype(np.float32).ravel())
  im.update();im.pack();return im
 tex=m.node_tree.nodes.new("ShaderNodeTexImage");tex.image=write(" color",base);m.node_tree.links.new(tex.outputs["Color"],p.inputs["Base Color"])
 if key in ("wood","straw","stone"):
  dy,dx=np.gradient(height); gain=2.25 if key!="stone" else 3.0
  nm=np.stack((-dx*gain,-dy*gain,np.ones_like(dx)),axis=-1)
  nm/=np.linalg.norm(nm,axis=-1,keepdims=True)
  node=m.node_tree.nodes.new("ShaderNodeTexImage");node.image=write(" micro normal",nm*.5+.5,True)
  normal=m.node_tree.nodes.new("ShaderNodeNormalMap");normal.inputs["Strength"].default_value=.55
  m.node_tree.links.new(node.outputs["Color"],normal.inputs["Color"]);m.node_tree.links.new(normal.outputs["Normal"],p.inputs["Normal"])
 c=m.node_tree.nodes.new("ShaderNodeVertexColor");c.layer_name="Patina"
 mix=m.node_tree.nodes.new("ShaderNodeMixRGB");mix.blend_type="MULTIPLY";mix.inputs[0].default_value=1
 m.node_tree.links.new(tex.outputs["Color"],mix.inputs[1]);m.node_tree.links.new(c.outputs["Color"],mix.inputs[2]);m.node_tree.links.new(mix.outputs[0],p.inputs["Base Color"])
 m.diffuse_color=(*col,1);return m
def sinarr(x):return np.sin(x)
wood=textured("Pine | weathered grain","wood",(.344,.207,.119))
oak=textured("Oak | dark frames","wood",(.226,.139,.083))
straw=textured("Rye | layered straw","straw",(.555,.385,.181))
stone=textured("Fieldstone | grey lichen","stone",(.308,.315,.284))
moss=textured("Muted moss","moss",(.18,.247,.071))
def flat(name,col):
 m=bpy.data.materials.new(name);m.diffuse_color=(*col,1);m.use_nodes=True
 p=m.node_tree.nodes.get("Principled BSDF");p.inputs["Base Color"].default_value=(*col,1);p.inputs["Roughness"].default_value=.92
 return m
iron=flat("Iron",(.068,.065,.054));rut=flat("Incised mark",(.074,.039,.020));ochre=flat("Worn warm wood at tool cut",(.54,.36,.20))
ground=textured("Preview floor | muted earth","moss",(.19,.23,.161));dirt=textured("Preview path","stone",(.225,.191,.134))
mats=[wood,oak,straw,stone,moss,iron,rut,ochre,ground,dirt]
class Builder:
 def __init__(self):
  self.v=[];self.f=[];self.p=[]
 def add(self,v,f,mi,shade=1,uv=None):
  first=len(self.v)
  self.v.extend(v);self.f.append(tuple(first+j for j in f))
  self.p.append((mi,shade,uv if uv else [(0,0),(1,0),(1,1),(0,1)][:len(f)]))
 def q(self,p,mi,shade=1,uv=None,reverse=False):
  self.add(p,[3,2,1,0] if reverse else [0,1,2,3],mi,shade,uv)
 def prism(self,p,d,i,shade=1,yaw=0,grain=None,taper=.0):
  x,y,z=p;w,l,h=d
  src=[(-.5,-.5,-.5),(.5,-.5,-.5),(.5,.5,-.5),(-.5,.5,-.5),(-.5,-.5,.5),(.5,-.5,.5),(.5,.5,.5),(-.5,.5,.5)]
  p=[(x+(a*w*(1-taper*c))*cos(yaw)-b*l*sin(yaw),y+(a*w*(1-taper*c))*sin(yaw)+b*l*cos(yaw),z+c*h) for a,b,c in src]
  longest=grain if grain is not None else max(range(3),key=lambda q:d[q])
  for f,a in [([0,3,2,1],2),([4,5,6,7],2),([0,1,5,4],1),([1,2,6,5],0),([2,3,7,6],1),([3,0,4,7],0)]:
   axes=[k for k in range(3) if k!=a]; u=longest if longest!=a else axes[0];v=next(k for k in axes if k!=u)
   span=.17 if i==0 or i==1 else .68
   uu=rng.uniform(0,.28);vv=rng.uniform(0,1-span)
   uv=[(uu+(src[k][u]+.5)*.72,vv+(src[k][v]+.5)*span) for k in f]
   self.q([p[k] for k in f],i,shade,uv)
 def stick(self,a,b,r0,r1,mi,shade=1,n=7):
  a,b=Vector(a),Vector(b); d=(b-a).normalized()
  u=d.cross(Vector((0,0,1)))
  if u.length<.01:u=d.cross(Vector((0,1,0)))
  u.normalize();v=d.cross(u).normalized()
  sides=[rng.uniform(.93,1.07) for j in range(n)]
  q=[]
  for p,r in ((a,r0),(b,r1)):
   q.append([tuple(p+r*sides[j]*(cos(2*pi*j/n)*u+sin(2*pi*j/n)*v)) for j in range(n)])
  xx=rng.random()*.27; yy=rng.random()
  for j in range(n):
   k=(j+1)%n; t=yy+j/n
   self.q([q[0][j],q[0][k],q[1][k],q[1][j]],mi,shade,( (xx,t),(xx,t+1/n),(xx+.71,t+1/n),(xx+.71,t)))
  for side in range(2):
   w=q[side];c=tuple(a if side==0 else b)
   for j in range(1,n-1):
    ids=[0,j+1,j] if side==0 else [0,j,j+1]
    self.add([w[k] for k in ids],[0,1,2],mi,min(1,shade*1.11),[(.5+.42*cos(2*pi*k/n),.5+.42*sin(2*pi*k/n)) for k in ids])
 def rock(self,p,d,mi=3,shade=1):
  x,y,z=p; w,l,h=d
  rings=[]
  phi=rng.uniform(.0,.8)
  for a,s in [(-.5,.68),(-.15,1),(.46,.77)]:
   rings.append([(x+cos(j*pi/3+phi)*w*.5*s*rng.uniform(.84,1.16),y+sin(j*pi/3+phi)*l*.5*s*rng.uniform(.84,1.16),z+a*h+rng.uniform(-.07,.07)*h) for j in range(6)])
  for k in range(2):
   for j in range(6):
    j2=(j+1)%6;u=rng.uniform(0,.55);v=rng.uniform(0,.55)
    self.q([rings[k][j],rings[k][j2],rings[k+1][j2],rings[k+1][j]],mi,shade*rng.uniform(.83,1),[(u,v),(u+.40,v),(u+.40,v+.42),(u,v+.42)])
  for r in (0,2):
   ids=list(range(6)) if r==2 else list(reversed(range(6)))
   self.add([rings[r][k] for k in ids],list(range(6)),mi,shade,[(.5+.38*cos(k*pi/3),.5+.38*sin(k*pi/3)) for k in ids])
 def obj(self,name,model=True):
  mesh=bpy.data.meshes.new(name);mesh.from_pydata(self.v,[],self.f);mesh.update()
  ob=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(ob)
  used=sorted({c[0] for c in self.p})
  for i in used:mesh.materials.append(mats[i])
  mesh.uv_layers.new(name="UVMap");mesh.color_attributes.new(name="Patina",type="BYTE_COLOR",domain="CORNER")
  uv=mesh.uv_layers["UVMap"];c=mesh.color_attributes["Patina"];mesh.color_attributes.active_color=c
  for f,(mi,s,uvs) in zip(mesh.polygons,self.p):
   f.material_index=used.index(mi)
   for j,k in enumerate(f.loop_indices):
    uv.data[k].uv=uvs[j];c.data[k].color=(s,s*.99,s*.97,1)
  if mesh.validate(verbose=False):raise RuntimeError("Invalid input geometry")
  return ob
runic=[
 [[(0,0),(0,1)],[(0,1),(1,.72),(0,.48)],[(0,.48),(1,0)]],
 [[(0,1),(0,0)],[(0,.12),(1,.54)],[(0,.46),(1,.86)]],
 [[(0,0),(0,1)],[(0,.4),(1,.82)],[(0,.4),(1,.12)]],
 [[(0,0),(.1,1),(.95,.62),(.1,.47)]],
 [[(0,0),(0,.98)],[(1,0),(1,.98)],[(0,.67),(1,.35)]],
 [[(.5,0),(.5,1)],[(0,.26),(.5,.63),(1,.26)]],
]
def rune_row(b,fx,y,z,count,scale=.09,rotation=0,vertical=False):
 # Incised look: dark recess plus a thin burnished edge. Motifs, not a readable inscription.
 c,s=cos(rotation),sin(rotation)
 def pos(x,dep,Z):return (fx+c*x-s*dep,y+s*x+c*dep,Z)
 for j in range(count):
  for path in runic[(j+count+(2 if vertical else 0))%len(runic)]:
   pts=[((u-.5)*scale+(0 if vertical else (j-(count-1)/2)*scale*1.48),z+(v-.5)*scale*1.35+((j-(count-1)/2)*scale*1.55 if vertical else 0)) for u,v in path]
   for (x0,z0),(x1,z1) in zip(pts,pts[1:]):
    dx=x1-x0;dz=z1-z0;L=math.hypot(dx,dz)
    w=scale*.102;vx=-dz/L*w;vz=dx/L*w
    b.q([pos(x0-vx,0,z0-vz),pos(x1-vx,0,z1-vz),pos(x1+vx,0,z1+vz),pos(x0+vx,0,z0+vz)],6)
    b.q([pos(x0+vx*1.1,-.001,z0+vz*1.1),pos(x1+vx*1.1,-.001,z1+vz*1.1),pos(x1+vx*1.78,-.001,z1+vz*1.78),pos(x0+vx*1.78,-.001,z0+vz*1.78)],7)
def door(b,x,y,z,w,h,rot=0):
 c,s=cos(rot),sin(rot)
 def P(dx,dep,Z):return (x+dx*c-dep*s,y+dx*s+dep*c,Z)
 def box(dx,dep,Z,d,mi,shade=1,grain=None):b.prism(P(dx,dep,Z),d,mi,shade,yaw=rot,grain=grain)
 box(0,.052,z+h/2,(w+.19,.17,h+.09),1,.66)
 for k in range(5):box((k-2)*w/5,-.051,z+h/2,(w/5-.009,.08,h-.024),0,rng.uniform(.69,.95),2)
 for sgn in (-1,1):
  box(sgn*(w/2+.06),-.043,z+(h+.035)/2,(.146,.15,h+.13),1,.89,2)
  px,py,pz=P(sgn*(w/2+.06),-.121,z+h*.71)
  rune_row(b,px,py,pz,4,.075,rot,True)
 box(0,-.048,z+h+.085,(w+.31,.18,.173),1,.96,0)
 px,py,pz=P(0,-.143,z+h+.085);rune_row(b,px,py,pz,6,.103,rot)
 for z0 in (z+.28,z+h-.29):
  box(-w*.19,-.106,z0,(w*.66,.038,.056),5,.90)
  for q in (-1,1):box(-w*.19+q*w*.20,-.133,z0,(.03,.02,.04),5)
 box(w*.29,-.134,z+h*.48,(.037,.058,.109),5)
 for dx in (-w*.29,w*.29):
  b.rock(P(dx,-.24,.088),(.54,.40,.19),3,.91)
def window(b,x,y,z,w,h,rot=0,shutter=False):
 c,s=cos(rot),sin(rot)
 def P(dx,dep,Z):return (x+dx*c-dep*s,y+dx*s+dep*c,Z)
 def box(dx,dep,Z,D,i,sh=1,gr=None):b.prism(P(dx,dep,Z),D,i,sh,yaw=rot,grain=gr)
 box(0,0,z,(w+.12,.12,h+.12),1,.8)
 box(0,-.072,z,(w,.047,h),5,.79)
 box(0,-.119,z-h*.52,(w+.13,.19,.079),0,.83)
 if shutter:
  for i in range(3):box((i-1)*w/3,-.108,z,(w/3-.007,.045,h*.91),0,rng.uniform(.7,.94),2)
  box(0,-.142,z-.01,(w,.036,.053),1,.81)
 else:
  box(0,-.102,z,(.036,.05,h),0,.86)
  box(0,-.102,z-.015,(w,.05,.032),0,.86)
def vegetation(b,w,d,seed):
 for j in range(25):
  side=j%4; t=rng.uniform(-.42,.43)
  x,y=(t*w,(-1 if side==0 else 1)*(d/2+.095)) if side<2 else ((-1 if side==2 else 1)*(w/2+.09),t*d)
  if side==0 and abs(x)<.57:continue
  b.rock((x,y,rng.uniform(.06,.20)),(rng.uniform(.13,.27),.17,.096),4,rng.uniform(.69,1))
 for x,y in [(-w/2-.12,-d/2+.34),(w/2+.14,-d/2+.36),(w/2+.13,d/2-.38),(-w/2-.14,d/2-.47)]:
  for k in range(8):
   a=rng.random()*2*pi;hi=rng.uniform(.13,.37);l=rng.uniform(.16,.36)
   u=cos(a);v=sin(a);W=rng.uniform(.022,.038)
   b.add([(x,y,.025),(x+u*l*.55-v*W,y+v*l*.55+u*W,hi*.67),(x+u*l,y+v*l,hi),(x+u*l*.55+v*W,y+v*l*.55-u*W,hi*.64)],(0,1,2,3),4,rng.uniform(.68,1),[(.2,0),(.1,.6),(.4,1),(.7,.6)])
variants=[
 ("A_grain_croft",2.75,3.48,1.51,1.27,0,"log",0,0),
 ("B_hearth_longhouse",2.47,4.42,1.34,1.06,0,"timber",1,0),
 ("C_sheltered_croft",3.18,3.43,1.42,1.18,0,"plank",0,1),
 ("D_heather_roof",2.74,3.73,1.41,1.12,.67,"stone",0,0),
]
def cottage(b,preset):
 name,w,d,h,r,hip,wall,side_entry,shelter=preset
 z=.23;e=z+h;wx=w/2;dy=d/2
 b.prism((0,0,.125),(w*.99,d*.99,.25),3,.64)
 for side in (-1,1):
  for wid,axis in ((w,0),(d,1)):
   n=round(wid/.36)
   for row in (0,1):
    for j in range(n):
     if axis==1 and j in (0,n-1):continue
     u=(j+.50+(row-.5)*.20)*wid/n-wid/2
     sz=wid/n*rng.uniform(.84,1.20)
     P=(u,side*(dy+.019),.064+row*.125) if axis==0 else (side*(wx+.019),u,.064+row*.125)
     D=(sz,.32,.16) if axis==0 else (.32,sz,.16)
     b.rock(P,D,3,rng.uniform(.66,1))
 b.prism((0,0,(z+e)/2),(w-.060,d-.060,h+.02),0,.70,grain=2)
 def wall_traverse(f,T,sign):
  return (T,sign*dy) if f==0 else (sign*wx,T)
 for sign in (-1,1):
  for f,L in ((0,w),(1,d)):
   if wall=="log":
    n=round(h/.172); step=h/n
    for j in range(n):
     Z=z+(j+.52)*step
     ex=.10 if (j+f)%2==0 else .026
     x0,y0=wall_traverse(f,-L/2-ex,sign);x1,y1=wall_traverse(f,L/2+ex,sign)
     b.stick((x0,y0,Z+rng.uniform(-.018,.018)),(x1,y1,Z+rng.uniform(-.018,.018)),step*rng.uniform(.52,.69),step*rng.uniform(.51,.66),0,rng.uniform(.69,.97),7)
   else:
    n=round(L/.18); step=L/n
    stone_low=.40 if wall=="stone" else .14
    for j in range(n):
     U=(j+.50)*step-L/2;x,y=wall_traverse(f,U,sign)
     if wall=="stone":
      b.rock((x,y,z+.16+rng.uniform(-.024,.025)),(.30,.27,.29),3,rng.uniform(.64,.91))
     D=(step+.007,.115,h-stone_low) if f==0 else (.115,step+.007,h-stone_low)
     b.prism((x,y,(z+e+stone_low)/2),D,0,rng.uniform(.64,.99),grain=2,taper=rng.uniform(-.04,.08))
    if wall=="timber":
     for pos in (-L*.28,L*.28):
      x,y=wall_traverse(f,pos,sign);x2,y2=wall_traverse(f,pos+.24,sign)
      b.stick((x-sign*.025 if f else x,y if f else y+sign*.071,z+.24),(x2-sign*.025 if f else x2,y2 if f else y2+sign*.071,e-.13),.073,.067,1,.87,5)
   q=.017 if f==0 else .035
   x,y=wall_traverse(f,0,sign)
   b.prism((x,y,e-.067),(L+.15,.135,.136) if f==0 else (.135,L+.15,.136),1,.82)
  for x in (-wx,wx):
   b.prism((x,sign*dy,(z+e)/2),(.182,.185,h+.04),1,.90,grain=2,taper=.063)
 # Roof profile: straight ridge, slight soft sag, broad dense thatch, no stacked roof.
 W=wx+.31; front=dy+(.68 if shelter else .27);back=dy+.26
 def pt(s,u,v,shift=0):
  a=1-u
  lo=-front+hip*a;hi=back-hip*a
  y=lo+(hi-lo)*v
  z0=e+r*(1-u)+.019*cos(v*2*pi)*sin(u*pi)+shift
  return (s*W*u,y,z0)
 for s in (-1,1):
  for k in range(10):
   a=k/10;A=(k+1)/10
   for j in range(13):
    v=j/13;V=(j+1)/13
    P=[pt(s,a,v,-.029),pt(s,A,v,-.029),pt(s,A,V,-.029),pt(s,a,V,-.029)]
    b.q(P,1,.70,[(.27,.17),(.64,.17),(.64,.51),(.27,.51)],s<0)
  # Continuous overlapping layers; adjacent strips share exact edges; only eaves have fringe.
  for k in range(6):
   a=max(0,k/6-.030); A=(k+1)/6
   edges=np.linspace(0,1,46)
   for j in range(45):
    v,V=float(edges[j]),float(edges[j+1])
    fringe=lambda q: (0.004+(.015+.009*sin(q*147))*(.5+.5*sin(q*293)) if k==5 else 0)
    def depth(q,low):return .076+.005*sin(q*94+k*.9)+(.006 if low else 0)+.006*sin(q*181+k*.39)
    p0=pt(s,a,v,depth(v,False));p1=pt(s,A+fringe(v),v,depth(v,True))
    p2=pt(s,A+fringe(V),V,depth(V,True));p3=pt(s,a,V,depth(V,False))
    uv=[(v*1.74,a*1.12),(v*1.74,A*1.12),(V*1.74,A*1.12),(V*1.74,a*1.12)]
    tone=.89+.061*sin(v*33+k*.18)+.032*sin(v*81)
    b.q([p0,p1,p2,p3],2,tone,uv,s<0)
    if k==5:
     p4=pt(s,1,v,-.039);p5=pt(s,1,V,-.039)
     b.q([p1,p4,p5,p2],2,tone*.78,[(v*3.1,.72),(v*3.1,.85),(V*3.1,.85),(V*3.1,.72)],s<0)
 for end in (0,1):
  # A fitted gable or a thatched half-hip fully closes the roof ends.
  sgn=-1 if end==0 else 1
  if hip:
   for k in range(12):
    a=k/12;A=(k+1)/12
    p=[pt(-1,a,end,.075),pt(1,a,end,.075),pt(1,A,end,.084),pt(-1,A,end,.084)]
    if k==0:p[0]=(-.008,p[0][1],p[0][2]);p[1]=(.008,p[1][1],p[1][2])
    b.q(p,2,.83,[(0,a*1.7),(1.6,a*1.7),(1.6,A*1.7),(0,A*1.7)],sgn>0)
   y=sgn*(dy-.018)
   top=e+r*.31
   for j in range(13):
    x=(j-6)*w/13;hz=max(.025,min(top-e,r*(1-abs(x)/(W+.02))-.008))
    b.prism((x,y,e-.026+hz/2),(w/13+.004,.13,hz+.045),0,rng.uniform(.73,.94),grain=2)
  else:
   n=18
   for j in range(n):
    x=(j+.5)*w/n-wx;u=abs(x)/(W+.006);y=sgn*(dy+.024)
    hz=r*(1-u)+.031
    b.prism((x,y,e-.024+hz/2),(w/n+.004,.117,hz+.047),0,rng.uniform(.68,.96),grain=2)
   for s in (-1,1):
    # A continuous end skirt joins the thatch above and the fascia below.
    for j in range(16):
     a=j/16;A=(j+1)/16
     p=[pt(s,a,end,-.025),pt(s,A,end,-.025),pt(s,A,end,.080),pt(s,a,end,.080)]
     b.q(p,2,.83,[(a*1.75,.40),(A*1.75,.40),(A*1.75,.65),(a*1.75,.65)],(s>0)==(end==0))
    qa=pt(s,0,end,-.005);qb=pt(s,1,end,-.005)
    b.stick(qa,qb,.064,.073,1,.86,5)
 b.stick(pt(1,0,0,.080),pt(1,0,1,.080),.072,.072,2,.75,8)
 # Low smoke cap and restrained hardware, well below the roofline silhouette.
 x=-.48;y=.53;Z=e+r*(1-abs(x)/W)
 for j in range(2):
  b.rock((x,y,Z+.075+j*.10),(.26,.31,.14),3,.79)
 b.rock((x,y,Z+.31),(.35,.35,.095),3,.94)
 b.prism((x,y,Z+.36),(.15,.16,.015),5,.9)
 if side_entry:
  door(b,wx+.09,-.62,z,.68,1.09,pi/2)
  window(b,wx+.095,1.06,z+.77,.32,.37,pi/2,True)
  window(b,-.61,-dy-.086,z+.79,.31,.35,0,False)
 else:
  door(b,-.16 if shelter else -.23,-dy-.092,z,.67,1.10)
  window(b,.72,-dy-.095,z+.78,.32,.36,0,wall=="stone")
  window(b,wx+.091,.17,z+.82,.37,.36,pi/2,wall=="plank")
 window(b,-.51,dy+.094,z+.76,.31,.34,pi,True)
 window(b,-wx-.096,-.37,z+.83,.30,.34,-pi/2,False)
 if shelter:
  for x in (-.91,.82):
   y=-front+.19
   b.rock((x,y,.084),(.27,.25,.18),3,.91)
   b.stick((x,y,.18),(x,y,e+r*(1-abs(x)/W)-.019),.088,.076,1,.92,6)
   b.stick((x,y,1.41),(x*.69,y+.1,1.81),.046,.044,0,.89,6)
 vegetation(b,w,d,0)
def yard():
 b=Builder()
 # Neutral grass floor; no competing house, no extra props on the export.
 b.q([(-100,-100,-.055),(100,-100,-.055),(100,100,-.055),(-100,100,-.055)],8,.90,[(0,0),(40,0),(40,40),(0,40)])
 for k in range(25):
  x=rng.uniform(-2.65,2.65);y=rng.uniform(-2.65,2.65)
  if abs(x)<1.65 and abs(y)<2.25:continue
  b.rock((x,y,rng.uniform(-.036,.003)),(rng.uniform(.10,.27),.14,.074),3,rng.uniform(.70,1))
 return b.obj("Shared render floor")
def light(name,loc,power,size,col):
 bpy.ops.object.light_add(type="AREA",location=loc);o=bpy.context.object;o.name=name;o.data.energy=power;o.data.shape="DISK";o.data.size=size;o.data.color=col
 o.rotation_euler=(Vector((0,0,.9))-o.location).to_track_quat("-Z","Y").to_euler()
def save_view(scene,cam,loc,scale,res,folder,name,z=1.35):
 cam.location=loc;cam.rotation_euler=(Vector((0,0,z))-cam.location).to_track_quat("-Z","Y").to_euler();cam.data.ortho_scale=scale
 scene.render.resolution_x=scene.render.resolution_y=res;scene.render.filepath=str(folder/(name+".png"));bpy.ops.render.render(write_still=True)
if __name__ == "__main__":
 out.mkdir(parents=True,exist_ok=True)
 report=[]
 for index,preset in enumerate(variants):
  if os.getenv("SVEN_ONLY") and os.getenv("SVEN_ONLY")!=preset[0]:continue
  rng=random.Random(865+index*151)
  bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
  name=preset[0]; folder=out/name;folder.mkdir(exist_ok=True)
  b=Builder();cottage(b,preset);o=b.obj(name)
  o["level"]=1;o["status"]="art-direction candidate, not production"
  bpy.ops.object.select_all(action="DESELECT");o.select_set(True);bpy.context.view_layer.objects.active=o
  o.data.calc_loop_triangles();count=len(o.data.loop_triangles)
  bpy.ops.export_scene.gltf(filepath=str(folder/(name+".glb")),export_format="GLB",use_selection=True,export_image_format="JPEG",export_jpeg_quality=88,export_extras=True,export_vertex_color="ACTIVE",export_all_vertex_colors=False)
  data=(folder/(name+".glb")).stat()
  print("COTTAGE",name,count,data.st_size,flush=True)
  if count>12000 or data.st_size>8000000:raise RuntimeError("Project budget exceeded")
  report.append(dict(name=name,triangles=count,bytes=data.st_size,dimensions=[round(x,3) for x in o.dimensions],budget_pass=True))
  sc=bpy.context.scene;sc.render.engine="CYCLES";sc.cycles.samples=int(os.getenv("SVEN_SAMPLES","24"));sc.cycles.use_denoising=False
  sc.world.color=(.25,.25,.28)
  sc.view_settings.view_transform="AgX"
  sc.render.image_settings.file_format="PNG";sc.render.image_settings.color_mode="RGB";sc.render.resolution_percentage=100
  rng=random.Random(217);yard()
  light("Warm afternoon",(-4,-5,8),1450,5,(1,.87,.72));light("Blue sky",(6,-1,7),950,7,(.74,.85,1));light("Soft rim",(-2,6,5),1150,5,(1,.83,.62));light("Front bounce",(1,-7,3.4),440,7,(1,.94,.79))
  bpy.ops.object.camera_add();cam=bpy.context.object;sc.camera=cam;cam.data.type="ORTHO"
  if index==0 and os.getenv("SVEN_BLEND"):bpy.ops.wm.save_as_mainfile(filepath=str(folder/(name+".blend")),compress=True)
  save_view(sc,cam,(7.8,-9.8,8),7.16,576,folder,name+"_game")
  if not os.getenv("SVEN_QUICK"):
   save_view(sc,cam,(1.7,-10,3.4),6.15,382,folder,name+"_front")
   save_view(sc,cam,(-7,10,7),7.16,382,folder,name+"_back")
 (out/"geometry.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
 

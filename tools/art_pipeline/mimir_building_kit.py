"""Shared low-poly architecture using the material language of Sven's starter house."""
import math,random
from math import sin,cos,pi
import mimir_level1 as m
from mimir_farm_materials import make
wood,dark,straw,stone,moss,iron=0,1,2,3,4,5
cloth,tar,bark=range(len(m.mats),len(m.mats)+3)
m.mats.extend([
 make('Weathered linen | utilitarian','linen',(.45,.315,.195),72),
 m.textured('Pine | matte tarred boards','wood',(.236,.180,.120)),
 m.textured('Birch | silvered or split', 'wood',(.405,.322,.227)),
])
m.mats[2]=m.textured('Rye thatch | dark weathered bundles','straw',(.373,.255,.124))
def line(b,a,c,r=.05,mat=1,n=7):
 b.stick(a,c,r,r*.947,mat,.88,n)
def deck(b,x,y,w,d,z,mat=0):
 n=max(3,round(d/.182))
 for j in range(n):
  b.prism((x,y+((j+.5)/n-.5)*d,z-.038),(w,d/n-.005,.076),mat,.87+.063*math.sin(j*4.3),grain=0,taper=.02)
 for s in (-1,1):b.prism((x+s*w*.36,y,z-.099),(.105,d,.122),dark,.88,grain=1)
def stone_base(b,w,d,h=.27):
 X,Y=w/2,d/2
 b.prism((0,0,h*.37),(w+.235,d+.239,h*.76),stone,.57)
 ncourse=2 if h>=.285 else 1
 rng=m.rng
 for axis,width,P in ((0,w+.25,Y),(1,d+.27,X)):
  for s in (-1,1):
   for row in range(ncourse):
    dd=h/(ncourse+.15)
    z=dd*(row+.44)+.019
    n=max(4,round(width/.39));edges=[-width/2]+[-width/2+width*(k+(.33 if row%2 else 0))/n for k in range(1,n)]+[width/2]
    for j,(a,c) in enumerate(zip(edges,edges[1:])):
     if axis==1 and j in (0,n-1):continue
     q=(a+c)*.5+rng.uniform(-.024,.024)
     offset=.09+(.035 if row==0 else 0)
     pos=(q,s*(P+offset),z) if axis==0 else (s*(P+offset),q,z)
     size=((c-a)*rng.uniform(1.04,1.16),.275,dd*1.22)
     b.rock(pos,size if axis==0 else (size[1],size[0],size[2]),stone,rng.uniform(.70,.97))
def roof(b,w,d,z,rise,mat=2,over=.25):
 """One continuous top and one shared UV/wear field on both slopes."""
 W=w/2+over;D=d/2+over;layers=18;cols=24
 b.sven_roofs=getattr(b,"sven_roofs",[])+[{"width":W,"depth":D,"eave":z,"rise":rise,"material":m.mats[mat].name}]
 def pos(side,u,v,low=False):
  edge=u**9*(.010*sin(v*83)+.008*sin(v*183)+.010*sin(v*26))
  x=side*W*(u+edge)
  off=.075+.019*sin(v*pi)*sin(u*pi)+(.009*sin(v*38+u*2)+.014*sin(9*v+2*u))*sin(u*pi*.8)
  return (x,D*(2*v-1),z+rise*(1-u)+off-(.108 if low else 0))
 for side in (-1,1):
  for j in range(layers):
   a=j/layers;c=(j+1)/layers
   for i in range(cols):
    u=i/cols;v=(i+1)/cols
    def shade(x):return .905+.043*sin(x*15.9+j*.35)+.032*sin(x*107+j*.25)
    b.q([pos(side,a,u),pos(side,c,u),pos(side,c,v),pos(side,a,v)],mat,shade((u+v)/2),
        [(u*1.77,a*1.13),(u*1.77,c*1.13),(v*1.77,c*1.13),(v*1.77,a*1.13)],side<0)
    if j==layers-1:
     b.q([pos(side,1,u),pos(side,1,u,True),pos(side,1,v,True),pos(side,1,v)],mat,.83,
         [(u*1.77,.6),(u*1.77,.81),(v*1.77,.81),(v*1.77,.6)],side<0)
   for v in (0,1):
    b.q([pos(side,a,v),pos(side,c,v),pos(side,c,v,True),pos(side,a,v,True)],mat,.86,
        [(a,.32),(c,.32),(c,.44),(a,.44)],(side>0)==(v==1))
  b.q([pos(side,0,0,True),pos(side,1,0,True),pos(side,1,1,True),pos(side,0,1,True)],dark,.79,reverse=side>0)
  for v in (0,1):
   a=pos(side,0,v,True);c=pos(side,1,v,True)
   b.stick(a,c,.039,.041,dark,.89,7)
 ridge=[(0,y,z+rise+.068) for y in (-D,D)]
 b.stick(*ridge,.059,.055,mat,.88,8)
 for y in (-D,D):b.prism((0,y,z+rise+.058),(.114,.083,.107),mat,.88,grain=1,taper=.19)
def _port(b,axis,wall_p,u,z,width,ht,door=False):
 """Trim butts into lintel, panel recessed from the log face; no floating cover."""
 def P(a,dep,Z):return (u+a,wall_p-dep,Z) if axis==0 else (wall_p+dep,u+a,Z)
 yaw=0 if axis==0 else pi/2
 def box(a,p,Z,W,D,H,i=dark,g=2,s=.87):b.prism(P(a,p,Z),(W,D,H),i,s,yaw=yaw,grain=g)
 jamb=.067 if door else .051
 head=.073 if door else .052
 clear=width-2*jamb
 H=ht-2*head
 box(0,-.041,z,width,.042,ht,dark,2,.70)
 if door and axis==0:
  b.sven_doors=getattr(b,"sven_doors",[])+[{"x":u,"face_y":wall_p,"mid_z":z,"height":ht,"width":width,"head":head,"clear":clear}]
 if door:
  for i in range(5):box(clear*((i+.5)/5-.5),-.003,z,clear/5-.0025,.066,H,wood,2,.73+.043*i)
  for Z in (z-H*.27,z+H*.25):box(-clear*.108,.034,Z,clear*.69,.022,.043,iron,0,.82)
  box(clear*.31,.054,z,.035,.024,.068,iron,2,.90)
 else:
  # Dark interior is recessed behind the lively grain of the frame.
  box(0,-.010,z,clear-.002,.030,H-.002,iron,2,.83)
  box(0,.029,z,.025,.049,H,wood,2,.92)
  box(0,.028,z,clear,.046,.022,wood,0,.88)
 for i in (-1,1):
  box(i*(width-jamb)*.5,.019,z,jamb,.110,ht,dark,2,.87)
  box(0,.019,z+i*(ht-head)*.5,clear,.108,head,dark,0,.88)
def age_base(b,w,d,h,door):
 # Low moss follows wet mortar, never the step or the walking surface.
 rng=m.rng; X,Y=w/2,d/2
 for k in range(13):
  s=(-1 if k%3==0 else 1)
  if k%3:
   x=s*(X+.195);y=rng.uniform(-Y+.18,Y-.16);q=(.10,rng.uniform(.095,.20),.061)
  else:
   x=rng.uniform(-X+.14,X-.14);y=s*(Y+.193);q=(rng.uniform(.095,.21),.10,.064)
   if s<0 and door is not None and abs(x-door)<.65:continue
  z=rng.uniform(.077,.139)
  b.rock((x,y,z),q,moss,rng.uniform(.61,.87))
 for cx,cy in ((X+.24,Y*.56),(-X-.22,-Y*.75),(X*.67,Y+.24)):
  for j in range(8):
   a=rng.uniform(0,2*pi);dx,dy=cos(a),sin(a);L=rng.uniform(.082,.17);H=rng.uniform(.12,.21);ww=rng.uniform(.015,.024)
   b.add([(cx,cy,.072),(cx+dx*L*.58-dy*ww,cy+dy*L*.58+dx*ww,.075+H*.66),(cx+dx*L,cy+dy*L,.075+H),(cx+dx*L*.57+dy*ww,cy+dy*L*.57-dx*ww,.075+H*.64)],
         (0,1,2,3),moss,rng.uniform(.68,.91),[(.12,.1),(.19,.62),(.27,.93),(.34,.56)])
def shell(b,w,d,h,rise,*,wall=0,roofmat=2,door=0.0,window=True,base=.27,over=.25,rear=False,steps=True,front_window=None):
 X,Y=w/2,d/2;stone_base(b,w,d,base)
 ww=min(.75,.35*w);DH=h-base;door_top=base+min(1.18,DH*.84);rad=DH/17.2
 # (axis, side, center, width, lower, higher). None means deliberately open envelope made by caller.
 aperture=[]
 if door is not None:aperture.append((0,-1,door,ww,base,door_top))
 wz=base+DH*.625;wu=d*.14
 if window:aperture.append((1,1,wu,min(.41,d*.28),wz-.205,wz+.205))
 if front_window is not None:
  center,aw=front_window; aperture.append((0,-1,center,aw,wz-.197,wz+.197))
 if rear:aperture.append((0,1,0,min(.37,w*.25),wz-.185,wz+.185))
 for axis,P,L in ((0,Y,w),(1,X,d)):
  for s in (-1,1):
   relevant=[a for a in aperture if a[:2]==(axis,s)]
   def coord(u,p,z):return (u,s*(P+p),z) if axis==0 else (s*(P+p),u,z)
   def segments(lo,hi,z0,z1):
    edges=[lo]
    for _,_,uu,aw,a0,a1 in sorted(relevant,key=lambda v:v[2]):
     if z0<a1 and z1>a0:edges.extend((uu-aw*.5,uu+aw*.5))
    edges.append(hi)
    return zip(edges[::2],edges[1::2])
   for row in range(9):
    z=base+(row+.51)*DH/9
    extend=.051 if (row+axis)%2 else .015
    for a,c in segments(-L/2-extend,L/2+extend,z-rad,z+rad):
     if c-a<.014:continue
     rr=rad*m.rng.uniform(.965,1.11)
     if wall==wood:
      b.stick(coord(a,0,z),coord(c,0,z),rr,rr*.989,wood,.76+.19*m.rng.random(),8)
      mi=wood
     else:
      mi=wall
      b.prism(coord((a+c)*.5,0,z),(c-a,.147,2*rr) if axis==0 else (.147,c-a,2*rr),mi,.78+.16*m.rng.random(),grain=0 if axis==0 else 1)
     b.prism(coord((a+c)*.5,-.055,z),(c-a,.09,2*rad) if axis==0 else (.09,c-a,2*rad),mi,.65)
    # Where an opening cuts across a course, fill the rest of that course up
    # to the actual jamb/lintel, rather than losing the entire course height.
    step=DH/9
    for _,_,u,aw,lo,hi in relevant:
     a=z-step*.50;b0=z+step*.501
     if not (z-rad<hi and z+rad>lo):continue
     for bottom,top in ((a,min(b0,lo)),(max(a,hi),b0)):
      if top-bottom<.006:continue
      dims=(aw+.009,.143,top-bottom) if axis==0 else (.143,aw+.009,top-bottom)
      b.prism(coord(u,0,(top+bottom)*.5),dims,wall,.82,grain=axis)
   # Continuous eave beam rests on log walls.
   b.prism(coord(0,-.011,h-.057),(L+.08,.166,.122) if axis==0 else (.166,L+.08,.122),dark,.87)
 for s in (-1,1):
  n=max(9,round(w/.135))
  for i in range(n):
   x=((i+.5)/n-.5)*w
   top=h+rise*(1-abs(x)/(X+over))
   b.prism((x,s*(Y+.012),(h+top-.055)*.5),(w/n+.002,.128,top-h+.055),wood,.63+.2*m.rng.random(),grain=2)
 for axis,s,u,aw,lo,hi in aperture:
  if axis==0 and s==-1:_port(b,0,-Y,u,(lo+hi)*.5,aw,hi-lo,abs(lo-base)<1e-5)
  elif axis==1:_port(b,1,X,u,(lo+hi)*.5,aw,hi-lo)
  else:
   b.prism((u,Y+.038,(lo+hi)*.5),(aw+.127,.115,hi-lo+.081),dark,.87,grain=0)
   b.prism((u,Y+.104,(lo+hi)*.5),(aw-.03,.034,hi-lo-.036),wood,.69,grain=2)
 if door is not None:
  b.prism((door,-Y-.077,base+.015),(ww+.136,.251,.055),dark,.89,grain=0)
 if door is not None and steps:
  for j in range(2):
   b.prism((door,-Y-.21-(1-j)*.157,.135+j*(base-.181)),(ww+.30,.248,.066),wood,.92,grain=0)
  for s in (-1,1):line(b,(door+s*(ww*.5-.01),-Y-.53,.058),(door+s*(ww*.5-.01),-Y-.08,base-.041),.045,dark)
 roof(b,w,d,h,rise,roofmat,over)
 age_base(b,w,d,base,door)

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
m.mats[2]=m.textured('Rye thatch | dark weathered bundles','straw',(.399,.277,.139))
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
 W=w/2+over;D=d/2+over
 def pos(side,u,v,off):return (side*W*u,D*(2*v-1),z+rise*(1-u)+off)
 layer=7 if mat==straw else 8
 cols=22 if mat==straw else 15
 for side in (-1,1):
  for k in range(layer):
   a=max(0,k/layer-.032);c=(k+1)/layer
   for i in range(cols):
    u=i/cols;v=(i+1)/cols
    def ripple(t):return .013*sin(t*131.5+k*.25)+.008*sin(t*45)
    def end(t):return c+(.014+.012*sin(t*219) if k==layer-1 and mat==straw else 0)
    A=pos(side,a,u,.11-.037*a+ripple(u))
    B=pos(side,end(u),u,.085-.045*a+ripple(u))
    C=pos(side,end(v),v,.085-.045*a+ripple(v))
    E=pos(side,a,v,.11-.037*a+ripple(v))
    b.q([A,B,C,E],mat,.91+.06*sin(i*1.93+k),[(u*1.47,a),(u*1.47,c),(v*1.47,c),(v*1.47,a)],side<0)
    if k==layer-1:
     b.q([B,pos(side,1,u,-.039),pos(side,1,v,-.039),C],mat,.78,[(u*1.47,.4),(u*1.47,.7),(v*1.47,.7),(v*1.47,.4)],side<0)
    else:
     # Close the underside of each bundled course so the lap is not a black air gap.
     low1=pos(side,c,u,.031-.043*a+ripple(u));low2=pos(side,c,v,.031-.043*a+ripple(v))
     b.q([B,low1,low2,C],mat,.88,[(u*1.47,.43),(u*1.47,.65),(v*1.47,.65),(v*1.47,.43)],side<0)
  b.q([pos(side,0,0,-.039),pos(side,1,0,-.039),pos(side,1,1,-.039),pos(side,0,1,-.039)],dark,.73,reverse=side>0)
  for endv in (0,1):
   p=pos(side,0,endv,.025);q=pos(side,1,endv,.006)
   b.stick(p,q,.051,.045,dark,.92,7)
 b.stick(pos(1,0,0,.091),pos(1,0,1,.091),.073,.060,mat,.79,8)
def _port(b,axis,wall_p,u,z,width,ht,door=False):
 # x-normal when axis=1. Put the joinery face on the inner log radius.
 def P(a,dep,Z):return (u+a,wall_p-dep,Z) if axis==0 else (wall_p+dep,u+a,Z)
 y=0 if axis==0 else pi/2
 def box(a,p,Z,W,D,H,i=dark,g=2,s=.87):
  b.prism(P(a,p,Z),(W,D,H),i,s,yaw=y,grain=g)
 box(0,-.025,z,width+.044,.06,ht+.054,iron if not door else dark)
 if door:
  for i in range(5):box(width*((i+.5)/5-.5),.025,z,width/5-.003,.065,ht-.041,wood,2,.75+.042*i)
  for Z in (z-ht*.26,z+ht*.28):box(-width*.11,.065,Z,width*.68,.028,.05,iron,0,.88)
  box(width*.30,.081,z,.031,.029,.058,iron)
 else:
  box(0,.030,z,.026,.045,ht-.032,wood)
  box(0,.032,z,width-.042,.041,.021,wood,0)
 for i in (-1,1):box(i*(width*.5+.009),.040,z,.077 if door else .061,.12,ht+.050)
 for i in (-1,1):
  box(0,.039,z+i*(ht*.5+.050),width+.104,.118,.051 if not door else .083,dark,0)
def shell(b,w,d,h,rise,*,wall=0,roofmat=2,door=0.0,window=True,base=.27,over=.25,rear=False,steps=True):
 X,Y=w/2,d/2;stone_base(b,w,d,base)
 ww=min(.75,.35*w);DH=h-base;door_top=base+min(1.18,DH*.84);rad=DH/17.2
 # (axis, side, center, width, lower, higher). None means deliberately open envelope made by caller.
 aperture=[]
 if door is not None:aperture.append((0,-1,door,ww,base,door_top))
 wz=base+DH*.625;wu=d*.14
 if window:aperture.append((1,1,wu,min(.41,d*.28),wz-.205,wz+.205))
 if rear:aperture.append((0,1,0,min(.37,w*.25),wz-.185,wz+.185))
 for axis,P,L in ((0,Y,w),(1,X,d)):
  for s in (-1,1):
   relevant=[a for a in aperture if a[:2]==(axis,s)]
   def coord(u,p,z):return (u,s*(P+p),z) if axis==0 else (s*(P+p),u,z)
   def segments(lo,hi,z0,z1):
    edges=[lo]
    for _,_,uu,aw,a0,a1 in relevant:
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
   # Continuous eave beam rests on log walls.
   b.prism(coord(0,-.011,h-.057),(L+.08,.166,.122) if axis==0 else (.166,L+.08,.122),dark,.87)
 for s in (-1,1):
  n=max(9,round(w/.135))
  for i in range(n):
   x=((i+.5)/n-.5)*w
   top=h+rise*(1-abs(x)/(X+over))
   b.prism((x,s*(Y+.012),(h+top-.055)*.5),(w/n+.002,.128,top-h+.055),wood,.63+.2*m.rng.random(),grain=2)
 for axis,s,u,aw,lo,hi in aperture:
  if axis==0 and s==-1:_port(b,0,-Y-.033,u,(lo+hi)*.5,aw,hi-lo,True)
  elif axis==1:_port(b,1,X+.015,u,(lo+hi)*.5,aw,hi-lo)
  else:
   b.prism((u,Y+.038,(lo+hi)*.5),(aw+.127,.115,hi-lo+.081),dark,.87,grain=0)
   b.prism((u,Y+.104,(lo+hi)*.5),(aw-.03,.034,hi-lo-.036),wood,.69,grain=2)
 if door is not None:
  b.prism((door,-Y-.061,base+.008),(ww+.125,.197,.055),dark,.89,grain=0)
 if door is not None and steps:
  for j in range(2):
   b.prism((door,-Y-.20-(1-j)*.158,.12+j*.122),(ww+.30,.253,.074),dark,.92,grain=0)
  for s in (-1,1):line(b,(door+s*(ww*.5-.01),-Y-.53,.058),(door+s*(ww*.5-.01),-Y-.08,base-.041),.045,dark)
 roof(b,w,d,h,rise,roofmat,over)

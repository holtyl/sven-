"""Review terrain only; excluded from the house export."""
import bpy, math, random
from math import sin,cos,exp,pi
def yard(m, grade, entry, reserve=()):
 r=random.Random(625)
 def clear(x,y):return all(abs(x-u)>a or abs(y-v)>b for u,v,a,b in reserve)
 n=136; step=.235
 values=[]; points=[]; faces=[]
 def height(x,y):
  margin=max(abs(x)-1.35,abs(y)-2.09)
  strength=.28+.72*(1-exp(-max(0,margin)*1.6))
  if reserve:
   def falloff(u,v,a,b):
    t=min(1,max(0,(max(abs(x-u)-a,abs(y-v)-b))/.28))
    return t*t*(3-2*t)
   strength*=min(falloff(*site) for site in reserve)
  return grade+strength*(.044*sin(x*1.4+y*.29)+.058*sin(y*1.6-x*.31)+.022*sin(x*3.8+y*3.2))
 def worn(x,y):
  turn=entry-.10*max(0,x-2)-.14*sin(max(0,x-1.9)*1.5)
  trail=exp(-((y-turn)/(.56+.038*max(0,x-1)))**4)/(1+exp(-(x-1.57)*14))
  edge=abs(max(abs(x)-1.49,abs(y)-2.30))
  return max(0,min(1,max(trail, .74*exp(-(edge/.35)**2))+.08*sin(x*14+y*9)))
 for j in range(n):
  for i in range(n):
   x=(i-n/2)*step;y=(j-n/2)*step
   points.append((x,y,height(x,y)));values.append(worn(x,y))
   if i and j:
    a=j*n+i
    faces.append((a-n-1,a-n,a,a-1))
 mesh=bpy.data.meshes.new('Review ground mesh');mesh.from_pydata(points,[],faces)
 ob=bpy.data.objects.new('Review terrain | packed trail and grass',mesh);bpy.context.collection.objects.link(ob)
 for p in mesh.polygons:p.use_smooth=True
 attr=mesh.attributes.new('PackedEarth','FLOAT','POINT')
 for a,v in zip(attr.data,values):a.value=v
 mat=bpy.data.materials.new('Review | damp loam and meadow');mat.use_nodes=True
 mesh.materials.append(mat)
 nt=mat.node_tree;nodes=nt.nodes
 def link(a,k,b,l):nt.links.new(a.outputs[k],b.inputs[l])
 p=nodes.get('Principled BSDF');p.inputs['Roughness'].default_value=.92
 geo=nodes.new('ShaderNodeNewGeometry')
 a=nodes.new('ShaderNodeAttribute');a.attribute_name='PackedEarth'
 noise=nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=7;noise.inputs['Detail'].default_value=3;link(geo,'Position',noise,'Vector')
 mix=nodes.new('ShaderNodeMixRGB');link(a,'Fac',mix,0)
 for col,k in [(((.063,.083,.031,1),(.141,.164,.068,1)),1),(((.114,.071,.036,1),(.225,.161,.092,1)),2)]:
  ramp=nodes.new('ShaderNodeValToRGB')
  for el,pos,c in zip(ramp.color_ramp.elements,(.19,.83),col):el.position=pos;el.color=c
  link(noise,'Fac',ramp,'Fac');link(ramp,'Color',mix,k)
 link(mix,0,p,'Base Color')
 fine=nodes.new('ShaderNodeTexNoise');fine.inputs['Scale'].default_value=42;fine.inputs['Detail'].default_value=2;link(geo,'Position',fine,'Vector')
 bump=nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.37;bump.inputs['Distance'].default_value=.036
 link(fine,'Fac',bump,'Height');link(bump,'Normal',p,'Normal')
 b=m.Builder()
 for k in range(1400):
  x=r.uniform(-5.4,5.4);y=r.uniform(-5.4,5.4)
  if not clear(x,y) or abs(x)<1.58 and abs(y)<2.34 or worn(x,y)>.5:continue
  if sin(x*1.8)*sin(y*2.5)+.6*sin(x+y)<-.24 and r.random()<.77:continue
  for j in range(r.randint(4,7)):
   theta=r.uniform(0,2*pi);c=cos(theta);s=sin(theta)
   X=x+r.uniform(-.071,.071);Y=y+r.uniform(-.073,.073);z=height(X,Y)-.014
   w=r.uniform(.008,.020);L=r.uniform(.04,.12);H=r.uniform(.058,.147)
   b.add([(X-s*w,Y+c*w,z),(X+s*w,Y-c*w,z),(X+c*L,Y+s*L,z+H)],(0,1,2),4,r.uniform(.83,1.22),[(.12,.11),(.29,.11),(.24,.91)])
 for k in range(22):
  x=r.uniform(-3.6,4.1);y=r.uniform(-3.9,3.9)
  if not clear(x,y) or abs(x)<1.68 and abs(y)<2.45 or worn(x,y)>.53:continue
  b.rock((x,y,height(x,y)+.015),(r.uniform(.10,.26),r.uniform(.085,.20),r.uniform(.067,.12)),3,r.uniform(.63,.89))
 b.obj('Review meadow tufts and small stones')

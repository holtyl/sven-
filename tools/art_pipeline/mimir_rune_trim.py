"""Door trim atlas: one UV island per carved face; no front decals.
Younger Futhark approximation of til árs ok friðar, Hákonar saga góða §14.
The saga attests the blessing in a ritual, not the placement on a door.
"""
import numpy as np
import bpy
R={
 't': [[(.5,0),(.5,1)],[(.12,.76),(.5,1),(.88,.76)]],
 'i': [[(.50,.02),(.50,.97)]],
 'l': [[(.40,0),(.40,1),(.88,.76)]],
 'a': [[(.50,0),(.50,1)],[(.12,.63),(.90,.43)]],
 'r': [[(.20,0),(.20,1),(.77,.76),(.22,.53),(.85,0)]],
 's': [[(.21,1),(.21,.55),(.79,.67),(.79,0)]],
 'u': [[(.20,0),(.20,1),(.60,.92),(.81,.64),(.81,0)]],
 'k': [[(.32,0),(.32,1)],[(.32,.44),(.85,.78)]],
 'f': [[(.20,0),(.20,1)],[(.20,.68),(.78,.98)],[(.20,.46),(.78,.76)]],
 'þ': [[(.23,0),(.23,1)],[(.23,.76),(.79,.54),(.23,.28)]],
 ':': [[(.49,.35),(.51,.35)],[(.49,.64),(.51,.64)]],
}
N=512
BOXES={'left':(8,9,68,494),'right':(94,9,68,494),'header':(186,214,312,70)}
def atlas(oak, header_word=None):
 material=oak.copy();material.name="Oak | incised good harvest and peace"
 nt=material.node_tree
 src=next(n.image for n in oak.node_tree.nodes if n.type=="TEX_IMAGE" and " color" in n.image.name)
 a=np.zeros(256*256*4,dtype=np.float32);src.pixels.foreach_get(a);a=a.reshape(256,256,4)
 color=np.ones((N,N,4),np.float32);color[:,:,:3]=(.20,.12,.070)
 normal=np.ones((N,N,4),np.float32);normal[:,:,:3]=(.5,.5,1)
 uv={}
 for key,(x,y,w,h) in BOXES.items():
  pad=5
  Y,X=np.mgrid[-pad:h+pad,-pad:w+pad].astype(np.float32)
  U=np.clip(X/w,0,1);V=np.clip(Y/h,0,1)
  u,v=((.135+.70*U,.25+.31*V) if key=="header" else (.142+.70*V,(.24 if key=="left" else .55)+.26*U))
  base=a[(v*254).astype(int),(u*254).astype(int),:3]
  dist=np.full_like(X,1000)
  def stroke(points):
   for (xa,ya),(xb,yb) in zip(points,points[1:]):
    dx,dy=xb-xa,yb-ya
    t=np.clip(((X-xa)*dx+(Y-ya)*dy)/max(dx*dx+dy*dy,.1),0,1)
    np.minimum(dist,np.hypot(X-xa-t*dx,Y-ya-t*dy),out=dist)
  def glyph(c,cx,cy,gw,gh):
   for line in R[c]:stroke([(cx+(p-.5)*gw,cy+(q-.5)*gh) for p,q in line])
  if key=="header":
   word=header_word or 'ars:uk'
   for i,c in enumerate(word):glyph(c,54+41*i if header_word is None else 156+41*(i-(len(word)-1)/2),34,24,36)
   for x0 in (19,293):
    stroke([(x0-6,34),(x0,44),(x0+6,34),(x0,24),(x0-6,34)])
  else:
   word,positions=('til',(136,247,359)) if key=="left" else ('friþar',(413,347,281,215,149,83))
   for c,z in zip(word,positions):glyph(c,34,z,29,38)
   for x0 in (12,56):
    stroke([(x0,40),(x0-.42,162),(x0+.56,295),(x0,449)])
   for z in (37,453):
    stroke([(27,z),(34,z+10),(41,z),(34,z-10),(27,z)])
  cut=np.clip(1-dist/4.0,0,1)
  depth=-.72*cut
  dy,dx=np.gradient(depth)
  highlight=np.maximum(0,-dx*.55+dy*.65)
  tone=1-.49*np.clip((3.7-dist)/2.3,0,1)+.70*highlight + .15*np.exp(-((dist-3.1)/.9)**2)
  c=np.clip(base*tone[:,:,None]*1.13,0,1)
  nm=np.stack((-dx*1.95,-dy*1.95,np.ones_like(depth)),axis=-1)
  nm/=np.linalg.norm(nm,axis=-1,keepdims=True)
  color[y-pad:y+h+pad,x-pad:x+w+pad,:3]=c
  normal[y-pad:y+h+pad,x-pad:x+w+pad,:3]=nm*.5+.5
  uv[key]=((x+.5)/N,(y+.5)/N,(x+w-.5)/N,(y+h-.5)/N)
 for j,(name,d) in enumerate(((' color',color),(' micro normal',normal))):
  node=next(n for n in nt.nodes if n.type=="TEX_IMAGE" and n.image.name.endswith(name))
  im=bpy.data.images.new("Door carving atlas"+name,N,N,alpha=False)
  if j:im.colorspace_settings.name="Non-Color"
  im.pixels.foreach_set(d.ravel());im.update();im.pack();node.image=im
 return material,uv

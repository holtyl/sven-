"""Deterministic stylized maps. Color is sRGB at export; normals are tangent-space."""
import numpy as np
import bpy
S=256
def make(name,kind,color,seed,rough=.91,metal=0):
 rng=np.random.default_rng(seed);Y,X=np.mgrid[:S,:S].astype(np.float32)/S
 def noise(w,h):
  z=rng.random((h,w));x=X*w;y=Y*h;i=x.astype(int);j=y.astype(int)
  sx=x-i;sy=y-j;sx=sx*sx*(3-2*sx);sy=sy*sy*(3-2*sy)
  return (1-sy)*((1-sx)*z[j,i]+sx*z[j,(i+1)%w])+sy*((1-sx)*z[(j+1)%h,i]+sx*z[(j+1)%h,(i+1)%w])
 def wav(n):return np.sin(2*np.pi*n)
 macro=noise(5,6);mid=noise(19,21);fine=noise(103,97)
 h=.26*mid+.05*fine;q=.76+.23*macro+.16*mid+.07*fine
 rgb=np.multiply(np.ones_like(X)[:,:,None],color)
 if kind=='clay':
  hand=wav(19*Y+.16*wav(2*X)+.09*macro)
  rings=wav(46*Y+.32*macro)
  h += .08*hand+.043*rings
  q += .13*wav(Y+.08*wav(2*X))+.035*hand
  # A single incised shoulder band and a paired, subdued zigzag around the vessel.
  band=np.minimum(abs(Y-.27),abs(Y-.313))
  chevron=abs(Y-(.292+.012*(2/np.pi)*np.arcsin(wav(10*X))))
  gouge=np.exp(-(np.minimum(band,chevron)/.004)**2)
  q-=.24*gouge;h-=.36*gouge
  scum=np.clip((macro+.22*mid-.63)*1.82,0,.65)
  rgb=rgb*(1-.19*scum[:,:,None])+scum[:,:,None]*np.array([.033,.048,.049])
 elif kind=='leather':
  crack=np.clip((mid-.66)*2.9,0,.62)*np.clip((noise(44,53)-.22)*1.5,0,1)
  q += .08*noise(11,4)-.32*crack;h-=.29*crack
  for base in (.12,.88):
   stitch=np.exp(-((Y-base-.003*wav(3*X))/.011)**2)*np.exp(-(wav(12*X)/.53)**8)
   embossed=np.exp(-((Y-base*1.10+.046)/.008)**2)
   q+=.18*stitch-.15*embossed;h+=.23*stitch-.24*embossed
 elif kind in ('linen','wicker'):
  t=X*(24 if kind=='linen' else 9)+.05*wav(5*Y);v=Y*(27 if kind=='linen' else 13)+.04*wav(7*X)
  s=(1+wav(t))/2;r=(1+wav(v))/2
  inter=(1+wav(t/2+v/2))/2
  relief=s**1.55*inter+r**1.70*(1-inter)
  q=.63+.45*relief+.11*macro+.08*fine;h=.55*relief+.12*mid
 elif kind=='bronze':
  dim=np.clip((macro+.35*mid-.65)*1.6,0,.67)
  rgb=rgb*(1-dim[:,:,None])+np.array([.060,.093,.065])*dim[:,:,None]
  q+=.12*mid;h+=.14*noise(9,11)
 elif kind=='soapstone':
  streak=wav(4*Y+2*X+.25*macro+.14*mid)
  q+=.11*streak+.065*wav(13*Y+3*X+.1*macro)
  h+=.07*streak
 color=np.clip(rgb*q[:,:,None],.012,.69)
 dy=(np.roll(h,-1,0)-np.roll(h,1,0))*.5;dx=(np.roll(h,-1,1)-np.roll(h,1,1))*.5
 norm=np.stack((-1.7*dx,-1.7*dy,np.ones_like(dx)),axis=-1)
 norm=norm/np.linalg.norm(norm,axis=-1,keepdims=True)*.5+.5
 def image(pixels,label,linear=False):
  im=bpy.data.images.new(name+' '+label,S,S,alpha=False)
  if linear:im.colorspace_settings.name='Non-Color'
  rgba=np.ones((S,S,4),np.float32);rgba[:,:,:3]=pixels;im.pixels.foreach_set(rgba.ravel());im.update();im.pack()
  return im
 mat=bpy.data.materials.new(name);mat.use_nodes=True
 nt=mat.node_tree;p=nt.nodes.get('Principled BSDF')
 p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
 node=nt.nodes.new('ShaderNodeTexImage');node.image=image(color,'albedo')
 c=nt.nodes.new('ShaderNodeVertexColor');c.layer_name='Patina'
 mix=nt.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1
 nt.links.new(node.outputs[0],mix.inputs[1]);nt.links.new(c.outputs['Color'],mix.inputs[2]);nt.links.new(mix.outputs[0],p.inputs['Base Color'])
 node=nt.nodes.new('ShaderNodeTexImage');node.image=image(norm,'normal',True)
 n=nt.nodes.new('ShaderNodeNormalMap');n.inputs['Strength'].default_value=.61
 nt.links.new(node.outputs[0],n.inputs['Color']);nt.links.new(n.outputs[0],p.inputs['Normal'])
 return mat

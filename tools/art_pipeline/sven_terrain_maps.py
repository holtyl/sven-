"""Deterministic, tileable relief and material maps for the North Meadow."""
import numpy as np
from math import pi
N=512
Y,X=(np.mgrid[:N,:N]+.5)/N
rng=np.random.default_rng(81573)

def noise(w,h):
    a=rng.random((h,w))
    u,v=X*w,Y*h
    i,j=u.astype(int),v.astype(int)
    f,g=u-i,v-j
    f,g=f*f*(3-2*f),g*g*(3-2*g)
    return (1-g)*((1-f)*a[j,i]+f*a[j,(i+1)%w])+g*((1-f)*a[(j+1)%h,i]+f*a[(j+1)%h,(i+1)%w])

def normal(height, strength=7.5):
    dx=(np.roll(height,-1,1)-np.roll(height,1,1))*.5
    dy=(np.roll(height,-1,0)-np.roll(height,1,0))*.5
    vec=np.stack((-dx*strength,-dy*strength,np.ones_like(dx)),axis=-1)
    return vec/np.linalg.norm(vec,axis=2,keepdims=True)*.5+.5

def tile(kind):
    global rng
    rng=np.random.default_rng({"turf":81573,"earth":86401}[kind])
    fine=noise(159,143)
    if kind=='turf':
        # Short, overlapped strokes on the same olive base. Nothing resembling
        # isolated bright islands at the farm camera.
        w=noise(15,19)
        grain=noise(107,43)*.38+noise(51,119)*.32+noise(84,80)*.30
        tips=np.maximum(0,noise(135,55)*.62+noise(57,137)*.38-.53)
        height=.43+grain*.25+tips*.21+fine*.052
        color=np.array([.084,.133,.038])*(.86+.15*w+.15*grain+.28*tips)[:,:,None]
        rough=.94-.12*grain
    else:
        # Paired dark seams and rounded grit give the dry top layer a shape.
        lumps=noise(27,31)
        grit=noise(92,82)
        pebbles=np.maximum(0,grit-.70)**1.35
        height=.39+.22*lumps+.13*fine+.30*pebbles
        color=np.array([.118,.078,.040])*(.72+.39*lumps+.18*grit+.15*fine+1.10*pebbles)[:,:,None]
        rough=.94-.13*lumps-.13*pebbles
    return color,height,rough

def srgb(x):
    return np.where(x<.0031308,12.92*x,1.055*x**(1/2.4)-.055)

def output_tiles(out):
    import bpy
    from pathlib import Path
    out=Path(out)
    out.mkdir(parents=True,exist_ok=True)
    imgs={}
    for stem in ('turf','earth'):
        c,h,r=tile(stem)
        for key,pix in [('color',srgb(c)),('normal',normal(h)),('roughness',r)]:
            if pix.ndim==2:pix=np.repeat(pix[:,:,None],3,axis=2)
            im=bpy.data.images.new(stem+'_'+key,N,N,alpha=False)
            im.colorspace_settings.name='Non-Color'
            rgba=np.ones((N,N,4),np.float32);rgba[:,:,:3]=np.clip(pix,0,1)
            im.pixels.foreach_set(rgba.ravel())
            im.filepath_raw=str(out/(stem+'_'+key+'.png'));im.file_format='PNG';im.save()
            if key=='color':
                im.colorspace_settings.name='sRGB';im.reload()
            imgs[stem,key]=im
    return imgs

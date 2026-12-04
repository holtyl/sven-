"""Light, branching Norway-spruce silhouettes for the mobile farm scene."""
from math import cos, pi, sin
from random import Random


def make_needle_material(m, texture_out=None):
    """Return a Blender Material with original, directionally painted needles."""
    import bpy
    import numpy as np
    N = 256
    Y, X = (np.mgrid[:N,:N].astype(np.float32) + .5) / N
    rng = np.random.default_rng(49081)
    # Sugar-green warm tips, muted gold only in very small highlights.
    c = np.empty((N,N,3),np.float32)
    land = .832 + .045*np.sin(25*X + 17*Y) + .04*np.cos(49*X-21*Y) + .042*np.cos(55*Y+18*X)
    c[:] = land[:,:,None] * np.array([.114,.216,.102])
    depth = np.full((N,N),.46,np.float32)

    def segment(x,y,dx,dy,width,tone,depth_inc):
        t=np.clip(((X-x)*dx+(Y-y)*dy) / (dx*dx+dy*dy),0,1)
        ds=(X-x-dx*t)**2+(Y-y-dy*t)**2
        mask=np.exp(-ds / (width**2 * (.43 + .57*np.sin(np.pi*np.minimum(.94,t+.07))) ))
        c[:]=(1-mask[:,:,None]*.84)*c+mask[:,:,None]*.84*tone
        depth[:]=np.maximum(depth,.46+mask*depth_inc)

    ctl = (0.04 + .012*np.cos(X*14.5) + .005*np.sin(X*34)) + .45
    for k in range(44):
        x = (k+.7)/45
        y = float(ctl[128,min(N-1,int(x*N))])
        for sign in (-1, 1):
            dx=rng.uniform(.062,.124)
            dy=sign*rng.uniform(.134,.319) * (1-.28*x)
            wd=rng.uniform(.0046,.0077)
            brightness=rng.uniform(.72,1.16)
            # Shadow stroke then lit center; authentic growth toward the branch tip.
            segment(x-.005,y+sign*.007,dx,dy,wd*1.56,np.array([.045,.110,.059])*brightness,.041)
            segment(x,y,dx,dy,wd,np.array([.161,.277,.122])*brightness,.113)
            if k%3==0:
                segment(x+.025,y+dy*.38,dx*.60,dy*.58,wd*.44,np.array([.218,.343,.153])*brightness,.085)
    # A broken, quiet green-brown midrib connects the marks without a printed line.
    rib=np.exp(-((Y-ctl)/.017)**2) * (.38+.28*np.sin(X*57)**2)
    c[:]=(1-rib[:,:,None]*.34)*c+rib[:,:,None]*.34*np.array([.183,.192,.101])
    depth+=.055*rib
    c*=1+(.017*np.sin(171*X+119*Y)+.010*np.sin(281*X-237*Y))[:,:,None]
    Fy,Fx=np.gradient(depth)
    n=np.stack((-Fx*1.32,-Fy*1.32,np.ones_like(Fx)),axis=-1)
    n=n/np.linalg.norm(n,axis=2,keepdims=True)*.5+.5
    def pixels(name, values, linear=False):
        im=bpy.data.images.new(name,N,N,alpha=False)
        if linear:im.colorspace_settings.name='Non-Color'
        rgba=np.ones((N,N,4),np.float32);rgba[:,:,:3]=np.clip(values,0,1)
        im.pixels.foreach_set(rgba.ravel());im.update();im.pack()
        return im
    mat=bpy.data.materials.new('Norway spruce | swept green needle sprays')
    mat.diffuse_color=(.133,.224,.076,1)
    mat.use_nodes=True
    nt=mat.node_tree;p=nt.nodes.get('Principled BSDF')
    p.inputs['Roughness'].default_value=.91
    base=nt.nodes.new('ShaderNodeTexImage');base.image=pixels('Spruce needles | painted albedo',c)
    base.extension='REPEAT'
    light=nt.nodes.new('ShaderNodeVertexColor');light.layer_name='Patina'
    mix=nt.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1
    nt.links.new(base.outputs['Color'],mix.inputs[1]);nt.links.new(light.outputs['Color'],mix.inputs[2]);nt.links.new(mix.outputs[0],p.inputs['Base Color'])
    normal=nt.nodes.new('ShaderNodeTexImage');normal.image=pixels('Spruce needles | fine normal map',n,True)
    mapping=nt.nodes.new('ShaderNodeNormalMap');mapping.inputs['Strength'].default_value=.45
    nt.links.new(normal.outputs['Color'],mapping.inputs['Color']);nt.links.new(mapping.outputs['Normal'],p.inputs['Normal'])
    nt.links.new(mix.outputs[0],p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=.15
    if texture_out:
        from pathlib import Path
        from sven_terrain_maps import srgb
        for key,pix in [('color',srgb(c)),('normal',n),('roughness',np.repeat((.93-.28*(depth-.46))[:,:,None],3,axis=2))]:
            im=pixels('spruce_'+key,pix,True)
            im.filepath_raw=str(Path(texture_out)/('spruce_'+key+'.png'));im.file_format='PNG';im.save()
    return mat


def spruce(b, x, y, z, h, needle, bark, seed):
    rng = Random(seed)
    tau = 2 * pi
    phase = rng.uniform(0, tau)
    young = rng.random() < .42
    spread = rng.uniform(.80, .93) if young else rng.uniform(.99, 1.14)
    dx, dy = rng.uniform(-.056, .056), rng.uniform(-.046, .046)

    def stem(t):
        w = t * t + .12 * sin(pi * t)
        return x + h * dx * w, y + h * dy * w, z + h * t

    # Visible trunk stays in shade; woody top ends below the soft green leader.
    thickness = .80 if young else 1.0
    for a, c, ra, rc in ((0, .267, .024, .019), (.257, .57, .020, .010),
                         (.562, .853, .011, .0045)):
        b.stick(stem(a), stem(c), ra * h * thickness, rc * h * thickness, bark, .91, 7)

    # A narrow crown joins the wide sprays around the trunk. Radii become rapidly
    # smaller over the last third; secondary sprays fill in its outer contour.
    inner = [(.198, .032), (.326, .091), (.455, .098), (.588, .082),
             (.714, .072), (.814, .051), (.893, .034), (.967, .016)]
    rings = []
    for i, (t, radius) in enumerate(inner):
        sx, sy, sz = stem(t + (.023 if young and i < 4 else 0))
        ring = []
        for j in range(7):
            a = phase + (j + .17 * cos(i * 1.29)) * tau / 7
            r = radius * h * spread * rng.uniform(.80, 1.21)
            ring.append((sx + r * cos(a), sy + r * sin(a),
                         sz + h * rng.uniform(-.018,.018) * (1 - t)))
        rings.append(ring)
    for i, (lo, hi) in enumerate(zip(rings,rings[1:])):
        for j in range(7):
            k = (j + 1) % 7
            b.q([lo[j],lo[k],hi[k],hi[j]],needle,.72 + .019 * i + .027 * sin(i + j * 2.82),
                [(i*.31,j/7),(i*.31,(j+1)/7),((i+1)*.31,(j+1)/7),((i+1)*.31,j/7)])
    top = stem(1.008)
    for j in range(7):
        b.add([rings[-1][j],rings[-1][(j + 1) % 7],top],(0,1,2),needle,.921 + .038 * sin(j * 2.16))

    def branchlet(origin, reach, a, fall, brightness, wide):
        """A tapered spray, broad through the middle and split at both tips."""
        sx, sy, sz = origin
        ax, ay = cos(a), sin(a)
        bx, by = -ay, ax
        def P(u, v, k):
            return sx + reach * (u * ax + v * bx), sy + reach * (u * ay + v * by), sz + reach * (k + fall * u)
        root = P(0,0,0)
        mid = P(.49,.010,.048)
        left = P(.50,-wide,.008)
        right = P(.56,wide,-.010)
        ltip = P(.84,-wide * .49,-.032)
        rtip = P(.87,wide * .35,-.048)
        end = P(1.05,.045,.033)
        # UVs run base-to-tip along U; matched vertices align needles through both facets.
        geo = [(root,(0,.5)), (left,(.50,0)), (mid,(.49,.51)), (right,(.56,1)),
               (ltip,(.84,.23)), (rtip,(.87,.78)), (end,(1,.55))]
        for i,ids in enumerate(((0,1,2),(0,2,3),(1,4,2),(2,4,6),(2,6,5),(2,5,3))):
            b.add([geo[j][0] for j in ids],(0,1,2),needle,
                  brightness * (.92 + .029 * i),[geo[j][1] for j in ids])

    def main_spray(t, reach, a, slip, tone, branches, upper):
        root = stem(t)
        sx, sy, sz = root
        ax, ay = cos(a), sin(a)
        bx, by = -ay, ax
        bend = rng.uniform(-.17,.17)
        roll = rng.uniform(-.045,.031)
        width = rng.uniform(.86,1.14)
        # Main branches start slightly upward then arch downward; the bright tiny tips
        # gently lift. Midribs remain under green foliage rather than showing as sticks.
        def P(u, v, k):
            return (sx + reach * (u * ax + v * bx),
                    sy + reach * (u * ay + v * by),
                    sz + reach * (k + slip * u))
        rows=[]
        for j,(u,w,d) in enumerate(((.072,.069,.003),(.362,.209,.064),(.676,.184,-.054),(.848,.091,-.057))):
            u += rng.uniform(-.039,.039)
            bow = bend * u ** 1.4
            rows.append((P(u-.045,bow-w*width*rng.uniform(.77,1.15),d-.076+roll),
                         P(u,bow,d+.018),
                         P(u+.021,bow+w*width*rng.uniform(.81,1.17),d-.064-roll)))
        end=P(1.0,bend,-.014 if upper else -.029)
        for j,(lo,hi) in enumerate(zip(rows,rows[1:])):
            b.q([lo[0],hi[0],hi[1],lo[1]],needle,tone*(.87+.026*j),
                [(j/4,0),((j+1)/4,0),((j+1)/4,.5),(j/4,.5)])
            b.q([lo[1],hi[1],hi[2],lo[2]],needle,tone*(.984+.020*j),
                [(j/4,.5),((j+1)/4,.5),((j+1)/4,1),(j/4,1)])
        lo=rows[-1]
        b.add([lo[0],end,lo[1]],(0,1,2),needle,tone*.99,[(.75,0),(1,.50),(.75,.50)])
        b.add([lo[1],end,lo[2]],(0,1,2),needle,tone*1.037,[(.75,.50),(1,.50),(.75,1)])
        # Thin visible secondaries break the perimeter into three sweeping lobes
        # on selected branches. Every lobe physically starts on the main blade.
        for j in range(branches):
            s = (-1 if j % 2 else 1)
            if roll < 0:
                s = -s
            u = (.50 if j == 0 else .68) + rng.uniform(-.076,.066)
            root2=P(u,bend*u + s*.097,-.018 if j == 0 else -.066)
            side_angle = a + s * rng.uniform(.61,.96)
            branchlet(root2,reach * rng.uniform(.39,.56),side_angle,
                      rng.uniform(-.41,-.22) if not upper else rng.uniform(-.18,-.04),
                      min(1.07,tone*rng.uniform(1.04,1.13)),.225)

    # Reduced low tiers on seedlings, broader lower skirts on mature trees.
    tiers = [(.254,.259,5),(.366,.239,6),(.485,.208,6),(.599,.180,5),
             (.712,.137,5),(.817,.100,4),(.901,.061,3)]
    for i,(t,r,n) in enumerate(tiers):
        if i == 0 and young:
            t, r, n = .301, .242, 4
        angle = phase + 1.41 * i + rng.uniform(-.28,.28)
        for j in range(n):
            a=angle + (j + rng.uniform(-.21,.21)) * tau/n
            tt=t+rng.uniform(-.059,.053)*(1-t)
            reach=r*h*spread*rng.uniform(.80,1.14)
            tone=.788 + .028*i + rng.uniform(-.066,.048)
            branches=(2 if (j+i)%3!=1 else 1) if i<5 else (1 if (j+i)%2 else 0)
            slip=rng.uniform(-.25,-.065) if i<4 else rng.uniform(-.14,.044)
            main_spray(tt,reach,a,slip,tone,branches,i>4)
    # Small fresh sprigs beside the leader serve as a less artificial top cap.
    for j in range(4):
        branchlet(stem(.943 + rng.uniform(-.025,.013)),h*spread*rng.uniform(.032,.049),
                  phase+tau*j/4,rng.uniform(-.10,.035),rng.uniform(.944,1.028),.299)

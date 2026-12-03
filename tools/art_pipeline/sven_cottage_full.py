import bpy, math, random, json, numpy as np
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[2]; O=R/'assets/art-library/staging/sven-house/level1-full'; O.mkdir(parents=True,exist_ok=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
rng=random.Random(93); parts={}; group='structure'
def mat(name,kind,col):
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes.get('Principled BSDF');n.inputs['Roughness'].default_value=.88
    N=512;y,x=np.mgrid[0:N,0:N];g=np.random.default_rng(len(name)*97);noise=g.random((N,N))
    if kind=='wood':
        u=x+7*np.sin(y/53)+3*np.sin(y/17)
        for cx,cy in [(130,160),(370,380)]:
            u=u+18*np.exp(-((x-cx)/48)**2-((y-cy)/85)**2)
        h=.55+.16*np.sin(u*.29)+.09*np.sin(u*1.7)+.12*noise+.08*np.sin(y/70+x/40)
        h-=.26*(np.sin(u*.13)>.985)
    elif kind=='straw':
        u=x+2*np.sin(y/40)+np.sin(y/9)
        h=.54+.19*np.sin(u*1.8)+.10*np.sin(u*.42)+.14*noise+.08*np.sin(y/44+x/85)
    else:
        h=.55+.11*np.sin(x/17+y/29)+.09*np.sin(x/7-y/11)+.17*noise+.08*np.sin(x/67)
    h=np.clip(h,.12,.98)
    def img(suffix,a,linear=False):
        im=bpy.data.images.new(name+suffix,width=N,height=N)
        if linear:im.colorspace_settings.name='Non-Color'
        im.pixels.foreach_set(np.concatenate([a,np.ones((N,N,1))],axis=2).astype('float32').ravel());im.pack();return im
    t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=img('_color',np.clip(h[:,:,None]*np.array(col)[None,None,:],0,1));m.node_tree.links.new(t.outputs['Color'],n.inputs['Base Color'])
    dy,dx=np.gradient(h);normal=np.stack([-dx*2,-dy*2,np.ones_like(h)],axis=-1);normal/=np.linalg.norm(normal,axis=-1,keepdims=True)
    t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=img('_normal',normal*.5+.5,True);q=m.node_tree.nodes.new('ShaderNodeNormalMap');q.inputs['Strength'].default_value=.65;m.node_tree.links.new(t.outputs['Color'],q.inputs['Color']);m.node_tree.links.new(q.outputs['Normal'],n.inputs['Normal']);return m
wood=mat('Weathered pine','wood',(.48,.29,.15));dark=mat('Old oak','wood',(.29,.18,.10));straw=mat('Dense rye thatch','straw',(.68,.47,.23));stone=mat('Granite','stone',(.46,.44,.39));moss=mat('Moss','stone',(.22,.33,.09));iron=mat('Forged iron','stone',(.14,.13,.12));leaf=mat('Fern','stone',(.19,.35,.10))
def add(o,m):
    o.data.materials.append(m);parts.setdefault(group,[]).append(o);return o
def mesh(v,f,m,uvfn):
    me=bpy.data.meshes.new(group);me.from_pydata(v,[],f);me.update();o=bpy.data.objects.new(group,me);bpy.context.collection.objects.link(o);uv=me.uv_layers.new()
    for p in me.polygons:
        for i in p.loop_indices:uv.data[i].uv=uvfn(*me.vertices[me.loops[i].vertex_index].co)
    return add(o,m)
def box(p,d,m):
    bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=bpy.context.object;o.dimensions=d;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);return add(o,m)
def rod(a,b,r,m,n=8):
    a,b=Vector(a),Vector(b);v=b-a;bpy.ops.mesh.primitive_cylinder_add(vertices=n,radius=r,depth=v.length,location=(a+b)/2);o=bpy.context.object;o.rotation_euler=v.to_track_quat('Z','Y').to_euler();return add(o,m)
def rock(p,s,m):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1,location=p);o=bpy.context.object
    for v in o.data.vertices:v.co*=rng.uniform(.83,1.13)
    o.scale=s;return add(o,m)
w=2.8;d=3.8;base=.32;e=1.96;rise=1.24;W=1.72;D=2.16
group='foundation';box((0,0,.16),(w,d,.32),stone)
for side in [-1,1]:
    for j in range(10):rock((side*1.37,-1.8+j*.4,.17),(.23,.25,.20),stone)
    for j in range(8):rock((-1.26+j*.36,side*1.88,.17),(.24,.23,.20),stone)
group='walls';box((0,0,1.14),(2.66,3.66,1.64),dark)
for side in [-1,1]:
    for j in range(9):
        z=.40+j*.18
        rod((-1.52,side*1.9,z),(1.52,side*1.9,z),.108,wood)
        rod((side*1.4,-2.02,z+.045),(side*1.4,2.02,z+.045),.108,wood)
    # solid gable meets continuous roof underside
    mesh([(-1.4,side*1.9,e-.12),(1.4,side*1.9,e-.12),(0,side*1.9,e+rise)],[(0,1,2) if side<0 else (2,1,0)],dark,lambda x,y,z:(x*.7,z*.7))
    for j in range(6):
        z=e+j*.19;half=1.4*(1-j*.19/rise)
        rod((-half,side*1.91,z),(half,side*1.91,z),.105,wood)
group='roof'
def zroof(x):return e+rise*(1-abs(x)/W)
for side in [-1,1]:
    # continuous closed roof shell, with longitudinal irregularity rather than tile rows
    v=[];f=[];nx=16;ny=30
    for layer in [0,1]:
        for i in range(nx+1):
            t=i/nx
            for j in range(ny+1):
                y=-D+2*D*j/ny;x=side*W*t
                if i==nx:x+=side*.045*math.sin(j*2.3)
                z=zroof(x)+.14+.035*math.sin(j*1.7+t*13)+.022*math.sin(j*.51+t*25)-layer*.24
                v.append((x,y,z))
    stride=ny+1;off=(nx+1)*stride
    for i in range(nx):
        for j in range(ny):
            a=i*stride+j;q=(a,a+stride,a+stride+1,a+1);f.append(q);f.append(tuple(k+off for k in reversed(q)))
    for i in range(nx):
        for j in [0,ny]:
            a=i*stride+j;b=a+stride;f.append((a,b,b+off,a+off))
    for i in [0,nx]:
        for j in range(ny):
            a=i*stride+j;f.append((a,a+1,a+1+off,a+off))
    if side<0:f=[tuple(reversed(q)) for q in f]
    mesh(v,f,straw,lambda x,y,z:(y*1.7,abs(x)*.9))
    for j in range(45):
        y=-D+2*D*j/44
        rod((side*1.51,y,zroof(1.51)+.11),(side*(1.75+rng.uniform(-.035,.055)),y+.025,e-.055+rng.uniform(-.035,.035)),.018,straw,5)
    for y in [-1.98,1.98]:rod((0,y,e+rise-.04),(side*1.67,y,e-.04),.075,dark)
rod((0,-D,e+rise+.15),(0,D,e+rise+.15),.11,straw,10)
group='joinery'
for side in [-1,1]:
    for y in [-1.86,1.86]:
        rod((side*1.36,y,.31),(side*1.36,y,e),.105,dark)
    for y in [-1.5,-.5,.5,1.5]:rod((side*1.37,y,e-.18),(side*1.63,y,e-.02),.065,dark)
group='door'
box((0,-2.015,1.02),(.91,.13,1.43),dark)
for j in range(6):box((-.34+j*.136,-2.10,1.02),(.132,.09,1.34),wood)
for z in [.57,1.39]:
    box((0,-2.16,z),(.72,.035,.065),iron)
    for x in [-.29,.29]:rock((x,-2.19,z),(.025,.015,.025),iron)
for side in [-1,1]:
    box((side*.49,-2.08,1.05),(.18,.24,1.56),dark)
    for j in range(8):
        z=.62+j*.12
        rod((side*.49-.055,-2.21,z),(side*.49+.055,-2.21,z+.09),.012,wood,5)
box((0,-2.08,1.86),(1.17,.25,.17),dark)
rock((0,-2.12,.16),(.56,.34,.16),stone)
group='windows'
for side in [-1,1]:
    box((side*1.51,.65,1.23),(.14,.53,.49),dark)
    box((side*1.60,.65,1.23),(.025,.35,.32),iron)
    for y in [.43,.87]:box((side*1.62,y,1.23),(.13,.075,.49),wood)
    for z in [1.02,1.44]:box((side*1.62,.65,z),(.13,.52,.07),wood)
    box((side*1.63,.65,1.23),(.09,.045,.34),wood)
group='greenery'
for j in range(22):
    side=rng.choice([-1,1]);y=rng.uniform(-1.8,1.8)
    rock((side*1.51,y,.19),(.11,.13,.065),moss)
for side in [-1,1]:
    for j in range(4):
        x=side*1.52;y=-1.65+j*1.05
        for k in range(5):
            a=k*1.256;dx=math.cos(a)*.19;dy=math.sin(a)*.19
            mesh([(x,y,.04),(x+dx*.55-dy*.16,y+dy*.55+dx*.16,.19),(x+dx,y+dy,.28),(x+dx*.55+dy*.16,y+dy*.55-dx*.16,.19)],[(0,1,2,3),(3,2,1,0)],leaf,lambda x,y,z:(x,z))
group='smoke_vent'
for j in range(4):rock((.35,.75,2.94+j*.13),(.23,.24,.15),stone)
# Keep named modules in source and GLB for selective replacement.
counts={};objects=[]
for name,obs in parts.items():
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:o.select_set(True)
    bpy.context.view_layer.objects.active=obs[0];bpy.ops.object.join();o=bpy.context.object;o.name=name;o.data.calc_loop_triangles();counts[name]=len(o.data.loop_triangles);objects.append(o)
bpy.ops.object.select_all(action='DESELECT')
for o in objects:o.select_set(True)
bpy.ops.wm.save_as_mainfile(filepath=str(O/'house.blend'))
bpy.ops.export_scene.gltf(filepath=str(O/'house.glb'),export_format='GLB',use_selection=True)
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=32;scene.world.color=(.25,.25,.25)
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
for loc,power,size in [((4,-6,7),1300,4),((-4,-2,4),600,5),((2,5,6),950,4)]:
    bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.data.energy=power;o.data.size=size;aim(o,(0,0,1))
bpy.ops.object.camera_add();cam=bpy.context.object;scene.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=6.5
for view,loc,res in [('game',(7,-10,8),900),('game256',(7,-10,8),256),('front',(0,-12,3.5),900),('back',(-7,10,7),900)]:
    cam.location=loc;aim(cam,(0,0,1.55));scene.render.resolution_x=res;scene.render.resolution_y=res;scene.render.resolution_percentage=100;scene.render.filepath=str(O/(view+'.png'));bpy.ops.render.render(write_still=True)
(O/'qa.json').write_text(json.dumps(dict(modules=counts,triangles=sum(counts.values()),bytes=(O/'house.glb').stat().st_size,visual_qa='pending human review',runtime_qa='pending',budget_pass=sum(counts.values())<=12000 and (O/'house.glb').stat().st_size<=8000000),indent=2))

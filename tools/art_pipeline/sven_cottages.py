import bpy, math, random, json
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[2]
out=root/'assets/art-library/staging/sven-house/level1-four';out.mkdir(parents=True,exist_ok=True)
def material(name,color,tex):
    m=bpy.data.materials.new(name);m.use_nodes=True
    n=m.node_tree.nodes.get('Principled BSDF');n.inputs['Base Color'].default_value=(*color,1);n.inputs['Roughness'].default_value=.9
    for suffix,socket in [('color','Base Color'),('normal','Normal'),('roughness','Roughness')]:
        p=root/'assets/materials'/f'{tex}_{suffix}.png'
        if not p.exists():continue
        t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(p),check_existing=True)
        if suffix!='color':t.image.colorspace_settings.name='Non-Color'
        if suffix=='normal':
            q=m.node_tree.nodes.new('ShaderNodeNormalMap');q.inputs['Strength'].default_value=.55;m.node_tree.links.new(t.outputs['Color'],q.inputs['Color']);m.node_tree.links.new(q.outputs['Normal'],n.inputs[socket])
        else:m.node_tree.links.new(t.outputs['Color'],n.inputs[socket])
    return m
wood=material('Oak',(.24,.13,.065),'wood_oak');dark=material('Weathered timber',(.12,.075,.04),'wood_dark');stone=material('Fieldstone',(.29,.28,.24),'stone');iron=material('Iron',(.07,.065,.06),'iron')
straw=[material('Thatch '+str(i),c,'thatch') for i,c in enumerate([(.32,.22,.09),(.43,.30,.13),(.51,.37,.17),(.38,.27,.12),(.58,.43,.21)])]
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
report=[]
for idx,(name,w,d,h,rise,logs,porch) in enumerate([('A_riverwood',2.7,3.6,1.65,1.35,True,False),('B_longhouse',2.5,4.5,1.48,1.12,False,False),('C_croft',3.05,3.15,1.58,1.48,True,True),('D_coastal',2.65,3.8,1.75,1.1,False,True)]):
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
    rng=random.Random(110+idx);parts=[]
    def finish(o,m):o.data.materials.append(m);parts.append(o);return o
    def box(p,dims,m,bevel=0):
        bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=bpy.context.object;o.dimensions=dims;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        if bevel:
            mod=o.modifiers.new('worn','BEVEL');mod.width=bevel;mod.segments=1;bpy.ops.object.modifier_apply(modifier=mod.name)
        return finish(o,m)
    def beam(a,b,r,m,n=7):
        a,b=Vector(a),Vector(b);v=b-a;bpy.ops.mesh.primitive_cylinder_add(vertices=n,radius=r,depth=v.length,location=(a+b)/2);o=bpy.context.object;o.rotation_euler=v.to_track_quat('Z','Y').to_euler();return finish(o,m)
    def mesh(v,f,m):
        me=bpy.data.meshes.new('surface');me.from_pydata(v,[],f);me.update();o=bpy.data.objects.new('surface',me);bpy.context.collection.objects.link(o);finish(o,m);uv=me.uv_layers.new()
        for p in me.polygons:
            for i in p.loop_indices:
                x,y,z=me.vertices[me.loops[i].vertex_index].co;uv.data[i].uv=(y*.7+x*.3,z*.7+x*.4)
        return o
    base=.24;e=base+h
    box((0,0,base+h/2),(w-.12,d-.12,h),dark)
    for s in [-1,1]:
        for axis,L in [(0,w),(1,d)]:
            n=round(L/.32)
            for j in range(n):
                t=-L/2+(j+.5)*L/n
                p=(t,s*d/2,.12) if axis==0 else (s*w/2,t,.12)
                dims=(L/n-.015,.26,.23) if axis==0 else (.26,L/n-.015,.23)
                o=box(p,dims,stone,.035);o.rotation_euler.z=rng.uniform(-.07,.07)
        if logs:
            for j in range(round(h/.19)):
                z=base+.10+j*.19
                beam((-w/2-.09,s*d/2,z),(w/2+.09,s*d/2,z),.102,wood)
                beam((s*w/2,-d/2-.09,z+.04),(s*w/2,d/2+.09,z+.04),.102,wood)
        else:
            for axis,L in [(0,w),(1,d)]:
                n=round(L/.17)
                for j in range(n):
                    t=-L/2+(j+.5)*L/n
                    p=(t,s*d/2,base+h/2) if axis==0 else (s*w/2,t,base+h/2)
                    dims=(L/n-.012,.12,h) if axis==0 else (.12,L/n-.012,h)
                    box(p,dims,wood,.006)
        for x in [-w/2,w/2]:
            box((x,s*d/2,base+h/2),(.19,.19,h+.08),dark,.018)
        mesh([(-w/2,s*d/2,e),(w/2,s*d/2,e),(0,s*d/2,e+rise)],[(0,1,2) if s<0 else (2,1,0)],wood)
    W=w/2+.28;D=d/2+.29
    # Straight, heavy thatch slopes; overlapping strips with ragged eaves.
    for s in [-1,1]:
        def pt(t,y,off=0):return (s*W*t,y,e+rise*(1-t)+off)
        for row in range(6):
            a=row/6;b=min(1,(row+1)/6+.045)
            n=round(2*D/.16)
            for j in range(n):
                l=-D+j*2*D/n;r=-D+(j+1)*2*D/n
                v=[pt(a,l,.09),pt(b,l,.11+rng.uniform(-.025,.025)),pt(b,r,.11+rng.uniform(-.025,.025)),pt(a,r,.09)]
                v += [(x,y,z-.13) for x,y,z in v]
                f=[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]
                if s<0:f=[tuple(reversed(q)) for q in f]
                mesh(v,f,rng.choice(straw))
        for y in [-D,D]:
            beam((0,y,e+rise+.09),(s*W,y,e+.03),.075,dark)
    beam((0,-D,e+rise+.12),(0,D,e+rise+.12),.09,straw[0],8)
    y=-d/2-.105
    box((0,y,.88),(.72,.11,1.32),dark)
    for j in range(5):box((-.27+j*.135,y-.07,.88),(.125,.06,1.23),wood,.006)
    for z in [.55,1.22]:box((0,y-.12,z),(.64,.045,.085),iron)
    for s in [-1,1]:
        box((s*.42,y-.03,.93),(.14,.19,1.45),dark,.018)
        for j in range(3):
            o=box((s*.42,y-.135,1.25+j*.08),(.085,.025,.025),wood);o.rotation_euler.y=(-1)**j*.65
    box((0,y-.03,1.66),(.98,.20,.15),dark,.02)
    box((0,y-.20,.12),(.91,.48,.22),stone,.035)
    for x,yy in [(.88,y),(-.88,d/2+.10)]:
        sign=-1 if yy<0 else 1
        box((x,yy,1.13),(.42,.12,.45),dark,.012)
        box((x,yy+sign*.075,1.13),(.27,.025,.30),iron)
        box((x,yy+sign*.095,1.13),(.035,.04,.32),wood)
    if porch:
        for s in [-1,1]:beam((s*.57,y-.63,.15),(s*.57,y-.63,1.74),.075,dark)
        o=box((0,y-.37,1.83),(1.4,.85,.15),wood);o.rotation_euler.x=.16
    # Low smoke vent, no ornate chimney.
    box((-.35,.65,e+rise-.15),(.32,.32,.62),stone,.025)
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts:o.select_set(True)
    bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();o=bpy.context.object;o.name=name;bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    o.data.calc_loop_triangles();tris=len(o.data.loop_triangles)
    folder=out/name;folder.mkdir(exist_ok=True);p=folder/'house.glb'
    bpy.ops.export_scene.gltf(filepath=str(p),export_format='GLB',use_selection=True)
    report.append(dict(name=name,triangles=tris,bytes=p.stat().st_size,budget_pass=tris<=12000 and p.stat().st_size<=8000000))
    scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=24;scene.world.color=(.23,.23,.23)
    for loc,power,size in [((3,-5,7),1500,5),((-4,-1,4),850,4),((2,5,6),1200,4)]:
        bpy.ops.object.light_add(type='AREA',location=loc);l=bpy.context.object;l.data.energy=power;l.data.size=size;aim(l,(0,0,1))
    bpy.ops.object.camera_add();cam=bpy.context.object;scene.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=6.8
    scene.render.resolution_x=800;scene.render.resolution_y=800;scene.render.resolution_percentage=100
    for view,loc in [('game',(7,-10,8)),('front',(0,-12,3.5)),('back',(-7,10,7))]:
        cam.location=loc;aim(cam,(0,0,1.5));scene.render.filepath=str(folder/(view+'.png'));bpy.ops.render.render(write_still=True)
(out/'qa.json').write_text(json.dumps(report,indent=2))

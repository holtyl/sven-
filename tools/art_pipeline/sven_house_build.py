import bpy, math, sys, os
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sven_house_structure import build_structure
from sven_house_roof import build_roof
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
root=Path(__file__).resolve().parents[2]
out=root/'assets/art-library/staging/sven-house/chatgpt-v1';out.mkdir(parents=True,exist_ok=True)
def mat(name,color,texture=None):
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
    n=m.node_tree.nodes.get('Principled BSDF');n.inputs['Base Color'].default_value=(*color,1);n.inputs['Roughness'].default_value=.85
    if texture:
        for suffix,socket in [('color','Base Color'),('roughness','Roughness'),('normal','Normal')]:
            p=root/'assets/materials'/f'{texture}_{suffix}.png'
            if not p.exists():continue
            t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(p),check_existing=True)
            if suffix!='color':t.image.colorspace_settings.name='Non-Color'
            if suffix=='normal':
                q=m.node_tree.nodes.new('ShaderNodeNormalMap');q.inputs['Strength'].default_value=.45;m.node_tree.links.new(t.outputs['Color'],q.inputs['Color']);m.node_tree.links.new(q.outputs['Normal'],n.inputs[socket])
            else:m.node_tree.links.new(t.outputs['Color'],n.inputs[socket])
    return m
wood=mat('Weathered oak',(.32,.19,.09),'wood_oak');dark=mat('Dark carved timber',(.15,.08,.04),'wood_dark');stone=mat('Rough stone',(.31,.30,.26),'stone');roof=mat('Split shingles',(.22,.12,.06),'roof_shingles');glass=mat('Amber window',(.48,.29,.10))
objects=build_structure(dict(wood=wood,dark=dark,stone=stone))
for w,d,e,r,c in [(2.75,3.25,2.2,1.48,(0,0,0)),(2.05,1.7,1.57,.88,(1.45,.58,0)),(1.25,.95,1.83,.44,(.35,-2.3,0))]:
    objects+=build_roof(w,d,e,r,[roof],c)
def cube(p,d,m):
    bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=bpy.context.object;o.dimensions=d;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m);objects.append(o)
def gable(w,d,e,r,x,y):
    for s in [-1,1]:
        verts=[(x-w/2,y+s*d/2,e),(x+w/2,y+s*d/2,e),(x,y+s*d/2,e+r)]
        mesh=bpy.data.meshes.new('gable');mesh.from_pydata(verts,[],[(0,1,2)] if s==-1 else [(2,1,0)]);mesh.update();o=bpy.data.objects.new('gable',mesh);bpy.context.collection.objects.link(o);o.data.materials.append(wood);objects.append(o)
        bpy.context.view_layer.objects.active=o;o.select_set(True)
        uv=mesh.uv_layers.new(); 
        for i,l in enumerate(mesh.loops):
            v=mesh.vertices[l.vertex_index].co;uv.data[i].uv=(v.x,v.z)
        o.select_set(False)
gable(2.75,3.25,2.2,1.48,0,0);gable(2.05,1.7,1.57,.88,1.45,.58)
for x,y,z in [(-.82,-1.76,1.17),(.72,1.76,1.17)]:
    cube((x,y,z),(.65,.13,.72),dark);cube((x,y+(-.08 if y<0 else .08),z),(.48,.04,.55),glass)
    cube((x,y+(-.11 if y<0 else .11),z),(.045,.04,.59),dark)
    cube((x,y+(-.11 if y<0 else .11),z),(.52,.04,.045),dark)
bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=.27,depth=.09,location=(0,-1.69,2.85),rotation=(math.pi/2,0,0));o=bpy.context.object;o.data.materials.append(glass);objects.append(o)
bpy.ops.mesh.primitive_torus_add(major_segments=24,minor_segments=6,major_radius=.29,minor_radius=.045,location=(0,-1.75,2.85),rotation=(math.pi/2,0,0));o=bpy.context.object;o.data.materials.append(dark);objects.append(o)
bpy.ops.object.select_all(action='DESELECT')
for o in objects:o.select_set(True)
bpy.context.view_layer.objects.active=objects[0];bpy.ops.object.join();house=bpy.context.object;house.name='Sven_House'
bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
bpy.ops.export_scene.gltf(filepath=str(out/'sven_house.glb'),export_format='GLB',use_selection=True)
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=24
scene.world.color=(.24,.24,.24)
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
for p,power,size in [((2,-5,8),1800,5),((-5,1,5),1100,4),((3,5,6),1500,4)]:
    bpy.ops.object.light_add(type='AREA',location=p);o=bpy.context.object;o.data.energy=power;o.data.shape='DISK';o.data.size=size;aim(o,(0,0,1.5))
bpy.ops.object.camera_add();cam=bpy.context.object;scene.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=7.5
scene.render.resolution_x=900;scene.render.resolution_y=900;scene.render.resolution_percentage=100
for name,p in [('game',(7,-10,8)),('back',(-7,10,7)),('front',(0,-12,4))]:
    cam.location=p;aim(cam,(.4,-.3,1.9));scene.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True)

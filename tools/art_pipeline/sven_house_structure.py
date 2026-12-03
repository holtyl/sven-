import bpy, math, random
from mathutils import Vector
def build_structure(materials, seed=83):
    rng=random.Random(seed); out=[]
    def finish(o,mat,name):
        o.name=name; o.data.materials.append(mat); out.append(o); return o
    def box(p,d,mat,name,bevel=.015):
        bpy.ops.mesh.primitive_cube_add(size=1,location=p); o=bpy.context.object; o.dimensions=d
        bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        if bevel:
            m=o.modifiers.new('Worn edges','BEVEL');m.width=bevel;m.segments=1
            bpy.ops.object.modifier_apply(modifier=m.name)
        return finish(o,mat,name)
    def beam(a,b,r,mat,name='hewn timber',sides=8):
        a,b=Vector(a),Vector(b);v=b-a
        bpy.ops.mesh.primitive_cylinder_add(vertices=sides,radius=r,depth=v.length,location=(a+b)/2)
        o=bpy.context.object;o.rotation_euler=v.to_track_quat('Z','Y').to_euler()
        return finish(o,mat,name)
    wood=materials['wood']; dark=materials['dark']; stone=materials['stone']
    def wing(x,y,w,d,h):
        for side in (-1,1):
            for i in range(8):
                xx=x-w/2+(i+.5)*w/8
                box((xx,y+side*d/2,.16),(w/8-.012,.23,.32+rng.uniform(-.025,.025)),stone,'foundation stone')
            for i in range(7):
                yy=y-d/2+(i+.5)*d/7
                box((x+side*w/2,yy,.16),(.23,d/7-.012,.32),stone,'foundation stone')
        box((x,y,.32+h/2),(w-.13,d-.13,h),dark,'wall core',0)
        for i in range(round(h/.21)):
            z=.42+i*.21
            for s in (-1,1):
                beam((x-w/2-.12,y+s*d/2,z),(x+w/2+.12,y+s*d/2,z+rng.uniform(-.012,.012)),.115,wood,'horizontal log')
                beam((x+s*w/2,y-d/2-.12,z+.055),(x+s*w/2,y+d/2+.12,z+.055),.115,wood,'cross log')
    wing(0,0,2.75,3.25,1.83)
    wing(1.45,.58,2.05,1.7,1.2)
    for i in range(6):
        box((.35-.28+i*.112,-1.75,.96),(.105,.09,1.28),wood,'door plank')
    for z in (.53,1.34):
        box((.35,-1.82,z),(.71,.08,.10),dark,'door brace')
    for s in (-1,1):
        beam((.35+s*.59,-2.65,.28),(.35+s*.59,-2.65,1.84),.085,dark,'porch post')
        beam((.35+s*.59,-2.65,1.4),(.35+s*.25,-2.65,1.84),.055,dark,'porch brace')
    box((.35,-2.18,.24),(1.35,1.05,.18),wood,'porch deck')
    for i in range(3):
        box((.35,-2.92+i*.16,.06+i*.07),(1.25,.27,.12),stone,'entry step')
    box((0,-1.94,2.28),(1.3,.65,.14),wood,'balcony deck')
    for i in range(7):
        x=-.57+i*.19
        beam((x,-2.24,2.32),(x,-2.24,2.73),.029,dark,'baluster')
    beam((-.65,-2.24,2.73),(.65,-2.24,2.73),.05,dark,'balcony rail')
    for s in (-1,1):
        beam((s*.57,-2.17,2.22),(s*.57,-1.65,1.75),.06,dark,'balcony support')
    for i in range(8):
        z=2.45+(i+.5)*.19
        box((-.77,.35,z),(.43,.43,.18),stone,'chimney course')
    box((-.77,.35,4.02),(.56,.56,.09),stone,'chimney cap')
    return out

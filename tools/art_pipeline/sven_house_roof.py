"""Shared Blender roof component for Sven house. Z up, front -Y.
Import build_roof into house generator; returns meshes for final join/export.
"""
import bpy, math, random
from mathutils import Vector
def roof_surface_height(t, eave, rise):
    """Shared curved shingle profile, also used by the mobile atlas builder."""
    return eave + rise * max(0, 1 - t)**1.32 + .065 * t**6

def build_roof(width, depth, eave, rise, materials, center=(0,0,0), seed=71):
    rng=random.Random(seed)
    objects=[]
    def mesh(name, verts, faces, mat):
        m=bpy.data.meshes.new(name); m.from_pydata([tuple(Vector(v)+Vector(center)) for v in verts],[],faces); m.update()
        o=bpy.data.objects.new(name,m); bpy.context.collection.objects.link(o); o.data.materials.append(mat); objects.append(o)
        uv=m.uv_layers.new(name='UVMap')
        for p in m.polygons:
            for i in p.loop_indices:
                v=m.vertices[m.loops[i].vertex_index].co
                uv.data[i].uv=(v.y*1.8,(v.x+v.z)*1.8)
        return o
    W=width/2+.22; D=depth/2+.25
    def pos(s,t,y,offset=0):
        return (s*W*t,y,roof_surface_height(t,eave,rise)+offset)
    for s in (-1,1):
        for row in range(8):
            a=row/8; b=min(1,(row+1)/8+.035)
            mesh('roof substrate',[pos(s,a,-D,-.04),pos(s,b,-D,-.04),pos(s,b,D,-.04),pos(s,a,D,-.04)],[(0,1,2,3) if s==1 else (3,2,1,0)],materials[0])
            n=max(5,round(2*D/.23))
            cuts=[-D]+[-D+2*D*(j+(0.35 if row%2 else 0))/n for j in range(1,n)]+[D]
            for l,r in zip(cuts,cuts[1:]):
                l+=.007;r-=.007
                z=rng.uniform(.005,.022)
                v=[pos(s,a,l,z),pos(s,b,l,z+.015),pos(s,b,r,z+.015),pos(s,a,r,z)]
                v += [(x,y,h-.035) for x,y,h in v]
                f=[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]
                if s==-1:f=[tuple(reversed(q)) for q in f]
                mesh('split cedar shingle',v,f,rng.choice(materials))
    return objects

"""Blend the short v06 meadow and the longer v05 verge within the same mesh budget."""
from pathlib import Path
import sys
s=Path(sys.argv[1]).read_text()
a=s.index('// Quiet short grass on a jittered');b=s.index('// Ground contact shadows:',a)
old=s[a:b]
new=old.replace('// Quiet short grass on a jittered regular lattice; no isolated patches or shadow-speckles.',
                '// Continuous meadow with graduated taller blades along paths and the forest edge.')
new=new.replace('const step=mobile?1.12:.92','const step=mobile?1.02:.87')
new=new.replace('  const posture=.74+.34*shape;', '''  const fade=(v,a,b)=>{let k=Math.max(0,Math.min(1,(v-a)/(b-a)));return k*k*(3-2*k)};
  const roadDist=dist(x,z,-10.5,2.02,9.2,1.88)-.65;
  const verge=fade(roadDist,.06,.30)*(1-fade(roadDist,.63,1.53));
  const treeMargin=Math.min(dist(x,z,-9.7,-3.04,-4.7,-3.8),dist(x,z,-4.7,-3.8,-1.4,-5.31),
    dist(x,z,-1.4,-5.31,4.25,-4.83),dist(x,z,4.25,-4.83,8.6,-2.95));
  const forest=1-fade(treeMargin,.26,2.22);
  const clearance=fade(Math.hypot(x+1.98,z-2.6),.47,1.05)*fade(Math.hypot(x-2.45,z-.65),.75,1.65);
  const fringe=Math.max(verge*.90,forest*.91)*clearance*(.79+.11*Math.sin(x*.92-z*.73)+.07*Math.cos(x*1.28+z*.51));
  const posture=.78+.31*shape;''')
new=new.replace('ob.scale.set(posture*(.94+.08*glint),posture,posture);','ob.scale.set(posture*(.99+.08*glint+.29*fringe),posture*(1.04+1.25*fringe),posture*(1+.18*fringe));')
new=new.replace('tone.lerpColors(muted,lit,.46+.13*outer+.14*(glint-.5));','tone.lerpColors(muted,lit,.42+.13*outer+.11*fringe+.12*(glint-.5));')
assert old!=new
s=s[:a]+new+s[b:]
s=s.replace('ТЕСТ ГРАФИКИ · 06','ТЕСТ ГРАФИКИ · 07').replace('farm-2d.js?v=6','farm-2d.js?v=7').replace("'v18-visual-06'","'v18-visual-07'")
Path(sys.argv[2]).write_text(s)

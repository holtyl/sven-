"""Copy North Meadow Blender outputs into the browser's static assets."""
from pathlib import Path
from sys import argv
from PIL import Image

source,out=map(Path,argv[1:3])
out.mkdir(parents=True,exist_ok=True)
for p in sorted(source.glob('*.png')):
    im=Image.open(p).convert('RGB')
    # Keep browser normals at 256px; the 512px originals are reproducible.
    lossless=p.stem.endswith('_normal')
    if lossless and im.width>256:im=im.resize((256,256),Image.Resampling.BOX)
    im.save(out/(p.stem+'.webp'),lossless=lossless,quality=88 if not lossless else 85,method=6)

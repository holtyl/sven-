# Visual 06: Integrated field and even meadow
- One continuous bevelled ploughed surface replaces the separated strips. 20×9 evenly spaced wheat roots across 15 unchanged logical plots. No gameplay/timer changes; y-sorted sprites hold a consistent height across rows.
- Replaced meadow islands with a new stratified short-grass layer, an even turf palette, subdued small plants and the same spruce shapes/material from 05. Grass extends softly past the camera to avoid corner seams.
- The 2D scene is one baked JPEG plus the existing lightweight crop canvas. 390 px automated input/cycle/idle test; raster composition confirmed all 180 wheat positions, sprite depth and bounded caching. Node startup smoke uses real Three geometry/math plus a renderer stub: no physical iPhone or GPU verification.
- Rebuild with `tools/art_pipeline/visual_v18_preview.py` and the scene GLB. The 05 and 06 WebGL patch scripts can be applied sequentially to the 04 entry point.

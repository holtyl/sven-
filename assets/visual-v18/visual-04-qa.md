# Visual 04: ground, wheat, spruce
- Five rounded raised tilled strips, four raised planting ridges per strip. Existing 5×3 touch plots and 30-second cycle preserved; projected wheat roots follow bed height.
- Baked meadow has low foreground banks, stone/heather clumps, wide meadow leaves and fern pinnae. Spruce adds tapered differently proportioned crowns, sweeps of branchlets and subtle variations at the tips.
- Canvas uses one painted scene plus cached transparent wheat tufts, depth-sorted at their stem roots. Four stages, no idle redraws.
- WebGL gets corresponding strip geometry, more distinct spruce forms, the same mobile triangle count and no change to input/growth timers.
- Checked: Blender render at 1000×1190, visible sow in browser in forced 2D, automated 390px smoke for sow/harvest, bounds, zoom/home and idle behavior. Actual Three.js CPU-side startup and geometry passed with a renderer stub. Physical iPhone and real GPU WebGL were not tested.
- To regenerate the baked layer, point SVEN_HOUSE_GLB at the scene house and SVEN_VISUAL_OUT at assets/visual-v18 and invoke Blender background mode with tools/art_pipeline/visual_v18_preview.py.

# Sven's house: grounded hybrid

Candidate only. The house used by `v19.html` is unchanged. This revision continues the A+B hybrid under `../mimir-hybrid/`.

| Review point | Change | Evidence |
| --- | --- | --- |
| Foundation looked suspended | Extended the plinth horizontally, not upward. The lower course intersects the terrain along all four elevations. Finished door sill and wall/roof datapoints are unchanged. | game.jpg, back.jpg, joinery.jpg |
| Isolated column stones | Round posts sit at the building corners on pads keyed into the plinth. The upper ends meet continuous eave beams and short rafter ends under the roof. Carved ornament remains on the entry side. | game.jpg, back.jpg, joinery.jpg |
| Stone steps | Three horizontal wooden treads progressively meet the old wooden sill. Two timber stringers and a low apron lead into the dirt path. | joinery.jpg |
| Setting | Rough meadow, contact shadows and a packed earth path. The review terrain is a render-only object, not part of the GLB. This is not a screenshot from the game. | game.jpg |
| Smoke vent looked like a bump | Built a wider, taller stone stack with four courses, a hollow shaft open down to the roof, and no lid. | game.jpg, back.jpg, chimney.jpg |

**Placement:** mesh datum is z=0; target grade in the Blender source is z=+0.078 m (GLB Y=+0.078 m). In a scene with ground level at zero, place the GLB origin 0.078 m below ground before making any scale adjustment. Do not apply both offsets. The terrain used for review varies slightly around that grade.

**Technical checks:** single GLB mesh, under 12,000 triangles, 11 embedded maps; exported and re-imported in Blender for all three renders. Vertical rays through the GLB opening confirmed a clear depth of at least 0.428 m down to the roof. No browser, device or in-game integration test was performed.

From repository root:
```sh
SVEN_SAMPLES=64 blender -b -t 12 --python-exit-code 1 --python tools/art_pipeline/mimir_log_grounded.py
```

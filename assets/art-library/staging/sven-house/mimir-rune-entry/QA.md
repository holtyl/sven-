# Pre-delivery art QA

Inspect the exported and re-imported asset, not the Blender working scene. Compare a gameplay-like view, the back, the opposite front corner, and close views of each affected joint. Repair visual blockers and repeat before asking for art direction. Test in-engine and on device as a separate integration gate. Do not treat renders as frames from the live game.

| Check | Result | Evidence |
| --- | --- | --- |
| House, corners, doorstep and near ground | Reviewed | The broader masonry meets the terrain; the corner posts sit on the same foundation; three treads lead to the door. See game.jpg, opposite.jpg and joinery.jpg. |
| Chimney placement and hollow shaft | Pass | Visible stone joint on the near roof slope; no detached collar in the close-up. Re-imported GLB tests unobstructed down to the roof, 0.404 m. |
| Firewood | Pass | Separate sleepers with more than 0.10 m of horizontal clearance from the masonry. |
| Door trim and marks | Pass | Both jambs and the lintel have a separate padded UV island on the same atlas; no overlapping decals. Probe rays hit the three carved faces and the unchanged door leaf. |
| Recessed windows | Fixed during review | Black corner artifacts: widened the inset stiles and butt-joined the rails so their front faces no longer overlap. Four GLB probes now hit wooden joins on the entrance-side window. |
| Export | Pass | Re-imported GLB: 1 mesh, 11,982 triangles, no degenerate triangles or non-finite positions. |
| Live game and iPhone | Not tested | No replacement in the live build. |

After generating the house and rendering the optional opposite view with `SVEN_QA_VIEWS=1`, run `blender -b --python-exit-code 1 --python tools/art_pipeline/mimir_house_preflight.py` to reproduce the probe results.

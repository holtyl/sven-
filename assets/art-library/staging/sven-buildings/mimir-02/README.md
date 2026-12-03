# Nordic exteriors 02: corrective review

Staging-only replacement candidates, retaining `mimir-01` as the rejected comparison. The live game, camera and the established house of Sven are not changed. No detailed residential interiors.

| Review item | Corrective change |
| --- | --- |
| Roofs read as two materials | Replaced layered air pockets with one continuous UV surface per gable. Same straw material on both slopes, varied fibres and eave silhouette. Skins and closed ridge details are built geometry, not painted dark gaps. The dairy, forge and carpentry canopies share the straw material of their respective main roofs. |
| Doors stuck out; black gap over each lintel | Cut partial courses to the actual opening rather than removing the full log. Fitted vertical sides and lintels to the hole, sank the leaves behind the outer wall face, and placed narrow ironwork on recessed wood. Probed leaf and lintel in the re-imported GLBs. |
| Fisherman rack and steps | Two planted uprights, lashings and a taut net; removed stray braces. Fitted deck clearance, recessed repairs, rope, fish crate and a scored plank. |
| Seaside window and stone | Replaced fake boarded window with a cut opening, recessed frame, cross-bracing and open shutters. Reverted to continuous even stonework around the entire house. Added a working lee canopy and wood/rope details. |
| Animal gate | Separate planked, diagonal-braced gate leaf with two fitted hinge knuckles and latch. Added protected feed and scattered straw on the ground rather than in a line. |
| Hunter and thresholds | Redesigned compact woodshed, herb hook, drying frame, weathering and ornament. Removed duplicate tread and adjusted wood/stone fit. |
| Dairy, smithy, carpentry and shipbuilding | Different sections, foreground work props, planted feet, herbs and weathering. Hollow stove stacks seat into their roofs. Shipyard retains its open berth, with lashings, stock and attached pegs. |
| Richness without a modeled interior | Purposeful exterior props, local moss and tired timber, not indiscriminate decoration. |

## Verification

From repository root run:
```sh
SVEN_SAMPLES=30 blender -b -t 16 --python-exit-code 1 --python tools/art_pipeline/mimir_buildings.py
```
All building meshes were exported and re-imported; manifest includes triangle counts, SHA-256, material probes on both sides of each kit-built gable, and geometry probes through nine points of each enclosed front door leaf plus the lintel. The original per-prop loader smoke test also validates these exports with Three r160 and decodes embedded texture images. Inspected gameplay-style, reverse and lower exterior angles for each building. No WebGL frame, iPhone or gameplay testing. Target grade remains +0.075 m local GLB Y; review ground is excluded from the model.

# Farm props 02: dairy, textile tools and an early-style beehive

12 distinct environment asset roles. This is a staging-only increment; no changes to the house, camera, game code, runtime, or approved library.

| ID | Physical design |
| --- | --- |
| B01 | Upright wooden churn, plunge rod with two-hand grip, three iron bands. |
| B02 | Weighted lever press with pivot, cord, hanging stone, a basket for the curd, and a pressure board. |
| B03 | Handled curd sieve, with individually modelled crossed rods and a visible open mesh in the bottom. |
| B04 | Low slatted air-drain rack for a cheese wheel, unlike a tray with a solid bottom. |
| B05 | Hand-held butter form with actual recessed cavity and a restrained incision at the bottom. |
| B06 | Coiled straw skep with recessed entrance and projecting landing board. |
| B07 | Hand spindle with wool wrap and stone whorl; laid on its side for reference renders. |
| B08 | Free-standing distaff with caged wool head and lashing on a stable wooden stand. |
| B09 | Upright warp-weighted loom; fabric, hanging threads, clay weights, timber stretchers and feet. |
| B10 | Wool comb with a handle and three rows of iron teeth. |
| B11 | Lidded needle case, grey stone-toned body, wood lid, two leather bindings and a cord loop. |
| B12 | Separate storage stand holding five hanging loom weights ready to install. |

Run from the repository root:
```sh
SVEN_SAMPLES=28 blender -b -t 16 --python-exit-code 1 --python tools/art_pipeline/mimir_farm_workshop.py
```

## QA

One mesh per GLB; embedded color and normal maps; re-imported for rendering. No degenerate triangles. Solid measured grade pivot, props under the project's 1,500 triangle and 2.5 MB limits. Individual front/rear inspection and a consistent-scale view. During review, seated the draining rack's slats fully on its supports and re-centered the spindle on its side. Inspect `front.jpg`, `rear.jpg`, `scale-check.jpg`, and the per-asset manifest. Three.js loader test is recorded separately; it does not test game integration, a browser frame, or an iPhone.

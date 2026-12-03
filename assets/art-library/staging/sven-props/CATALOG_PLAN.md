# Каталог окружения: цель 520 разных предметов

Only a distinct gameplay/world role plus a distinguishable silhouette increases the unique count. A new paint, weather stage, size, tint, or PBR channel does not. A remake of a V7 object is tracked as a replacement, not double-counted. A category budget is a planning target, not a delivery claim.

| Domain | Unique role target | Examples for next passes (not yet produced) |
| --- | ---: | --- |
| Household, storage & furniture | 60 | Firewood sling, serving tray with hand grips, wall key rack, flour hopper |
| Kitchen, preserving & wells | 60 | Butter churn, milk strainer, cheese press, brine skimmer |
| Fields, gardens & harvest | 60 | Seed dibber, harvest gauge, field marker, trellis join |
| Yards, animals & dairying | 50 | Chick feeder, nesting box, salt-lick post, removable hurdle |
| Textiles, leather & clotheslines | 55 | Drop spindle, loom weights, carding comb, hide-stretch frame |
| Workshop & timber yard | 65 | Shaving horse, carpenter's gauge, stave mould, froe bench |
| Fishing & shoreline | 65 | Fish creel, net shuttle, curing slats, oarlock stand |
| Trade, roads & carts | 50 | Counterweight scales, tally board, hitch block, road marker |
| Landscape, wayfinding & services | 55 | Drain cover, small gate stop, boundary cairn subtype with a different role only, embankment cap |
| Total | 520 | Existing V7 candidates need individual QC before inclusion. |

## Gate for each batch

1. Read the V7 manifest and earlier phase manifests before assigning IDs and roles. Mark reworks instead of duplicating roles.
2. Build and use signature materials from the house: relatively quiet color, worn wood, restrained grass/moss, no bright trim by default. Fit real handles, bases and rims where visible; carved words only if meaningful, and document their intent.
3. Export GLB, re-import every file, verify bounds, pivot, texture embedding, mesh and triangle limit, degenerate faces, open mouths where required; keep textures mobile-sized. Reject before showing if there is overlap, floating geometry, noisy mip-level silhouettes, doubled faces or wrong material.
4. Inspect front, back and gameplay angle, isolated zoom and camera-scale reference scene. Fix observable defects and repeat. Test browser loading separately from in-game/device checks.
5. Publish changes under staging only; no live replacement or camera changes without authorization. Report finished visual batches and distinguish untested runtime, mobile performance and approval status.

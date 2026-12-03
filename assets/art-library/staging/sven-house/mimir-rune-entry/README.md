# Sven's house: carved doorway

Staging candidate following `../mimir-grounded/`. This change does not replace the house in the game.

- **Chimney:** moved to the visible slope of the roof and joined with a fitted stone collar. The base of the collar is embedded in the thatch. The opening stays hollow as far as the roof; the game house does not have an interior.
- **Firewood:** stacked on two low wooden sleepers. The nearest vertex of the firewood assembly is 0.103 m from the furthest point of the plinth along the outside wall normal. The gap is independent of material or lighting.
- **Door:** two wider oak jambs and a carved lintel. Each of the three face polygons has a separate padded region of a 512 × 512 color and normal atlas. There are no overlay cards or coincident exterior faces across the join.
- **Inscription:** Old Norse *til árs ok friðar* (“for a good harvest and peace”), approx. runic transliteration `til : ars : uk : friþar`. Read the left jamb from bottom to top, then the lintel from left to right, then the right jamb from top to bottom. The phrase occurs in the description of a ritual toast in [Hákonar saga góða, chapter 14](https://runeberg.org/heimskringla/0088.html); using it on this door is an artistic adaptation, not a documented doorway inscription. The [University of Copenhagen runology overview](https://nors.ku.dk/english/research/runes/) identifies the 16-character Younger Futhark as a Viking Age script.
- **Verification:** single GLB mesh, 11,982 triangles with embedded textures, re-imported for rendering in Blender. The downward ray checks hit the lip and confirmed more than 0.40 m of clear shaft depth. Review terrain is not part of the GLB. Placement grade remains 0.078 m above model datum. No browser or iPhone testing.

Build from repository root:
```sh
SVEN_QA_VIEWS=1 SVEN_SAMPLES=48 blender -b -t 12 --python-exit-code 1 --python tools/art_pipeline/mimir_log_rune_entry.py
```

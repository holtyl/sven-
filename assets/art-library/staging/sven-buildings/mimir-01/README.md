# Eight light buildings for «Земля Свена»

Staging-only exteriors based on the accepted art direction of Sven's starter house (`sven-house/mimir-rune-entry`). The house, camera, mechanics and published game are unchanged. Shared rounded logs, low stonework, soot-dark wood and rye roofs; restrained details explain each structure's purpose. No modeled residential interior is included; open utility bays are visible from outside.

| ID | Type | Cue |
|---|---|---|
| D01 | Fisherman's house | Raised working deck, short wooden steps, hanging net on its own frame. |
| D02 | Seaside house | Low roof, dark closed shutters, heavier stone against the weather. |
| D03 | Hunter's hut | Small log shell, separate drying hide and stacked firewood. |
| D04 | Dairy | Airy sheltered rack for cheese wheels and a hollow chimney. |
| D05 | Smithy | Open covered work bay, fixed hearth and hollow served stone stack. |
| D06 | Carpenter's workshop | Deep sheltered bench, timber supports and resting raw stock. |
| D07 | Animal enclosure | Braced gate, rail fence, roofed feeding trough. Geometry only, no gate/animal simulation. |
| D08 | Shipyard | Open framed shed, timber rails, keel and ribs of a boat under construction. No animation. |

Run:
```sh
SVEN_SAMPLES=33 blender -b -t 16 --python-exit-code 1 --python tools/art_pipeline/mimir_buildings.py
```
GLB placement: model grade is +0.075 m in local Blender Z / GLB Y. In a scene with ground at zero, position the origin 0.075 m below that level. The dry preview uses a level yard to reveal the timber/stone contacts; for the production shipyard, place the slip facing the water. No vegetation, water or light in GLB.

## QA

One re-imported mesh per asset; finite coordinates, embedded maps, under the 12,000-triangle building limit, zero degenerate triangles, and static inspection at two opposing camera angles. Review addressed the roof-lap air lines and stones clipping entry decks. Node Three r160 loader test covers asset parsing and texture decoding, not a WebGL frame, iPhone performance or live integration. All buildings are separate from the 500-small-props ledger until explicitly counted.

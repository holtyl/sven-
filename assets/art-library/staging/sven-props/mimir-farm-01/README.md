# «Земля Свена»: утварь и мебель, партия 01

A standalone visual-review set for the starter farm. It does not overwrite any V7 asset, change the approved house geometry or camera, or update the live game. Each GLB contains its own textures.

**Count:** 10 exports: 6 additional prop types, 2 imported V7 reworks (jug and bench), and 2 remodels for existing V7 roles (storage chest and hearth crock). The reviewed gallery is not a claim that 500 assets already exist.

| ID | Назначение | Что менять/проверять |
|---|---|---|
| A01 | Кувшин V7 | Сохранён корпус. Новая непрерывная ручка, удалён старый набор сегментов, добавлена приглушённая резьба по обожжённой глине. |
| A02 | Скамья V7 | Сохранены размеры и силуэт; сиденье из сосны, дубовые опоры. |
| A03 | Сундук | Новая форма для старой роли: крышка из досок, ременная ручка, затёртые крепления. |
| A04 | Приставная тумба | Отдельная дверца, дубовый корпус, кожаная ручка, тёмная резьба. |
| A05 | Корзина с крышкой | Плетение с нормалями, крышка с приподнятой ременной ручкой. |
| A06 | Каменный таз | Два ушка, неглубокая открытая чаша, серые прожилки. |
| A07 | Ящичек для соли | Руны на одной доске, без наложенного полигона. |
| A08 | Подсвечник | Литая бронза с патиной, пчелиный воск без свечения и анимации. |
| A09 | Мерка для зерна | Полая деревянная мерка с металлическими обручами и короткой ручкой. |
| A10 | Горшок для очага | Новая форма для роли V7: глина, глубокое жерло, два цельных ушка. |

Rebuild from the root of the staging checkout with Blender 4.3+:
```sh
SVEN_SAMPLES=32 blender -b -t 16 --python-exit-code 1 --python tools/art_pipeline/mimir_farm_props.py
```
`SVEN_PROPS_QA_ONLY=1` omits renders. See `manifest.json` for triangle counts, exact byte sizes, input lineage, texture count, SHA-256, and re-import status. The expected prop ceiling is 1,500 triangles and 2.5 MB per model as documented in the main repository's production standard. No device performance claim is made. Materials are generated into GLB; independent raw maps may be extracted from their buffer views. Generators do not require external texture libraries.

## Checks and visual edits

- All ten rounded-tripped exports passed topology, finite coordinate, embedded image and mobile triangle limits, and ground-level origin checks. Inspector review used one framing for a front group, the back group, ten close-ups, and a staged yard using Sven's house without changing it.
- Review edits: rebuilt the V7 jug's visibly broken handle as a continuous ring; replaced the candle's weave with beeswax; darkened the cupboard's ornament; provided finger clearance under the hamper handle; replaced the salt box decal with a carved panel atlas; levelled only the review ground immediately beneath the props to prevent grass or soil intersecting container interiors.
- `loader-qa.json`: the Three r160 loader parsed every export and Pillow decoded all its maps. This was a headless Node loader test, not a WebGL frame, game integration, or a phone performance test. The environment's Chromium executable is unavailable.

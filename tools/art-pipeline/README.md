# CASE CLOSED — art pipeline

Pixel art for Original 001 is drawn in code on a fixed 36-colour palette,
so every sprite, tile and prop stays consistent and can be regenerated.

Figma library: https://www.figma.com/design/Z7oohpp76HU135onqQxVDy

| File | What it draws |
|---|---|
| `pix.py` | Canvas, palette, auto-outline, rectangle merging |
| `chars.py` | 7 characters × 4 directions × (idle 2 + walk 4) — 32×48 |
| `portraits.py` | 6 expressions per character — 96×96 |
| `props.py` | Tiles, walls, doors/windows, props, evidence icons |
| `rooms.py` | Six room layouts (640×384), z-ordered placements |
| `emit_figma.py` | Exports every asset to `out/png/` |

```
python emit_figma.py   # PNGs -> out/png (names follow the art bible convention)
python rooms.py        # room previews -> out/rooms, layouts -> out/rooms.json
```

In Figma, 1 game pixel = 4 units; export components at 0.25× for engine-size PNGs.
Each rectangle inside a component is named by its palette key (e.g. `O` = fox orange),
so a colour can be changed across a sprite by selecting layers with that name.

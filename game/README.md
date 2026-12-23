# CASE CLOSED · vertical slice (Archivist's Office)

```
npm install
npm run dev        # http://localhost:5173
```

Serves `../assets` (the engine-ready delivery tree) directly. Rebuild it with `python tools/art/build_delivery.py`.

- `src/main.ts` — room scene: walkable polygon + collision rects from `room.json`, background occluder slices (depth = feet y), foot-anchored 2x sprites with shadows, walk speed from `<character>.json` (matches the stride so feet stay planted), interaction prompts, dialogue, evidence inspection, notebook.
- `src/content.ts` — all story text. Replace every `[SCRIPT: …]` with the production-script wording; no plot details are invented in code.

Controls: arrows/WASD move · E/Space interact & advance dialogue · N notebook · Esc close.

# CASE CLOSED — Game Art & Visual Design Bible

A self-contained, offline brand kit built as **74 A4 portrait sheets**. The cover uses the supplied **Case Closed cover — chip removed.png**, cropped slightly at the top and bottom to fill A4 without distortion or margins. Interior sheets use the actual left leaf of the game's `ui_nb_open_blank` artwork: parchment, leather binding, brass corners and layered paper edges. Every sheet is full bleed, with no exposed white margins.

## Open it

Open `index.html` in a browser. No server, account or internet connection is required.

- Use the chapter tabs, previous/next controls or arrow keys to navigate.
- Search by asset name, character, state or subject. `/` focuses search.
- Click any specimen to open its local source asset.
- Play or pause the eight-frame notebook sequences on their animation pages.
- Download `output/CASE-CLOSED-Brand-Kit.pdf`, or use **Print this notebook**.

For browser printing, choose A4 portrait, 100% scale, no margins, background graphics enabled, and browser headers/footers disabled. The supplied PDF already has the correct page size.

## Contents and provenance

The catalog covers all **838 PNG exports** in `tools/art/out/png`, **9 atlas-only stone frames**, and **3 fitted border variants**: **850 assets**. Atlas aliases for story images and the corridor are retained in `catalog.json` rather than repeated as separate specimens.

The current entrance, administration office, 90 button states and 16 notebook animation frames use the reference-based rebuilds in `tools/art/out/reference_blocks` and `art/out/administration_blocks`. Those assets remain SVGs containing individual colored rectangles. Their old PNG exports are preserved in `assets/game`, but the catalog displays the current SVGs. Other game assets use their existing exported PNGs.

The book includes the 62-entry master palette, character movement and action frames, portraits and avatars, all exported scenes, playable room studies, props, architecture, tiles, evidence, button states, icons, notebook states and accessories, dialogue parts, custom borders, key art and story illustrations. This is complete against the **local export library**, not a live audit of inaccessible Figma-only content.

Editorial Georgia/system/monospace typography, notebook scaling, navigation and page compositions are defined in code. Existing illustrated game lettering remains artwork. Asset groups are balanced across sheets and scene detail panels fill otherwise sparse layouts. Animation playback uses a 160 ms presentation tempo; it does not set gameplay timing.

## Files

| File | Purpose |
|---|---|
| `index.html` | Generated, printable A4 sheets |
| `styles.css` | Notebook visual system, responsive viewer and print rules |
| `app.js` | Search, navigation, zoom and animation previews |
| `build.py` | Rebuilds the book, local assets and catalog from the project |
| `notebook_theme.py` | Copies the approved cover and maps actual notebook pixels to A4 |
| `catalog.json` | Asset IDs, dimensions, source paths, aliases and page references |
| `catalog.js` | The same catalog embedded for offline browser use |
| `assets/` | Self-contained copied assets and generated SVGs |
| `render.cjs` | Browser validation, sample previews and PDF export |
| `output/` | Printable PDF, previews and validation reports |

## Rebuild

From the project root:

```powershell
python tools/brandkit/build.py
```

Python needs Pillow. Source assets remain untouched; generated files under `tools/brandkit` are replaced deterministically. To edit editorial text, layouts, ordering or catalog rules, edit `build.py` and rebuild. For appearance or interactions, edit `styles.css` or `app.js` directly.

To render or validate with an installed Chrome/Chromium/Edge browser:

```powershell
cd tools/brandkit
npm.cmd install
npm.cmd run check
npm.cmd run pdf
```

Set `CHROME_PATH` if the browser is not at a standard path. `PUPPETEER_MODULE` can point to an already-installed `puppeteer-core` directory instead of installing a local dependency. The renderer starts a separate headless browser and closes it when finished.

Validation checks A4 dimensions, content overflow, missing images, catalog coverage, script errors, asset search, animation playback and mobile horizontal overflow. Sample sheets are also visually reviewed. PDF page size and page count are checked separately after export.

The PDF uses 3× artwork renders to avoid seams between touching SVG blocks in PDF viewers. The HTML asset catalog keeps the editable SVG originals. To recheck PDF dimensions and render a visual contact sheet, install PyMuPDF alongside Pillow and run `python verify_pdf.py`.

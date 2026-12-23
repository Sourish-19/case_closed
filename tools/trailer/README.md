# Trailer

The 44-second trailer is an HTML page drawn frame by frame, then encoded with ffmpeg.

| File | What it does |
|---|---|
| `trailer_9x16.html` | Vertical cut, 1080 × 1920 |
| `trailer_li.html` | Feed cut. `?h=1350` gives 4:5, `?h=1080` gives 1:1 |
| `capture_gameplay.js` | Records the game footage into `captures/big2/` (dev server on :5173) and returns the camera log for `big_log.js` |
| `capture_notebook.js` | Records the notebook opening into `captures/nb2/` |
| `render.js` | Renders one format to `captures/frames_<format>/` |
| `mix.py` | Builds the soundtrack `captures/mix.wav` from the game's voices, music and sounds |

`captures/` is git-ignored (about 700 MB). Run the two capture scripts to rebuild it.

## Make a video

```bash
cd tools/trailer
python mix.py
playwright-cli open
playwright-cli run-code --filename=render.js     # set FORMAT inside first
ffmpeg -framerate 30 -i captures/frames_4x5/%05d.jpg -i captures/mix.wav \
  -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -vf scale=in_range=full:out_range=tv \
  -c:a aac -b:a 256k -shortest -movflags +faststart ../../marketing/case-closed-trailer-4x5.mp4
```

"""Use the game's actual notebook pixels as the full-bleed A4 page surround."""
from pathlib import Path
from PIL import Image
import shutil

def build_theme(root: Path, assets: Path):
    cover=assets/'cover-approved.png'
    supplied=Path('C:/Users/Sourish/Downloads/export (1)/Case Closed cover — chip removed.png')
    if supplied.exists(): shutil.copy2(supplied,cover)
    if not cover.exists(): raise FileNotFoundError('Missing assets/cover-approved.png')
    source=Image.open(root/'tools/art/out/png/ui_nb_open_blank.png').convert('RGBA')
    # Left leaf of the real notebook. Keep the pixel corners and binding while
    # extending the central paper area to A4; no generated substitute texture.
    def x(v):
        if v<=9:return v*8
        if v>=52:return 794-(60-v)*6
        return 72+(v-9)*(746-72)/43
    def y(v):
        if v<=7:return v*8
        if v>=58:return 1123-(70-v)*5
        return 56+(v-7)*(1063-56)/51
    parts=['<svg xmlns="http://www.w3.org/2000/svg" width="794" height="1123" viewBox="0 0 794 1123" shape-rendering="crispEdges"><rect width="794" height="1123" fill="#21151b"/>']
    for row in range(70):
        col=0
        while col<60:
            color=source.getpixel((col,row));end=col+1
            while end<60 and source.getpixel((end,row))==color:end+=1
            if color[3]:
                l,t,r,b=round(x(col)),round(y(row)),round(x(end)),round(y(row+1))
                parts.append(f'<rect x="{l}" y="{t}" width="{r-l}" height="{b-t}" fill="#{color[0]:02x}{color[1]:02x}{color[2]:02x}"/>')
            col=end
    parts.append('</svg>')
    (assets/'notebook-page.svg').write_text(''.join(parts))

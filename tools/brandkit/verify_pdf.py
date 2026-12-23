"""Validate the exported PDF and render a representative visual contact sheet."""
from pathlib import Path
import json
import pymupdf
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'output'
catalog=json.loads((ROOT/'catalog.json').read_text(encoding='utf-8'))
doc=pymupdf.open(OUT/'CASE-CLOSED-Brand-Kit.pdf')
expected=len(catalog['pages'])
assert len(doc)==expected,(len(doc),expected)
sizes=[(p.rect.width,p.rect.height) for p in doc]
assert all(abs(w-595.276)<1 and abs(h-841.89)<1 for w,h in sizes),set(sizes)
missing=[]
for i,p in enumerate(doc):
    if i and f'{i+1:03d}' not in p.get_text():missing.append(i+1)
assert not missing,missing
samples=[1,2,4,6,27,43,50,57,58,63,68,74]
contact=Image.new('RGB',(1120,1248),'#201c25')
draw=ImageDraw.Draw(contact)
for j,n in enumerate(samples):
    page=doc[n-1]
    pix=page.get_pixmap(matrix=pymupdf.Matrix(.45,.45),alpha=False)
    im=Image.frombytes('RGB',(pix.width,pix.height),pix.samples)
    x=(j%4)*280+(280-im.width)//2;y=(j//4)*416+22
    contact.paste(im,(x,y));draw.text((x,y-15),f'{n:02d} / {catalog["pages"][n-1]["title"][:34]}',fill='#e1c9a5')
contact.save(OUT/'pdf-contact-sheet.png')
for n in [1,4,27,50,57]:
    doc[n-1].get_pixmap(matrix=pymupdf.Matrix(1.2,1.2),alpha=False).save(OUT/f'pdf-page-{n:03d}.png')
report=dict(pages=len(doc),a4=True,pageSizePoints=sizes[0],missingFolios=missing,bytes=(OUT/'CASE-CLOSED-Brand-Kit.pdf').stat().st_size)
(OUT/'pdf-validation.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report))

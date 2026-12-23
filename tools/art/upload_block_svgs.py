import json, urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parent/'out'/'reference_blocks'
entries=json.loads((ROOT/'upload_urls.json').read_text())
results=[]
for group,entry in zip(['entrance','buttons','opening','page_turn'],entries):
    url=entry if isinstance(entry,str) else entry.get('uploadUrl',entry.get('url'))
    req=urllib.request.Request(url,data=(ROOT/(group+'.svg')).read_bytes(),headers={'Content-Type':'image/svg+xml'},method='POST')
    with urllib.request.urlopen(req,timeout=600) as response:
        body=response.read().decode()
    (ROOT/(group+'_upload_result.json')).write_text(body)
    print(group,body,flush=True)

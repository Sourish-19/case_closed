import urllib.request,json
from pathlib import Path
P=Path(__file__).resolve().parent/'out'
ids=['4673e9d5-a4b7-4eab-b9fc-bacb0f783add','90b0f990-fb0c-4867-8e11-63484b3248c0','e64fa5d7-a91a-4d68-b04e-a4c80f907fea']
results={}
for name,key in zip(['entrance','administration','cover'],ids):
    url=f'https://mcp.figma.com/mcp/upload/{key}/submit?scaleMode=FILL&currentPageId=1%3A5'
    req=urllib.request.Request(url,data=(P/f'fitted_border_{name}.svg').read_bytes(),headers={'Content-Type':'image/svg+xml'},method='POST')
    body=urllib.request.urlopen(req,timeout=600).read().decode()
    results[name]=json.loads(body)
    print(name,body,flush=True)
    (P/'fitted_border_uploads.json').write_text(json.dumps(results))

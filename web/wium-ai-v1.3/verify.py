"""Validate a release locally or compare the public origin after deployment."""
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urlsplit
from html.parser import HTMLParser
from zipfile import ZipFile
from hashlib import sha256
import sys

root=Path(__file__).resolve().parent
dist=root/'dist'
origin=sys.argv[1].rstrip('/') if len(sys.argv)==2 else ''
if len(sys.argv)>2 or (origin and urlsplit(origin).scheme not in {'http','https'}):
    raise SystemExit('Usage: python3 verify.py [https://wium.ai]')
rows=(root/'SHA256SUMS').read_text().splitlines()
items={line.split('  ',1)[1]:line.split('  ',1)[0] for line in rows}
local={str(p.relative_to(root).as_posix()) for p in dist.rglob('*') if p.is_file()}
if set(items)!=local or len(items)!=13:
    raise SystemExit('Unexpected dist/ file set. Check extraction and SHA256SUMS.')
types={'.css':['text/css'],'.js':['text/javascript','application/javascript'],'.html':['text/html'],
       '.pdf':['application/pdf'],'.svg':['image/svg+xml'],'.webp':['image/webp']}
for name,digest in items.items():
    path=root/name
    if origin:
        route='' if name=='dist/index.html' else name[5:]
        with urlopen(Request(origin+'/'+route,headers={'Accept-Encoding':'identity'}),timeout=30) as res:
            if path.suffix in types and res.headers.get_content_type() not in types[path.suffix]:
                raise SystemExit('Bad MIME type for '+route)
            data=res.read(1+path.stat().st_size)
    else:
        data=path.read_bytes()
        if path.suffix=='.zip':
            with ZipFile(path) as z:
                if z.testzip() is not None: raise SystemExit('Bad ZIP '+name)
    if sha256(data).hexdigest()!=digest:
        raise SystemExit('Digest mismatch '+name)
    print('OK',name)
class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids=set()
        self.links=set()
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        if 'id' in attrs:
            if attrs['id'] in self.ids: raise SystemExit('Duplicate id '+attrs['id'])
            self.ids.add(attrs['id'])
        for key in ('href','src'):
            if key in attrs:self.links.add(attrs[key])
parser=Links()
parser.feed((dist/'index.html').read_text(encoding='utf-8'))
for link in parser.links:
    if link.startswith('#'):
        if link[1:] not in parser.ids:raise SystemExit('Bad local anchor '+link)
    elif not urlsplit(link).scheme and 'dist/'+link not in local:
        raise SystemExit('Bad local asset '+link)
print('PASS',len(items),'assets, archive checksums and all local links.')


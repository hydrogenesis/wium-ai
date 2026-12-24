"""Refresh the reader ZIP, cache keys and checksum manifest after authorized edits."""
from pathlib import Path
import re, hashlib, zipfile, urllib.parse
BASE=Path(__file__).resolve().parent
DIST=BASE/'dist'
DL=DIST/'downloads'
ALL='AI-Money-v1.7.zip'
TESTS='Wium-Checks-v1.7.zip'
FILES=('examples','theory','liquidity','bonds_equity','macro','bonds_symbolic')
def archive(dest,items):
    with zipfile.ZipFile(dest,'w') as z:
        for name,data in sorted(items.items()):
            obj=zipfile.ZipInfo(name,(2026,12,24,10,0,0))
            obj.create_system=3
            obj.external_attr=0o100644<<16
            z.writestr(obj,data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=8)
def testfiles():
    folder=BASE/'checks'
    items={f+'.py':(folder/(f+'.py')).read_bytes() for f in FILES}
    items['README.md']=(folder/'REPLICATION.md').read_bytes()
    return items
def sixfiles():
    return {n:(DL/n).read_bytes() for n in (BASE/'six-files.txt').read_text().splitlines()}
def version_text():
    digest=hashlib.sha256((DIST/'index.html').read_bytes()).hexdigest()
    return 'v1.7\nindex.html SHA-256 '+digest+'\n'
def refresh():
    archive(DL/ALL,sixfiles())
    archive(DL/TESTS,testfiles())
    index=DIST/'index.html'
    raw=index.read_text(encoding='utf-8')
    def version(m):
        attr,full=m.groups()
        url=urllib.parse.urlsplit(full)
        if url.scheme or url.netloc or not url.path:return m[0]
        f=DIST/url.path
        if not f.is_file() or DIST not in f.resolve().parents:raise SystemExit('Missing or unsafe path '+url.path)
        digest=hashlib.sha256(f.read_bytes()).hexdigest()[:12]
        return attr+'="'+url.path+'?rev='+digest+('#'+url.fragment if url.fragment else '')+'"'
    index.write_text(re.sub(r'(href|src)="([^"]+)"',version,raw),encoding='utf-8')
    (DIST/'version.txt').write_bytes(version_text().encode('ascii'))

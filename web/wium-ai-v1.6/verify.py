"""Run from anywhere. python3 verify.py [https://wium.ai]"""
import hashlib, json, re, sys, zipfile, argparse, urllib.request, urllib.parse, os
from pathlib import Path
from html.parser import HTMLParser
sys.dont_write_bytecode=True
import refresh
base=Path(__file__).resolve().parent
public=base/'dist'
def check(b,s):
    if not b: raise SystemExit("FAIL "+s)
def sha(data): return hashlib.sha256(data).hexdigest()
def listed():return [p for p in sorted(public.rglob('*')) if p.is_file()]
def note():return ''.join(sha(f.read_bytes())+'  '+f.relative_to(base).as_posix()+'\n' for f in listed())
def six():return (base/'six-files.txt').read_text().splitlines()
def valid(path):
    if path.suffix=='.pdf':
        data=path.read_bytes()
        check(data.startswith(b'%PDF-') and b'%%EOF' in data[-2048:],str(path))
    elif path.suffix=='.pptx':
        with zipfile.ZipFile(path) as f:
            check(f.testzip()==None and 'ppt/presentation.xml' in f.namelist() and
              any(re.fullmatch('ppt/slides/slide[0-9]+.xml',i) for i in f.namelist()),str(path))
    else: raise ValueError(path)
class Scan(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids=set();self.sections=[];self.targets=[];self.take=0;self.q=0;self.files=[]
    def handle_starttag(self,t,aa):
        a=dict(aa)
        if 'id' in a:
            check(a['id'] not in self.ids,a['id']+' duplicate')
            self.ids.add(a['id'])
        if t=='section':self.sections.append(a['id'])
        if 'href' in a or 'src' in a:self.targets.append(a.get('href') or a.get('src'))
        if a.get('class')=='take':self.take+=1
        if a.get('class')=='quiz':self.q+=1
        if 'download' in a:self.files.append(a['href'])
def local():
    raw=(public/'index.html').read_text()
    check(raw.count('<h1>')==1 and '<h1><span lang="zh-CN">AI 货币<small>非交换货币理论</small></span><span lang="en">AI Money<small>Noncommutative<br>Monetary Theory</small></span></h1>' in raw,'bilingual monograph heading')
    x=Scan();x.feed(raw)
    check(len(x.sections)==22 and x.sections[-1]=='downloads' and x.q==16 and x.take==22,'contents')
    check('□' not in raw and '人民币' not in raw and '<html lang="en">' in raw,'editorial guard')
    for n in x.targets:
        if n.startswith('#'):check(n[1:] in x.ids,n)
        elif not urllib.parse.urlsplit(n).scheme:
            u=urllib.parse.urlsplit(n)
            path=public/u.path
            check(path.is_file() and public in path.resolve().parents,n)
            check(u.query=='rev='+sha(path.read_bytes())[:12],n+' stale cache key')
    check(len(set(six()))==6,'six names')
    for fn in six():
        valid(public/'downloads'/fn)
        check(sum(urllib.parse.urlsplit(z).path=='downloads/'+fn for z in x.files)==1,fn+' link')
    for name,mapping in [(refresh.ALL,refresh.sixfiles()),(refresh.TESTS,refresh.testfiles())]:
        path='downloads/'+name
        check(sum(urllib.parse.urlsplit(z).path==path for z in x.files)==1,name+' link')
        with zipfile.ZipFile(public/path) as z:
            check(z.testzip()==None and sorted(z.namelist())==sorted(mapping),name+' archive contents')
            for k,v in mapping.items():check(v==z.read(k),name+' '+k)
    check(raw.count('class="readmap"')==1 and 'id="accuracy"' in raw,'guide and AI example')
    print('PASS reviewed collection, verification archive and resource cache keys')
    check(not any(p.is_symlink() for p in public.rglob('*')),'symbolic link')
    print('PASS English default, 22 sections, 22 takeaways, 16 questions + receipt, local links and 6 current files')
def remote(origin):
    url=urllib.parse.urlsplit(origin)
    check(url.scheme in ('http','https') and url.hostname and not url.query and not url.fragment,'origin')
    root=origin.rstrip('/')+'/'
    def get(name,expected):
        with urllib.request.urlopen(urllib.request.Request(root+name,headers={'Accept-Encoding':'identity','Cache-Control':'no-cache'}),timeout=45) as resp:
            check(resp.status==200 and sha(resp.read())==sha(expected.read_bytes()),name+' mismatch')
            if expected.suffix=='.pdf':check(resp.headers.get_content_type()=='application/pdf','PDF type')
            if expected.suffix=='.pptx':check(resp.headers.get_content_type() in ['application/vnd.openxmlformats-officedocument.presentationml.presentation'],'PPTX type')
            if expected.suffix in ['.css','.js','.html','.zip','.svg']:
                types={'.css':['text/css'],'.js':['text/javascript','application/javascript'],'.html':['text/html'],'.zip':['application/zip','application/x-zip-compressed'],'.svg':['image/svg+xml']}
                check(resp.headers.get_content_type() in types[expected.suffix],name+' content type')
        print('MATCH '+name)
    for f in listed():get(f.relative_to(public).as_posix(),f)
    for name in ['','?lang=zh','?lang=en']:get(name,public/'index.html')
    x=Scan();x.feed((public/'index.html').read_text())
    for name in sorted(set(k.split('#')[0] for k in x.targets if '?rev=' in k and not urllib.parse.urlsplit(k).scheme)):
        get(name,public/urllib.parse.urlsplit(name).path)
if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('origin',nargs='?')
    args.add_argument('--refresh',action='store_true',help='Update release checksums only after an intentional local change')
    a=args.parse_args()
    if a.refresh:
        check(not a.origin,'use --refresh only when staging')
        check(not any(p.is_symlink() for p in public.rglob('*')),'symbolic link')
        for fn in six():
            check(Path(fn).name==fn and fn.startswith('AI-Money-'),'attachment name')
            valid(public/'downloads'/fn)
        refresh.refresh()
    local()
    checksum=base/'SHA256SUMS'
    if a.refresh:
        check(not a.origin,'use --refresh only when staging')
        checksum.write_text(note())
    check(note()==checksum.read_text(),'SHA256SUMS mismatch')
    print('PASS SHA256 for all',len(listed()),'public files')
    if a.origin:remote(a.origin)


"""Rebuild both bilingual manuscripts as a separate set of four PDFs. Does not touch dist/."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from tempfile import TemporaryDirectory
import sys,subprocess,shutil
root=Path(__file__).resolve().parent
def typeset(item):
    series,lang=item
    topic='II-Bonds-and-Equity' if series=='II' else 'Noncommutative-Monetary-Theory'
    name='AI-Money-'+topic+'-'+lang.upper()+'.pdf'
    with TemporaryDirectory(prefix='wium-') as tmp:
        work=Path(tmp)
        for tex in (root/('AI-Money-'+series)).glob('*.tex'):shutil.copyfile(tex,work/tex.name)
        for _ in range(2):
            proc=subprocess.run(['xelatex','-no-shell-escape','-interaction=nonstopmode','-halt-on-error',lang+'.tex'],cwd=tmp,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
            log=proc.stdout.decode('utf-8','replace')
            if proc.returncode:
                raise RuntimeError(name+'\n'+log[-1600:])
        warnings=[line for line in log.splitlines() if any(t in line for t in ('Overfull','Missing character','Warning','Output written'))]
        print(name,*warnings,sep='\n')
        return name,(work/(lang+'.pdf')).read_bytes()
if __name__=='__main__':
    if len(sys.argv)!=2:raise SystemExit('python3 sources/build.py ../rebuilt')
    out=Path(sys.argv[1]).resolve()
    if out.exists() or (root.parent/'dist') in out.parents:raise SystemExit('Choose a new output directory outside dist/')
    with ThreadPoolExecutor(max_workers=2) as pool:
        papers=list(pool.map(typeset,[(v,l) for v in ('I','II') for l in ('en','zh')]))
    out.mkdir(parents=True)
    for name,data in papers:(out/name).write_bytes(data)


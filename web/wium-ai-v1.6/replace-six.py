"""Stage a new copy of this release with all six reviewed files. Do not target a live directory."""
import sys,shutil,subprocess,tempfile
sys.dont_write_bytecode=True
from pathlib import Path
from verify import six,base,valid
def go():
    if len(sys.argv)!=3: raise SystemExit("python3 replace-six.py reviewed-folder new-release-folder")
    inp,out=[Path(arg).resolve() for arg in sys.argv[1:]]
    if not inp.is_dir() or out.exists() or base in out.parents or not out.parent.is_dir():
        raise SystemExit("Use an existing input folder and a new sibling path for the output.")
    fn=six()
    for name in fn:
        if (inp/name).is_symlink() or not (inp/name).is_file(): raise SystemExit("Missing input "+name)
        valid(inp/name)
    with tempfile.TemporaryDirectory(dir=out.parent) as d:
        new=Path(d)/'stage'
        shutil.copytree(base,new,ignore=shutil.ignore_patterns('__pycache__','*.pyc','.DS_Store','.git'))
        for name in fn:
            dest=new/'dist'/'downloads'/name
            shutil.copyfile(inp/name,dest)
            dest.chmod(0o644)
        for stale in (new/'checks').glob('*-results.txt'):
            stale.unlink()
        (new/'ATTACHMENTS.md').write_text('# Reviewed file set\\n\\nThe six original attachments have been replaced together. Confirm both languages, page numbers, references, figures and the source audit before deploying. Review the Web page links, update the author sources as needed and rerun the checks before publishing.\\n')
        subprocess.run([sys.executable,str(new/'verify.py'),'--refresh'],check=True)
        subprocess.run([sys.executable,str(new/'verify.py')],check=True)
        new.rename(out)
    print('Staged',out,'No production files were changed.')
if __name__=='__main__':go()


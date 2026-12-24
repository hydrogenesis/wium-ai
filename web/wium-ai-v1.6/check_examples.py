"""Run the standard-library checks anywhere. Add --symbolic to also run the Z3 checks."""
from pathlib import Path
from subprocess import run
import argparse,sys
here=Path(__file__).resolve().parent
p=argparse.ArgumentParser()
p.add_argument('--symbolic',action='store_true')
args=p.parse_args()
scripts=['examples','theory','liquidity','bonds_equity']
if args.symbolic:scripts.extend(['macro','bonds_symbolic'])
for name in scripts:
    run([sys.executable,'-B',str(here/'checks'/(name+'.py'))],check=True)
print('PASS',len(scripts),'groups. See checks/README.md for scope and assumptions.')


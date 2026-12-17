from pathlib import Path
import argparse
import csv
import os
import subprocess
import sys
import math
import itertools

def compare(folder,saved):
    def different(x,y):
        if x==y:
            return False
        try:
            return not math.isclose(float(x),float(y),abs_tol=0,rel_tol=2e-9)
        except ValueError:
            return True
    for file in sorted(saved.glob('*.csv')):
        with file.open(encoding='utf-8-sig',newline='') as a,(folder/file.name).open(encoding='utf-8-sig',newline='') as b:
            for i,(v,w) in enumerate(itertools.zip_longest(csv.reader(a),csv.reader(b))):
                if v is None or w is None or len(v)!=len(w) or any(different(x,y) for x,y in zip(v,w)):
                    raise ArithmeticError((file.name,i+1,v,w))
            print(file.name,i,'records',flush=True)
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('directory',type=Path)
    parser.add_argument('--figures',action='store_true')
    args=parser.parse_args()
    p=Path(__file__).resolve().parent
    out=args.directory.resolve()
    if out==p or p in out.parents:
        raise ValueError('Choose a new output folder outside Data and Code')
    out.mkdir(parents=True,exist_ok=False)
    env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',NUMEXPR_NUM_THREADS='1')
    def run(file,*a):
        subprocess.run([sys.executable,'-B',str(p/file),*map(str,a)],env=env,check=True)
    run('Block/block.py','--output',out/'Block')
    for code,folder in [('Local_checks/local_checks.py','Local_checks/Results'),('Local_checks/mesh_check.py','Local_checks/Mesh'),('Load_domain/load_domain.py','Load_domain/Results')]:
        run(code,'--output',out/folder)
        compare(out/folder,p/folder)
    if args.figures:
        dest=out/'Artwork'
        dest.mkdir()
        run('Evidence_charts/evidence_charts.py',dest,out)
        run('Evidence_charts/render.py',*sorted(dest.glob('Figure*.json')))
if __name__=='__main__':
    main()

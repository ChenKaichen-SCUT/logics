"""Rebuild only round-five artifacts, under work5/tmp/, and compare.
Windows uses the Ubuntu WSL compiler. Linux invokes g++ directly.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import os
import shutil
import subprocess
import sys

if not __debug__:raise RuntimeError('enable assertions')
root=Path(__file__).resolve().parent
inputs=['work4/table15.tsv','work4/heavy.tsv','work/certificates.tsv']
def run():
    (root/'tmp').mkdir(exist_ok=True)
    with TemporaryDirectory(prefix='round5-',dir=root/'tmp') as d:
        home=Path(d)
        wd=home/'work5'
        (wd/'tmp/all').mkdir(parents=True)
        for name in inputs:
            dest=home/name
            dest.parent.mkdir(exist_ok=True)
            shutil.copyfile(root.parent/name,dest)
        for src in list(root.glob('*.py'))+[root/'enumerate16.cpp']:
            shutil.copyfile(src,wd/src.name)
        def call(args):
            return subprocess.run(args,cwd=wd,check=True,stdout=subprocess.PIPE,encoding='utf8').stdout
        def check(file,actual):
            ref=(root/file).read_text(encoding='utf8')
            assert actual==ref,file
            print(file,'matches',flush=True)
        def script(name,*args):
            out=call([sys.executable,'-B',name+'.py',*args])
            check(name+'.txt',out)
        def native(*args):
            return call((['wsl','-d','Ubuntu','--exec'] if os.name=='nt' else [])+list(args))
        script('growth_check')
        script('reduction')
        script('shapes16')
        native('g++','-std=c++17','-O3','-fopenmp','enumerate16.cpp','-o','tmp/enumerate16')
        def batch(lo,hi):
            out=native('env','OMP_NUM_THREADS=6','./tmp/enumerate16',lo,hi)
            return [tuple(map(int,t.split())) for t in out.splitlines() if t.strip()]
        counts=batch('0','214')
        script('pilot')
        counts+=batch('215','1513')
        assert len(counts)==1428 and len({c[0] for c in counts})==1428
        assert sum(c[2] for c in counts)==110091
        assert sum(c[3] for c in counts)==37813454
        print('C++ 1428 shapes, 37813454 nodes, 110091 fixed-pattern tables',flush=True)
        script('certify16')
        script('verify16','--sat')
        script('copies')
        script('witness')
        assert {p.name for p in root.glob('*.tsv')}=={p.name for p in wd.glob('*.tsv')}
        for path in sorted(wd.glob('*.tsv')):
            check(path.name,path.read_text(encoding='utf8'))
        print('Isolated round-five rebuild passed.')
if __name__=='__main__':run()

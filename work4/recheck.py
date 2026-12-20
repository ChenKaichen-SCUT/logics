"""Rebuild the new data in an isolated temporary directory. No old programs run."""
from pathlib import Path
from tempfile import TemporaryDirectory
import shutil
import subprocess
import sys

root = Path(__file__).resolve().parent
if not __debug__:
    raise RuntimeError('Keep assertions on')


def recheck():
    (root/'tmp').mkdir(exist_ok=True)
    with TemporaryDirectory(dir=root/'tmp') as temp:
        base=Path(temp)
        new=base/'work4'
        new.mkdir()
        for item in root.glob('*.py'):
            shutil.copyfile(item,new/item.name)
        for name in ['work/certificates.tsv','work2/certificates10.tsv',
                     'work4/cert12.tsv','work4/table16.tsv','work4/fixed16.tsv']:
            dest=base/name
            dest.parent.mkdir(exist_ok=True)
            shutil.copyfile(root.parent/name,dest)
        for task,log in [('audit','audit12'),('extension_test','extension_test'),
                         ('generate14','generate14'),('audit 14','audit14'),
                         ('weighted','weighted'),('heavy','heavy'),
                         ('examples','examples'),('direct','direct'),
                         ('layers','layers'),('structural','structural'),
                         ('counterexample','counterexample'),('small_order','small_order'),
                         ('verify_new',None)]:
            name,*args=task.split()
            result=subprocess.run([sys.executable,'-B',name+'.py',*args],cwd=new,
                                  text=True,stdout=subprocess.PIPE,check=True)
            if log:
                assert result.stdout.splitlines()==(root/(log+'.txt')).read_text().splitlines(),task
            else:
                expected=(root/'verify_new.txt').read_text().splitlines()
                assert result.stdout.splitlines()==[line for line in expected if not line.startswith('Independent C++')]
            print(task,'OK',flush=True)
        for item in sorted(root.glob('*.tsv')):
            assert item.read_text()==(new/item.name).read_text(), item.name
            print(item.name,'OK')
    print('Rebuilt data match. Run the C++ comparison separately as described in README.md.')


if __name__=='__main__':
    recheck()

"""Reproduce only round-eight scripts and compare tracked records. Optional supplied archive."""
from pathlib import Path
from collections import Counter
import csv, hashlib, io, json, subprocess, sys, zipfile

BASE=Path(__file__).resolve().parents[1]
OUT=BASE/'results'
def norm(b):
    return b.replace(b'\r\n',b'\n')

def getrows(s):
    rows=list(csv.DictReader(io.StringIO(s),delimiter='\t'))
    assert len(rows)==len({r['id'] for r in rows})
    return {r['id']:r for r in rows}

def source_check(zfile,old,new):
    assert hashlib.sha256(zfile.read_bytes()).hexdigest()=='70b4f71fbcfc6adf81dc41b90c25c7f8ccd0e87272f7b22d34c0784358dcc597'
    with zipfile.ZipFile(zfile) as z:
        def data(name):
            keys=[k for k in z.namelist() if Path(k).name==name]
            assert len(keys)==1
            return norm(z.read(keys[0])).decode()
        props=getrows(data('proposed-29.tsv'))
        assert len(props)==29 and set(props)=={i for i,v in old.items() if v['fixed']=='open'}
        decided=0
        for i,d in props.items():
            assert old[i]['law']==d['law']
            if d['proposed_fixed']=='open':continue
            decided+=1
            for s in ['fixed','extension']:
                assert d['proposed_'+s]==new[i][s] and d['proposed_exponent']==new[i]['exponent_'+s]
        assert decided==12
        from laws import cube,rare,blocks,fail,mirror
        counts=list(csv.DictReader(io.StringIO(data('new-example-counts.tsv')),delimiter='\t'))
        assert len(counts)==18
        for d in counts:
            i=int(d['law']);j=int(d['dual']);t=int(d['parameter'])
            assert mirror(i,j)==(d['rename_xyzw'],True)
            gen=cube if i in (4513,4371) else rare if i in (4526,4543) else blocks
            f,b=gen(t,i)
            assert (len(f),fail(f,i),b)==tuple(int(d[k]) for k in ('n','failures','benchmark'))
        print('supplied archive digest, 29 proposals, 12 resolved rows and 18 count records OK')

def run():
    before={p.name:norm(p.read_bytes()) for p in OUT.iterdir() if p.suffix in ('.txt','.tsv','.json')}
    for k in ['queries','laws','repairs','remaining','profiles','race']:
        b=norm(subprocess.check_output([sys.executable,'-B','-X','utf8',str(BASE/'tests'/(k+'.py'))]))
        assert b.endswith(b'PASS\n') and b==before[k+'.txt'],k
        print(k,'PASS')
    for k,v in before.items():
        assert v==norm((OUT/k).read_bytes()),k
    old=getrows((BASE.parent/'work7/results/status.tsv').read_text(encoding='utf8'))
    new=getrows((OUT/'status.tsv').read_text(encoding='utf8'))
    assert old.keys()==new.keys() and len(old)==338
    for i,a in old.items():
        b=new[i]
        for k in list(a)[:8]:
            assert a[k]==b[k]
        for s in ['fixed','extension']:
            assert b[s] in ('stable','unstable','identical','gap') and '?' not in b['exponent_'+s]
            if a[s]!='open':
                assert a[s]==b[s] and a['exponent']==b['exponent_'+s] and b['proof']=='7.'+a['proof']
    assert sum(a['fixed']!='open' for a in old.values())==309
    split={i for i,b in new.items() if b['fixed']!=b['extension']}
    assert split=={'E3535','E3541','E3947','E4001'}
    print('309 old records carried forward, 29 added, distance split',sorted(split))
    for s in ('fixed','extension'):
        print(s,dict(Counter(t[s] for t in new.values())))
    from laws import value,law
    import re
    for name in ('witnesses.json','additional.json'):
        d=json.loads(before[name])
        for k,v in d.items():
            i=int(re.match('[0-9]+',k)[0])
            e,x,y,cells=v['example']
            used=set()
            assert x!=y and [x,y]==[value(s,e,v['table'],used) for s in law(i)]
            assert used==set(map(tuple,cells))
        print(name,len(d),'witnesses replayed')
    if len(sys.argv)>1:source_check(Path(sys.argv[1]),old,new)
    print('PASS')

if __name__=='__main__':
    if not __debug__:raise SystemExit('Run without -O')
    run()

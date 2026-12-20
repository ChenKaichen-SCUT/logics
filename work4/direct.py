"""No SAT or imports of the generator. Recheck both new witnesses."""
from pathlib import Path
from itertools import product, combinations
from collections import Counter

root = Path(__file__).resolve().parent
if not __debug__:
    raise RuntimeError('Keep assertions on')


def read(name):
    lines = (root/(name+'.tsv')).read_text().splitlines()
    pts = lines[0].split()[1:]
    assert len(pts)==len(set(pts))==len(lines)-1
    a = {}
    for i,line in zip(pts,lines[1:]):
        row = line.split()
        assert row[0]==i and len(row)==len(pts)+1
        for j,v in zip(pts,row[1:]):
            assert v in pts
            a[i,j] = v
    assert all(a[i,i]==i for i in pts) and all(a[i,j]==a[j,i] for i,j in combinations(pts,2))
    return pts,a


def errors(pts,a):
    for i,j,k in product(pts,repeat=3):
        v,w = a[a[i,j],k],a[i,a[j,k]]
        if v!=w:
            yield i,j,k,v,w


def check(n):
    pts,a = read('table'+str(n))
    bad = list(errors(pts,a))
    assert len(pts)==n and len(bad)=={14:12,15:24}[n]
    assert bad==[tuple(s.split()) for s in (root/f'failures{n}.tsv').read_text().splitlines()[1:]]
    return pts,a,{x for t in bad for x in t[:3]}


def search14():
    pts,a,active = check(14)
    assert active==set('uxyfg')
    labels,b = read('fixed14')
    assert labels==pts and not list(errors(pts,b))
    assert sum(a[e]!=b[e] for e in combinations(pts,2))==5
    used = set()
    counts = Counter()
    triples = [tuple(s) for s in ('xfg','ygf','ufg')]+list(product(pts,repeat=3))
    def visit(left):
        counts[left]+=1
        for i,j,k in triples:
            u,v=a[i,j],a[j,k]
            if a[u,k]!=a[i,v]:
                break
        else:
            raise AssertionError(('unexpected cheaper repair',a))
        if not left:
            return
        cells = {tuple(sorted(e)) for e in ((i,j),(u,k),(j,k),(i,v)) if e[0]!=e[1]}
        for x,y in sorted(cells-used):
            old = a[x,y]
            used.add((x,y))
            for new in pts:
                if new!=old:
                    a[x,y]=a[y,x]=new
                    visit(left-1)
            a[x,y]=a[y,x]=old
            used.remove((x,y))
    visit(4)
    print('14 ordinary cost 5. Nodes by depth',*[counts[i] for i in range(4,-1,-1)])


def force15():
    pts,a,active=check(15)
    assert active==set('uxyfgUXY')
    fixed=set(pts)-active
    sig={i:{j for j in fixed if a[j,i]==j} for i in pts}
    for x,y,v in ['UXU','UYU','xfx','ygy','fgt']:
        opts=[w for w in pts if sig[w]==sig[x]&sig[y]]
        assert opts==[v],(x,y,opts)
        print(x,y,'forced',v)
    assert 'z' in fixed and 't' in fixed
    assert [a['z',x] for x in 'UXY']==list('uxy') and a['t','u']!='u'
    print('15 projection forces u <= t, incompatible with fixed tu')


if __name__=='__main__':
    search14()
    force15()

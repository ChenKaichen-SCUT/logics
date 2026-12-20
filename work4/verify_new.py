"""Independent checker for the fifth stage. Standard library only.
Pass a compiled count14 executable as the argument for a second full D=14 count.
"""
import sys
import subprocess
from collections import Counter, defaultdict
from itertools import combinations, permutations, product
from math import factorial
from pathlib import Path

if not __debug__:
    raise RuntimeError('Keep assertions on')
root = Path(__file__).resolve().parent


def parse(m,s):
    assert len(s)==m*(m-1)//2
    g = {}
    for i in range(m+2):
        g[i,i]=i
        g[m,i]=g[i,m]=i
        g[m+1,i]=g[i,m+1]=m+1
    for (i,j),c in zip(combinations(range(m),2),s):
        g[i,j]=g[j,i]=int(c,16)
        assert g[i,j]<m+2
    return g


def errors(g,m):
    return [(i,j,k) for i,j,k in product(range(m+2),repeat=3) if i<k and g[g[i,j],k]!=g[i,g[j,k]]]


def verify(g,m,fields):
    def close(keys):
        c=set(keys)|{m}
        old=-1
        while old<len(c):
            old=len(c)
            for (x,y),z in g.items():
                if z==m+1:
                    continue
                if z in c:
                    c.update((x,y))
                if x in c and y in c:
                    c.add(z)
        return c
    t=g.copy()
    changes=set()
    for field in fields:
        i,j,v,*w = [int(z,16) for z in field]
        assert i<j<m and (i,j) not in changes and g[i,j]!=v
        if v<m:
            assert not w and {i,j}<=close([v]) and v in close([i,j])
        else:
            r,s=w
            assert v==m+1 and r<s<m and g[r,s]==v and {r,s}<=close([i,j])
        changes.add((i,j))
        t[i,j]=t[j,i]=v
    assert not errors(t,m)
    return changes


def marked(d24):
    rows={}
    name='heavy' if d24 else 'weighted'
    for line in (root/(name+'.tsv')).read_text().splitlines():
        d,m,code,mark,*tail=line.split()
        key=(int(d),int(m),code,mark)
        assert key not in rows
        rows[key]=tail
    cnt=Counter()
    for k in ([8,12] if d24 else [8,10]):
        file={8:root.parent/'work/certificates.tsv',10:root.parent/'work2/certificates10.tsv',
              12:root/'cert12.tsv'}[k]
        for line in file.read_text().splitlines():
            if line.startswith('m'):
                continue
            size,code,field,*_=line.split()
            if k==8 and field!='8':
                continue
            m=int(size)
            g=parse(m,code)
            bad=errors(g,m)
            assert len(bad)*2==k
            for h in combinations(range(m),3 if d24 else 1):
                lifts=sum((2 if i in h else 1)*(2 if j in h else 1)*(2 if l in h else 1)*2
                          for i,j,l in bad)
                if not (lifts==24 if d24 else lifts<=14):
                    continue
                mark=''.join(map(str,h))
                fields=rows.pop((k,m,code,mark))
                if d24 and fields==['exception']:
                    assert (k,m,code,mark)==(12,5,'0000001206','012')
                    cnt['exception']+=1
                    continue
                if not d24:
                    assert int(fields.pop(0))==lifts
                edits=verify(g,m,fields)
                if d24:
                    for e in combinations(h,2):
                        if g[e] in h or g[e]>=m:
                            assert e not in edits
                else:
                    assert sum(1+len(set(e)&set(h)) for e in edits)<=3
                cnt[k]+=1
    assert not rows
    print(name,dict(cnt),flush=True)


def normal(m,p):
    # p is a multiset of sorted input triples with their half-weights.
    by=defaultdict(list)
    for i in range(m):
        by[tuple(sorted((w,e.count(i)) for e,w in p if i in e))].append(i)
    best=None
    relabel=[]
    for order in product(*(permutations(by[k]) for k in sorted(by))):
        flat=sum(order,())
        move=tuple(flat.index(i) for i in range(m))+(m,m+1)
        cand=tuple(sorted((tuple(sorted(move[i] for i in e)),w) for e,w in p))
        if best is None or cand<best:
            best=cand
            relabel=[]
        if best==cand:
            relabel.append(move)
    return (m,best),relabel


def supports():
    # Partition 7 into weights of bidirectional pairs, T and U, plus single arrows.
    def edges(m,sizes,prefix=()):
        if not sizes:
            yield m,prefix
            return
        n=sizes[0]
        for fresh in range(n+1):
            for sub in combinations(range(m),n-fresh):
                e=sub+tuple(range(m,m+fresh))
                if e not in prefix:
                    yield from edges(m+fresh,sizes[1:],prefix+(e,))
    out={}
    for b,t,u in product(range(4),range(4),range(3)):
        single=7-2*b-2*t-3*u
        if single<0 or single>3*(t+u):
            continue
        for m,es in edges(0,[2]*b+[3]*(t+u)):
            basis=[(tuple(sorted((i,i,j))),1) for x,y in es[:b] for i,j in [(x,y),(y,x)]]
            basis.extend((tri,2+(a>=t)) for a,tri in enumerate(es[b:]))
            avail=sorted({e for e3 in es[b:] for e in combinations(e3,2)}-set(es[:b]))
            for chosen in combinations(avail,single):
                for repeats in product(*chosen):
                    key,moves=normal(m,basis+[(tuple(sorted((*e,i))),1) for e,i in zip(chosen,repeats)])
                    out[key]=len(moves)
    return out


def check14(exe):
    pats=supports()
    seen=defaultdict(set)
    counts=Counter()
    for row in (root/'cert14.tsv').read_text().splitlines():
        ms,code,*edits=row.split()
        m=int(ms)
        g=parse(m,code)
        bad=errors(g,m)
        assert len(bad)==7 and set(sum(bad,()))==set(range(m))
        assert len(verify(g,m,edits))<=3
        e=Counter(tuple(sorted(tri)) for tri in bad)
        key,moves=normal(m,list(e.items()))
        assert pats[key]==len(moves)
        orbit=set()
        for p in moves:
            q=tuple(p.index(i) for i in range(m))
            orbit.add(bytes(p[g[q[i],q[j]]] for i,j in combinations(range(m),2)))
        assert seen[key].isdisjoint(orbit)
        seen[key].update(orbit)
        counts[m]+=1
    inp=[]
    for m,pat in sorted(pats):
        inp.append(f'{m} {len(pat)} '+' '.join(f'{i} {j} {k} {w}' for (i,j,k),w in pat))
    expected=[len(seen[k]) for k in sorted(pats)]
    if exe:
        result=subprocess.run([exe],input='\n'.join(inp)+'\n',text=True,capture_output=True,check=True)
        assert list(map(int,result.stdout.split()))==expected
        print('Independent C++ counts match for every pattern.')
    print('D=14 patterns',len(pats),'orbits',sum(counts.values()),'fixed',sum(expected),
          'labelled',sum(len(seen[k])*factorial(k[0])//v for k,v in pats.items()))


if __name__=='__main__':
    marked(False)
    marked(True)
    check14(sys.argv[1] if len(sys.argv)>1 else None)

"""Generate weighted failure patterns for exact D=16 by incidence matrices.
Vertex permutations act on columns. Order of rows within each colour is free.
"""
from collections import Counter,defaultdict
from itertools import combinations, product, permutations
from pathlib import Path

root=Path(__file__).resolve().parent

# B = two directed failures, A = single (source first).
# T, U give two or three different values.
def normal(m,edges,group=False):
    rows=defaultdict(list)
    for c,e in edges:
        rows[c].append(tuple(0 if j not in e else (2 if c=='A' and j==e[0] else 1)
                             for j in range(m)))
    best=None
    perms=[]
    for perm in product(*(permutations(rows[c]) for c in sorted(rows))):
        cols=tuple(zip(*sum(perm,())))
        key=tuple(sorted(cols))
        if best is None or key<best:
            best=key
            perms=[]
        if group and key==best:
            blocks=[tuple(i for i,k in enumerate(cols) if k==v) for v in sorted(set(key))]
            for p in product(*(permutations(b) for b in blocks)):
                perms.append(sum(p,()))
    code=(''.join(sorted(c for c,e in edges)),best)
    if not group: return code
    base=perms[0]
    return sorted({tuple(p[base.index(i)] for i in range(m)) for p in perms})


def make():
    pool={(0,()): (0,())}
    for _ in range(4):
        old=list(pool.values())
        for m,es in old:
            cost=sum(2+(c=='U') for c,e in es)
            for c,s in [('B',2),('T',3),('U',3)]:
                if es and c<es[-1][0] or cost+2+(c=='U')>8: continue
                for k in range(s+1):
                    for sub in combinations(range(m),s-k):
                        e=sub+tuple(range(m,m+k))
                        if any(v==e for _,v in es): continue
                        nxt=es+((c,e),)
                        pool.setdefault(normal(m+k,nxt),(m+k,nxt))
    out={}
    for m,es in pool.values():
        q=8-sum(2+(c=='U') for c,e in es)
        if not m: continue
        available=sorted({p for c,e in es if c!='B' for p in combinations(e,2)}-
                         {e for c,e in es if c=='B'})
        for cells in combinations(available,q):
            for flip in product((0,1),repeat=q):
                add=tuple(('A',e[::-1] if f else e) for f,e in zip(flip,cells))
                p=es+add
                out.setdefault(normal(m,p),(m,p))
    return sorted(out.values())


def eliminated(p):
    isolated=[e for c,e in p if all(not set(e)&set(t) for _,t in p if e!=t)]
    b=sum(c=='B' for c,e in p)
    return len(isolated)>b


def string(p):
    return ' '.join(c+''.join(format(j,'x') for j in e) for c,e in p)


def read(s):
    return tuple((x[0],tuple(int(i,16) for i in x[1:])) for x in s.split())


def run():
    rows=make()
    counts=Counter()
    with (root/'patterns16.tsv').open('w',encoding='ascii',newline='\n') as f:
        for i,(m,p) in enumerate(rows):
            tag='lemma' if eliminated(p) else 'check'
            counts[m,tag]+=1
            assert tag=='lemma' or m<=10
            f.write(f'{i}\t{m}\t{tag}\t{string(p)}\n')
    print('m  shapes  by-lemma  to-check  cells  raw-tables-per-shape')
    for m in sorted({m for m,p in rows}):
        l,r=counts[m,'lemma'],counts[m,'check']
        print(m,l+r,l,r,m*(m-1)//2, (m+2)**(m*(m-1)//2) if r else '-')
    print('total',len(rows),'lemma',sum(eliminated(p) for m,p in rows),
          'remaining',sum(not eliminated(p) for m,p in rows))


if __name__=='__main__': run()

"""Check coverage by labelled counting and incidence-preserving bijections.
Then check each positive certificate truth-functionally and seek an uncovered
block using a SAT formulation unrelated to the C++ propagation algorithm.
"""
from collections import Counter,defaultdict
from itertools import combinations,product
from math import comb,factorial
from pathlib import Path
from functools import lru_cache
import sys

if not __debug__:raise RuntimeError('enable assertions')
root=Path(__file__).resolve().parent
digits='0123456789ab'
def pairs(n):return list(combinations(range(n),2))

def read_shape(s):
    out={}
    for token in s.split():
        c=token[0]
        x,y,*more=map(digits.index,token[1:])
        def add(i,j,k,w):
            e=tuple(sorted((i,j,k)))
            assert e not in out
            out[e]=w
        if c in ('T','U'):
            z,=more
            assert x<y<z
            add(x,y,z,2+(c=='U'))
        else:
            assert not more and c in ('A','B') and x!=y
            add(x,x,y,1)
            if c=='B':add(y,y,x,1)
    return out

def disposition(m,p):
    assert set(sum(p.keys(),()))==set(range(m)) and sum(p.values())==8
    triples={frozenset(e) for e in p if len(set(e))==3}
    arrows={(e[1],e[0] if e[0]!=e[1] else e[2]) for e in p if len(set(e))==2}
    rev=set()
    for a,b in arrows:
        if (b,a) in arrows:rev.add(frozenset((a,b)))
        else:assert any({a,b}<=e for e in triples)
    sets={frozenset(e) for e in p}
    iso=sum(all(t==e or t.isdisjoint(e) for t in sets) for e in sets)
    return 'lemma' if iso>len(rev) else 'check'

def census():
    # In all label sets count T/U triples, then single arrows, then B.
    # With four triples no directed single is available. At most three
    # triples need be chosen explicitly for their pair-union size.
    totals=[]
    for m in range(13):
        J=comb(m,2)
        tri=[sum(1<<pairs(m).index(e) for e in combinations(t,2))
             for t in combinations(range(m),3)]
        full=0
        for t in range(5):
            hist=Counter()
            if t==4:hist[0]=comb(len(tri),4)
            else:
                for ts in combinations(tri,t):
                    u=0
                    for mask in ts:u|=mask
                    hist[u.bit_count()]+=1
            for high in range(t+1):
                for s in range(min(J,8-2*t-high)+1):
                    left=8-2*t-high-s
                    if left%2:continue
                    full+=comb(t,high)*2**s*comb(J-s,left//2)*sum(h*comb(q,s) for q,h in hist.items())
        totals.append(full-sum(comb(m,j)*v for j,v in enumerate(totals)))
    return totals

def degrees(m,p):
    return tuple(tuple(sorted((w,e.count(i)) for e,w in p.items() if i in e)) for i in range(m))

def maps(m,p,q):
    # At each step compare the traces of all weighted multisets on the
    # chosen vertices. Multiplicity matters for repeated inputs.
    left,right=degrees(m,p),degrees(m,q)
    if sorted(left)!=sorted(right):return
    seq=[]
    while len(seq)<m:
        def score(x):
            return (sum(any(y in seq for y in e) for e in p if x in e),-left.count(left[x]),len(left[x]))
        seq.append(max(set(range(m))-set(seq),key=score))
    def trace(edges,order):
        return sorted((w,tuple(e.count(x) for x in order)) for e,w in edges.items())
    goal=[trace(p,seq[:i+1]) for i in range(m)]
    def rec(t):
        l=len(t)
        if l==m:
            yield tuple(t[seq.index(i)] for i in range(m))
            return
        for a in range(m):
            if a in t or left[seq[l]]!=right[a]:continue
            if trace(q,t+[a])==goal[l]:yield from rec(t+[a])
    yield from rec([])

def patterns():
    records={}
    known=defaultdict(list)
    totals=[0]*13
    for line in (root/'patterns16.tsv').read_text().splitlines():
        k,ms,kind,words=line.split('\t')
        m=int(ms)
        assert 2<=m<=12 and k not in records
        p=read_shape(words)
        assert disposition(m,p)==kind
        key=tuple(sorted(degrees(m,p)))
        for q in known[key]:assert next(maps(m,p,q),None) is None
        known[key].append(p)
        aut=list(maps(m,p,p))
        assert aut and len(set(aut))==len(aut) and factorial(m)%len(aut)==0
        totals[m]+=factorial(m)//len(aut)
        records[k]=(m,p,kind,aut)
    assert totals==census()
    print('all labelled candidate shapes by m (0..12)',totals,flush=True)
    return records

def table(m,code):
    n=m+2
    assert len(code)==comb(m,2)
    a=[[i if i==j else None for j in range(n)] for i in range(n)]
    for j in range(n):a[m][j]=a[j][m]=j
    for j in range(n):a[m+1][j]=a[j][m+1]=m+1
    for (i,j),x in zip(pairs(m),code):
        a[i][j]=a[j][i]=digits.index(x)
        assert a[i][j]<n
    return a

def failed(a):
    d=Counter()
    for i,j,k in product(range(len(a)),repeat=3):
        if a[a[i][j]][k]!=a[i][a[j][k]]:d[tuple(sorted((i,j,k)))]+=1
    assert all(v%2==0 for v in d.values())
    return {e:v//2 for e,v in d.items()}

@lru_cache(None)
def columns(m):
    # Bit b represents an assignment to m Boolean variables.
    return [sum(1<<b for b in range(1<<m) if (b>>i)&1) for i in range(m)]+[(1<<(1<<m))-1]

def verify(m,a,edits):
    sig=columns(m)
    ok=sig[m]
    for i,j in pairs(m):
        if a[i][j]<=m: ok &= ~(sig[a[i][j]]^(sig[i]&sig[j]))
    assert ok>0
    b=[row[:] for row in a]
    changed=set()
    for e in edits:
        i,j,v,*why=map(digits.index,e)
        assert i<j<m and v!=a[i][j] and (i,j) not in changed
        changed.add((i,j))
        both=ok&sig[i]&sig[j]
        if v<m:
            assert not why and (ok&sig[v])==both
        else:
            r,s=why
            assert r<s<m and v==a[r][s]==m+1
            assert both&sig[r]&sig[s]==both
        b[i][j]=b[j][i]=v
    assert not failed(b)
    return changed

def expand(m,code,aut):
    a=table(m,code)
    answer=set()
    for move in aut:
        order=[move.index(i) for i in range(m)]
        f=move+(m,m+1)
        answer.add(''.join(digits[f[a[order[i]][order[j]]]] for i,j in pairs(m)))
    return answer

def uncovered(m,p,seen):
    # One-hot unordered cells. For a successful triple use one common
    # result vector. Each defective distinct triple gets three result
    # vectors and an equality test for each of their three comparisons.
    from pysat.solvers import Solver
    from pysat.formula import IDPool
    pool=IDPool()
    n=m+2
    with Solver(name='cadical195') as s:
        add=s.add_clause
        top=pool.id()
        add([top])
        def fresh():
            v=[pool.id() for _ in range(n)]
            add(v)
            for x,y in combinations(v,2):add([-x,-y])
            return v
        A={e:fresh() for e in pairs(m)}
        def cell(x,y):
            if x>y:x,y=y,x
            if x<y<m:return A[x,y]
            val=y if y==m+1 else x
            return [top if j==val else -top for j in range(n)]
        for (x,y),v in A.items():
            for z,lit in enumerate(v):
                for u in (x,y):
                    ab=cell(u,z)[z]
                    add([-lit,-ab if tuple(sorted((x,y,u))) in p else ab])
        for x,y,z in combinations(range(m),3):
            w=p.get((x,y,z),0)
            r=[fresh() for _ in range(3 if w else 1)]
            for (i,j,k),out in zip([(x,y,z),(x,z,y),(y,z,x)],r if w else r*3):
                for l,lit in enumerate(A[i,j]):
                    for v,t in enumerate(cell(l,k)):
                        if t!=-top:add([-lit,-t,out[v]])
            if w:
                eq=[]
                for a,b in combinations(r,2):
                    h=pool.id()
                    for l,t in zip(a,b):
                        add([-l,-t,h])
                        add([-h,-l,t])
                    eq.append(h)
                if w==2:
                    add(eq)
                    for l,t in combinations(eq,2):add([-l,-t])
                else:
                    assert w==3
                    for h in eq:add([-h])
        for code in sorted(seen):
            add([-lit[digits.index(x)] for lit,x in zip(A.values(),code)])
        if s.solve():
            sol=set(s.get_model())
            return ''.join(digits[next(j for j,v in enumerate(l) if v in sol)] for l in A.values())

def run(sat):
    cases=patterns()
    rows=defaultdict(list)
    for line in (root/'cert16.tsv').read_text().splitlines():
        k,ms,code,*edits=line.split()
        assert k in cases and cases[k][0]==int(ms) and cases[k][2]=='check'
        rows[k].append((code,edits))
    counts={}
    for line in (root/'counts16.tsv').read_text().splitlines():
        k,*values=line.split()
        assert k not in counts
        counts[k]=tuple(map(int,values))
    totals=defaultdict(Counter)
    bylen=Counter()
    for k,(m,p,tag,aut) in cases.items():
        z=totals[m]
        z[tag]+=1
        if tag=='lemma':continue
        seen=set()
        for code,edits in rows[k]:
            a=table(m,code)
            assert failed(a)==p
            assert 1<=len(verify(m,a,edits))<=7
            orbit=expand(m,code,aut)
            assert not (seen&orbit)
            seen.update(orbit)
            bylen[len(edits)]+=1
        assert counts.pop(k)==(len(aut),len(seen),len(rows[k]))
        z['fixed']+=len(seen)
        z['orbits']+=len(rows[k])
        z['labelled']+=len(seen)*(factorial(m)//len(aut))
        if sat:
            model=uncovered(m,p,seen)
            if model is not None:raise AssertionError(('missing',k,m,model))
        if int(k)%200==0:print('verified through',k,flush=True)
    assert not counts
    print('m lemma check fixed orbits labelled (last three for residual cases only)')
    for m,z in sorted(totals.items()):print(m,*(z[k] for k in ('lemma','check','fixed','orbits','labelled')))
    print('totals',dict(sum(totals.values(),Counter())))
    print('supplied lengths',sorted(bylen.items()))
    print('SAT complement checks:', 'all UNSAT' if sat else 'skipped')
if __name__=='__main__':run('--sat' in sys.argv)

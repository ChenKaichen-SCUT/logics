"""Finite falsification attempts for paper.tex. Run with python -B tests/core.py."""
from itertools import product, permutations, combinations
from functools import lru_cache
from collections import deque, Counter
from math import comb
from pathlib import Path
import json

BASE = Path(__file__).resolve().parents[1]
def shapes(seq):
    if len(seq) == 1:
        yield seq[0]
    for s in range(1,len(seq)):
        for a in shapes(seq[:s]):
            for b in shapes(seq[s:]):
                yield a,b

def leaves(t):
    return leaves(t[0])+leaves(t[1]) if isinstance(t,tuple) else (t,)

def splits(t):
    if not isinstance(t,tuple):
        return []
    u,v=t
    return [(frozenset(leaves(u)),frozenset(leaves(v)))] + splits(u)+splits(v)

def evaluate(t,mul,env):
    if not isinstance(t,tuple):
        return env[t]
    return mul(evaluate(t[0],mul,env), evaluate(t[1],mul,env))

def shape(t):
    return (shape(t[0]),shape(t[1])) if isinstance(t,tuple) else '*'

def distributions(tab,n):
    @lru_cache(None)
    def dist(t):
        if t=='*':
            return (1,)*n
        bins=[0]*n
        for a,na in enumerate(dist(t[0])):
            for b,nb in enumerate(dist(t[1])):
                bins[tab[a*n+b]]+=na*nb
        return tuple(bins)
    return dist

def root_D(tree,n,t):
    dist=distributions(t,n)
    return sum(i*j for a,i in enumerate(dist(shape(tree[0])))
               for b,j in enumerate(dist(shape(tree[1]))) if t[n*a+b]!=t[n*b+a])

def repair(root,n,t,D):
    k=len(leaves(root))
    original=distributions(t,n)
    marks=set()
    def visit(s):
        if s=='*':
            return range(n)
        I,J=map(visit,s)
        m=len(leaves(s))
        # count/n^m >= (D/n^k)^((m-1)/(k-1))/n
        keep={a for a,c in enumerate(original(s))
              if c**(k-1)*n**(m-1)>=D**(m-1)}
        new={(a,b) for a in I for b in J if t[a*n+b] not in keep}
        assert len(new)**(k-1)<=D*n**(k-2)
        marks.update(new)
        return keep
    a,b=map(shape,root)
    if D>=n:
        I,J=visit(a),visit(b)
        z=0
        marks.update((i,z) for i in range(n))
    else:
        I,J=({i for i,c in enumerate(original(u)) if c} for u in (a,b))
        z=0
        for _ in range(k):
            z=t[z*n+z]
    marks.update((i,j) for i in I for j in J if t[i*n+j]!=t[j*n+i])
    changes=marks|{(j,i) for i,j in marks}
    out=list(t)
    for i,j in changes:
        out[i*n+j]=z
    cost=sum(x!=y for x,y in zip(t,out))
    assert root_D(root,n,out)==0
    if D<n:
        assert cost<=2*D
    else:
        assert cost**(k-1)<=(2*k)**(k-1)*D*n**(k-2)
    return cost

def e4531(n,t,D):
    m=Counter(t)
    c=[sum(t[a*n+b]!=t[b*n+a] for b in range(n)) for a in range(n)]
    assert D==sum(m[a]*c[a] for a in range(n))
    H={a for a in range(n) if m[a]>=c[a]}
    out=[a if a in H else min(H) for a in t]
    for a,b in combinations(range(n),2):
        if a in H or b in H:
            out[a*n+b]=out[b*n+a]
    cost=sum(x!=y for x,y in zip(t,out))
    assert cost<=sum(min(m[a],c[a]) for a in range(n))<=D
    assert cost**2<=D*n and root_D((0,(1,2)),n,out)==0
    return cost

def exact(n,tree):
    # Exhaust all labelled input tables and all fixed-size exact targets.
    words=list(product(range(n),repeat=n*n))
    P,Q=tree
    k=len(leaves(tree))
    # Count violations by evaluating both words on all tuples, independently of dist.
    def direct(f):
        op=lambda a,b:f[a*n+b]
        return sum(evaluate(tree,op,e)!=evaluate((Q,P),op,e)
                   for e in product(range(n),repeat=k))
    ds=[direct(f) for f in words]
    dist={f:0 for f,D in zip(words,ds) if not D}
    q=deque(dist)
    eq=len(q)
    while q:
        f=q.popleft()
        for i,a in enumerate(f):
            for b in range(n):
                if a==b:
                    continue
                g=f[:i]+(b,)+f[i+1:]
                if g not in dist:
                    dist[g]=dist[f]+1
                    q.append(g)
    assert len(dist)==len(words)
    gap=0
    witness=None
    for f,D in zip(words,ds):
        assert D==root_D(tree,n,f)
        cost=repair(tree,n,f,D)
        if k==3:
            cost=e4531(n,f,D)
        assert dist[f]<=cost
        if cost-dist[f]>gap:
            gap=cost-dist[f]
            witness=(f,D,dist[f],cost)
    print(f'n={n} tree={tree} tables={len(words)} exact={eq} max_ed={max(dist.values())} max_algorithm_gap={gap} sample={witness}')

def block_tests():
    count=gates=0
    for k in range(2,9):
        for tree in shapes(tuple(range(k))):
            count+=1
            for q in [2,3]:
                n=2*q+1
                f=[a if a and b and (a-1)//q==(b-1)//q else 0
                   for a,b in product(range(n),repeat=2)]
                assert root_D(tree,n,f)==2*q**(k-1)*(q-1)
                def assign(t,a,b):
                    if not isinstance(t,tuple):
                        return {t:a}
                    return assign(t[0],a,b)|assign(t[1],b,a)
                for a,b in combinations(range(1,q+1),2):
                    calls=set()
                    def op(i,j):
                        calls.add((i,j))
                        return f[i*n+j]
                    e=assign(tree,a,b)
                    assert evaluate(tree,op,e)!=evaluate(tree[::-1],op,e)
                    assert calls=={(a,b),(b,a)}
            n=6
            f=[0]*(n*n)
            for a,b in [(2,3),(4,5)]:
                f[n*a+a]=a
                f[n*b+b]=b
                f[n*a+b]=1
            assert root_D(tree,n,f)==4
            if shape(tree[0])==shape(tree[1]):
                continue
            n=2*k
            f=[0]*(n*n)
            labels=iter(range(2,n))
            def gate(s):
                if not isinstance(s,tuple):
                    return next(labels)
                a,b=map(gate,s)
                f[n*a+b]=c=next(labels)
                return c
            a,b=map(gate,sorted(tree,key=lambda u:-len(leaves(u))))
            assert root_D(tree,n,f)==0
            f[n*a+b]=1
            assert root_D(tree,n,f)==1
            gates+=1
    print('block tests k=2..8 shapes',count,'unequal-shape D=1 tests',gates)

def negative(L,R,p,exhaust=False):
    k=len(leaves(L))
    K=frozenset(range(k))
    P,Q=next(t for t in splits(L)[1:] if t not in splits(R)[1:])
    x,y,z=min(P),min(Q),min(K-P-Q)
    roles=[x,z,y]+sorted(K-{x,y,z})
    # Zero is None, terminals are bare integers.
    def op(a,b):
        if not isinstance(a,tuple) or not isinstance(b,tuple):
            return None
        A,i,u=a
        B,j,v=b
        if A&B:
            return None
        if next(r for r in roles if r in A|B) in B:
            i,j,u=j,i,v
        if (A,B)==(P,Q):
            u=tuple((value+(h==(i+j)%p))%p for h,value in enumerate(u))
        if x in A and z in B or z in A and x in B:
            u=u[j:]+u[:j]
        return u[0] if A|B==K else (A|B,i,u)
    W=list(product(range(p),repeat=p+1))
    N=len(W)
    hits=[set(),set()]
    coeff=[(1,0),(0,1),(-1,1)]+[(j,1) for j in range(1,k-2)]
    for u,v in product(W,repeat=2):
        e={}
        for a,(s,t) in zip(roles,coeff):
            w=tuple((s*i+t*j)%p for i,j in zip(u,v))
            e[a]=(frozenset([a]),w[0],w[1:])
        vals=[]
        for h,term in enumerate([L,R]):
            def trace(a,b):
                assert (a,b) not in hits[h]
                hits[h].add((a,b))
                return op(a,b)
            vals.append(evaluate(term,trace,e))
        assert vals==[(u[v[0]+1]+1)%p,u[v[0]+1]]
    assert all(len(H)==(k-1)*N*N for H in hits)
    if exhaust:
        allpts=[None]+list(range(p))+[(frozenset(S),w[0],w[1:]) for j in range(1,k)
                for S in combinations(range(k),j) for w in W]
        idx={a:i for i,a in enumerate(allpts)}
        table=[[idx[op(a,b)] for b in allpts] for a in allpts]
        total=sum(evaluate(L,lambda a,b:table[a][b],e)!=evaluate(R,lambda a,b:table[a][b],e)
                  for e in product(range(len(allpts)),repeat=k))
        assert total==2*N**k//p
    return len(hits[0]&hits[1])

def signature_and_negative():
    groups={}
    for k in range(2,7):
        groups={}
        for perm in permutations(range(k)):
            for t in shapes(perm):
                sig=frozenset(splits(t)[1:])
                assert len(sig)==k-2
                assert groups.setdefault(sig,frozenset(t))==frozenset(t)
        print('signatures k=',k,'classes=',len(groups))
    from catalogue import records
    bad=0
    for i,raw,L,R in records():
        if set(leaves(L))!=set(leaves(R)) or L==R or L[::-1]==R:
            continue
        def ren(t):
            return tuple(map(ren,t)) if isinstance(t,tuple) else leaves(L).index(t)
        overlap=negative(ren(L),ren(R),2,True)
        print(i,"shared cells",overlap)
        assert 0<=overlap<=64
        bad+=1
    assert bad==13
    print('13 laws p=2, n=51, direct D=512 of 51^3, selected 64, incidence <=2')
    examples=[(((0,1),(2,3)),((0,1),(3,2))),(((0,1),(2,3)),(0,((1,2),3))),
              ((0,((1,2),3)),(((3,1),2),0))]
    for L,R in examples:
        print('p=3 k=4 selected 6561',L,R,'cells read in both trees',negative(L,R,3))

def more():
    for n in range(2,10):
        f=lambda x,y: x if not y else 0
        assert sum(f(x,f(y,z))!=x for x,y,z in product(range(n),repeat=3))==(n-1)**2
        assert sum(f(x,y)!=x for x,y in product(range(n),repeat=2))==(n-1)**2
    for k in range(3,9):
        for n in range(3,22):
            tree=1
            for j in range(2,k):
                tree=tree,j
            for q in range(1,n-1):
                r=n-1-q
                f=[a if 1<=a<=r<b else 0 for a,b in product(range(n),repeat=2)]
                assert root_D((0,tree),n,f)==r*q**(k-1)
            for t in set([0,1,n-2,n-1,n,n+1,n**k]+
                         [n*s**(k-1)+i for s in range(1,n) for i in (-1,0,1)]):
                if t<=n:
                    assert 3*min(t,n-2)>=t
                else:
                    q=min(max(s for s in range(n+1) if n*s**(k-1)<=t),(n-1)//2)
                    r=n-1-q
                    assert r*q**(k-1)<=t and (12*r*q)**(k-1)>=t*n**(k-2)
    print('E4/E12 n=2..9. Left comb n=3..21 k=3..8 all q with r=n-1-q and budget breakpoints.')

if __name__=='__main__':
    assert __debug__
    for n in range(1,4):
        for root in [(0,1),(0,(1,2)),((0,1),(2,3)),(0,((1,2),3)),(0,(1,(2,3)))]:
            exact(n,root)
    block_tests()
    more()
    signature_and_negative()
    print('PASS')

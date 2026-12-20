"""Independent finite stress tests, not premises of the two stability theorems."""
import csv
from collections import Counter
from itertools import product, combinations, permutations
from pathlib import Path
from pysat.card import CardEnc
from pysat.formula import IDPool
from pysat.solvers import Solver

if not __debug__:
    raise RuntimeError("Enable assertions")
root = Path(__file__).resolve().parent
nuc = '0cpqtzi'
loc = 'uxyfgcpqtzUXYi'
forced = ('UX','UY','xf','yg','fg')


def seed():
    # Build the mixed rows from maximal lower bounds in the six-element poset.
    low = {v:set('0'+v) for v in '0cpqt'}
    low['t'].add('c')
    low['z'] = set('0cpqtz')
    sig = {**low, **dict(zip('uxyfg', map(set, ['0c','0cp','0cq','0cpt','0cqt'])))}
    def bottom(a,b):
        if a==b or b=='z': return a
        if a=='z': return b
        if a not in low and b not in low:
            return {'fx':'x','gy':'y','fg':'t'}.get(''.join(sorted((a,b))),'u')
        common = sig[a]&sig[b]
        v, = [e for e in common if common<=low[e]]
        return v
    proj = dict(zip('UXYi','uxy0'))
    A = {}
    for a,b in product('0'+loc,repeat=2):
        v = bottom(proj.get(a,a),proj.get(b,b))
        A[a,b] = {x:k for k,x in proj.items()}[v] if a in proj and b in proj else v
    return A


def bad(labels,op):
    return [(a,b,c) for a,b,c in product(labels,repeat=3) if op[op[a,b],c]!=op[a,op[b,c]]]


def make(m,r,pad):
    B=seed()
    labels=['0']+[(a,v) for a in range(m) for v in loc]+[(~j,d) for j in range(r) for d in nuc[1:]]
    if pad: labels+=['A','B','C','M']
    op={}
    def mul(x,y):
        if x==y: return x
        if x=='0' or y=='0': return '0'
        if isinstance(x,str) or isinstance(y,str):
            if isinstance(x,str) and isinstance(y,str):
                return {'AB':'A','AC':'B','BC':'C'}.get(''.join(sorted((x,y))),'0')
            return '0'
        a,v=x
        b,w=y
        if min(a,b)>=0 and a!=b: return '0'
        t=B[v,w]
        return (max(a,b),t) if t!='0' else '0'
    for x,y in product(labels,repeat=2):
        op[x,y]=mul(x,y)
    return labels,op


def relaxed_order(labels,A,m,budget):
    # Every actual repair gives a model. Only the five critical products
    # must still have specified meets if their original cells are dropped.
    pool=IDPool()
    ls=range(len(labels))
    pos={v:i for i,v in enumerate(labels)}
    order=[[pool.id() for _ in ls] for _ in ls]
    pairs=list(combinations(ls,2))
    drop={p:pool.id() for p in pairs}
    with Solver(name='cadical195') as s:
        add=s.add_clause
        for i in ls: add([order[i][i]])
        for i,j in pairs: add([-order[i][j],-order[j][i]])
        for i,j,k in product(ls,repeat=3):
            if i!=j and j!=k and i!=k: add([-order[i][j],-order[j][k],order[i][k]])
        def require(lit,i,j,v):
            for z in (i,j): add([-lit,order[v][z]])
            for z in ls:
                add([-lit,-order[z][i],-order[z][j],order[z][v]])
        for i,j in pairs:
            require(-drop[i,j],i,j,pos[A[labels[i],labels[j]]])
        for a in range(m):
            for x,y in forced:
                choices=[pool.id() for _ in ls]
                add(choices)
                for v in ls: require(choices[v],pos[a,x],pos[a,y],v)
        s.append_formula(CardEnc.atmost(list(drop.values()),budget,vpool=pool).clauses)
        return s.solve()


def shared():
    B=seed()
    with (root.parent/'work4/table15.tsv').open(encoding='utf-8-sig') as f:
        rows=csv.reader(f,delimiter='\t')
        labels=next(rows)[1:]
        actual={(row[0],v):val for row in rows for v,val in zip(labels,row[1:])}
    assert B==actual
    fails=bad(labels,B)
    assert Counter(''.join(sorted(e)) for e in fails)==Counter({''.join(sorted(v+'fg')):4 for v in 'uxyUXY'})
    assert set(labels)-set(sum(fails,()))==set(nuc)
    assert len(bad('0cpqtzuxyfg',B))==12
    cols={x:''.join(B[d,x] for d in 'cpqti') for x in loc}
    for p,t in zip(forced,'UUxyt'):
        want=''.join(min((a,b),key='0cpqti'.index) for a,b in zip(*map(cols.get,p)))
        assert [x for x in loc if cols[x]==want]==[t]
    print('seed matches all 225 cells. D=12,24. columns',cols)
    for m,r,pad in [(1,1,0),(1,2,1),(2,1,1),(2,2,1),(3,2,0)]:
        labels,A=make(m,r,pad)
        assert len(labels)==1+14*m+6*r+4*pad
        assert all(A[a,b]==A[b,a] for a,b in A) and all(A[a,a]==a for a in labels)
        assert len(bad(labels,A))==24*m+4*pad
        if not pad:
            flat=A.copy()
            for a in range(m):
                for x,y in product(loc,repeat=2): flat[(a,x),(a,y)]='0'
            assert not bad(labels,flat)
        # Feasibility control: no cost restriction.
        assert relaxed_order(labels,A,m,len(A))
        assert not relaxed_order(labels,A,m,m*r-1)
        print('m r pad',m,r,pad,'n',len(labels),'relaxation UNSAT at',m*r-1,'unbounded SAT',flush=True)


def icbrt(b):
    r=round(b**(1/3))
    while r**3>b: r-=1
    while (r+1)**3<=b: r+=1
    return r


def pieces(q):
    a=next(a for a in range(3) if (q-4*a)%6==0)
    b=(q-4*a)//6
    assert b>=0
    if b==0: return a,[]
    h=icbrt(b-1)+1
    top,rest=divmod(b,h*h)
    mid,lo=divmod(rest,h)
    return a,[t for t in [(h,h,top),(h,1,mid),(1,1,lo)] if min(t)>0]


def fillers():
    for q in [0,*range(4,20002,2)]:
        a,ts=pieces(q)
        assert 4*a+6*sum(x*y*z for x,y,z in ts)==q
        assert 3*a+sum(map(sum,ts))<=6*(icbrt((q-1)//6)+1)+7 if q else not ts
    for sizes in product(range(1,6),repeat=3):
        labels=[(i,j) for i,n in enumerate(sizes) for j in range(n)]
        op={(a,b): min(a,b) if a[0]==b[0] else a if (b[0]-a[0])%3==1 else b
            for a,b in product(labels,repeat=2)}
        assert len(bad(labels,op))==6*sizes[0]*sizes[1]*sizes[2]
    for n in range(96,301):
        for k in range(24, n**3//8000+1,2):
            if k==26: continue
            m,r=max(1,min(n,k)//48),n//16
            a,ts=pieces(k-24*m)
            assert 1+14*m+6*r+3*a+sum(map(sum,ts))<=n and 3072*m*r>=n*min(n,k)
    for s in range(3,50,2):
        L=range(s)
        t={(a,b):((a+b)*pow(2,-1,s))%s for a,b in product(L,repeat=2)}
        assert len(bad(L,t))==s**3-s*s
        demanded=set()
        for a,b in combinations(L,2):
            v=t[a,b]
            for x in (a,b):
                key=tuple(sorted((x,v)))+(v,)
                assert t[x,v]!=v and key not in demanded
                demanded.add(key)
    print('filler q=0 and even 4..20000. cyclic sizes 1..5. sparse n=96..300. odd midpoint 3..49.')


def steiner():
    for d in range(2,8):
        n=2**d-1
        L=range(1,n+1)
        t={(i,j):i^j if i!=j else i for i,j in product(L,repeat=2)}
        assert all(len({t[a,x] for x in L})==n for a in L)
        assert len(bad(L,t))==3*n*(n-1)
        assert Counter(a^b for a,b in product(L,repeat=2))=={v:n-(v!=0) for v in range(n+1)}
    # All associative targets at order three, no assumptions on diagonals or symmetry.
    L=range(1,4)
    count=0
    for vals in product(L,repeat=9):
        t=dict(zip(product(L,repeat=2),vals))
        if bad(L,t): continue
        count+=1
        e={a:sum(t[a,x]!=a^x for x in L) for a in L}
        for a,b in t:
            assert sum(t[t[a,b],x]!=(a^b^x) for x in L)<=e[a]+e[b]
    print('Steiner d=2..7. composition inequality for all',count,'labelled semigroups on three points.')


def translate_test():
    # Attack the more general lemma with cyclic groups, a Klein four group,
    # and a noncommutative group. Labelled tests here are only corroboration.
    def groups():
        for n in range(3,9):
            yield 'C'+str(n),range(n),lambda a,b:(a+b)%n
        yield 'K4',range(4),lambda a,b:a^b
        yield 'S3',list(permutations(range(3))),lambda a,b:tuple(a[i] for i in b)
    for name,G,mul in groups():
        count=0
        for n in range(len(G)//2+1,len(G)):
            for L in combinations(G,n):
                vals=Counter(mul(a,b) for a,b in product(L,repeat=2))
                assert all(vals[v]>=2*n-len(G) for v in G)
                # The table of a group of order n, all left/right zero
                # products and the chain meet, labelled in cyclic rotations.
                for k in range(n):
                    Q=L[k:]+L[:k]
                    for law in (lambda i,j:(i+j)%n, lambda i,j:i, lambda i,j:j, min):
                        h={(a,b):Q[law(i,j)] for i,a in enumerate(Q) for j,b in enumerate(Q)}
                        assert not bad(L,h)
                        E=sum(h[a,b]!=mul(a,b) for a,b in h)
                        assert 4*E>=n*(2*n-len(G))
                        count+=1
        print('translation lemma',name,'subset/operation tests',count)


if __name__=='__main__':
    shared()
    fillers()
    steiner()
    translate_test()

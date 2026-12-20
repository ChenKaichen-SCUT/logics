"""Stress the new profile inequalities by summing the original four-variable events.
No baseline experiment is rerun. Float checks have explicit slack.
"""
from itertools import product
from collections import Counter
from random import Random
from remaining import four
from laws import value,law

rng=Random(910232)
tol=1e-10

def check(f,i):
    n=len(f)
    J=range(n)
    long=i in (4519,4520)
    single=i in (4519,3738)
    T=lambda y,z:f[y][z] if single else f[z][y]
    H=[[Counter(f[x][T(y,z)] for z in J).most_common(1)[0][0] if long else f[x][y]
        for y in J] for x in J]
    D=four(f,i)
    err=sum((f[x][T(y,z)]!=f[f[x][w]][y]) if long else
            (f[x][y]!=f[f[x][w]][T(y,z)]) for x,y,z,w in product(J,repeat=4))
    assert D==err
    eps=D/n**4
    cnt=Counter(a for r in f for a in r)
    lam=[min(n,cnt[s])/n**2 for s in J]
    tau=sum(lam)
    sigma=tau if long else 1
    for side in ['both'] if single else ['row','col']:
        P,L,E,G=[],[],[],[]
        def d(a,b):return sum(x!=y for x,y in zip(a,b))/len(a)
        for u in J:
            p=[];l=[]
            if side!='col':
                for y,z in product(J,repeat=2):
                    p.append(H[u][y])
                    l.append(f[u][y] if long else f[u][T(y,z)])
            if side!='row':
                for x,w in product(J,repeat=2):
                    p.append(H[x][u])
                    l.append(f[x][u] if long else f[f[x][w]][u])
            P.append(p);L.append(l)
        for u in J:
            F=lambda k:f[k][u] if side=='col' else f[u][k]
            e=sum(d(L[F(k)],P[u]) for k in J)/n
            a=0
            if long:
                if side=='col':
                    a=sum(f[f[x][w]][u]!=H[x][u] for x,w in product(J,repeat=2))/n**2
                else:
                    a=sum(f[u][T(y,z)]!=H[u][y] for y,z in product(J,repeat=2))/n**2
            E.append(e)
            G.append(e+a)
        assert sum(G)/n<=4*eps+tol
        for u,v in product(J,repeat=2):
            D0=d(P[u],P[v])
            assert (sigma-2*D0)*D0<=G[u]+G[v]+tol
        assert tau*sum(w*d(a,b) for w,a,b in zip(lam,P,L))<=eps+3*sum(E)/n+tol

def grid(k,l,r,i):
    single=i in [4519,3738]
    long=i in [4519,4520]
    n=k*l*r
    S=list(range(k*l))
    a=lambda x:x%k
    b=lambda x:a(x) if single else (x//k)%l
    pool=lambda u,v:[w for w in S if a(w)==u and (single or b(w)==v)]
    template={(a(x),b(y)):rng.choice(pool(a(x),b(y))) for x,y in product(S,repeat=2)}
    f=[[template[a(x),b(y)] if not long or x in S or y in S
        else rng.choice(pool(a(x),b(y))) for y in range(n)] for x in range(n)]
    assert four(f,i)==0
    check(f,i)
    for _ in range(rng.randrange(1,n+1)):
        f[rng.randrange(n)][rng.randrange(n)]=rng.randrange(n)
    check(f,i)

def two_cell_checks():
    for i in (3338,3535,3541,3634,4552,4558,4562,3738,3744):
        exact=0
        for cells in product(range(2),repeat=4):
            f=[cells[:2],cells[2:]]
            if four(f,i):continue
            exact+=1
            J=range(2)
            C=list(zip(*f));S=set(cells)
            if i==3338:
                for u,v,w in product(J,repeat=3):assert C[f[u][f[v][w]]]==C[w]
            if i==3535:assert len(set(C))**2<=2
            if i==3541:assert all(C[f[u][v]]==C[v] for u,v in product(S,J))
            if i==3634:
                for x,y in product(J,repeat=2):
                    if set(C[x])&set(C[y]):assert f[x]==f[y]
            if i in (4552,4558,4562):
                assert all(f[u]==C[u] for u in S)
                if i==4558:assert len({t for u in S for t in f[u]})==1
            if i in (3738,3744):
                assert all(f[f[x][y]]==f[x] for x,y in product(J,repeat=2))
        print(i,'necessary conditions / 16 tables, exact',exact)

def main():
    two_cell_checks()
    for i in (4519,4520,3738,3744):
        for k,l,r in product([1,2,3],[1,2,3],[1,2]):grid(k,l,r,i)
        for _ in range(240):
            n=rng.randrange(2,9)
            m=rng.randrange(1,n+1)
            check([[rng.randrange(m) if rng.random()<.8 else rng.randrange(n)
                    for _ in range(n)] for _ in range(n)],i)
        print(i,'18 exact grids, 18 perturbed grids, 240 random inputs, (1) and (2) OK')
    print('PASS')
if __name__=='__main__':
    assert __debug__
    main()

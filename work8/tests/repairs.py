"""New tests of the sorted charging lemma and simultaneous repairs, no previous enumerations."""
from itertools import product
from collections import Counter
from math import sqrt
from random import Random
from laws import fail,blocks,rare

rng=Random(202612208)
def lemma(n,t,point,g,b0,bad,U,dist):
    J=range(n)
    mu=Counter(x for row in t for x in row)
    w=[min(mu[a],n)/n**2 for a in J]
    tau=sum(w)
    xi=[sum(bad[a])/n for a in J]
    barr=[sum(dist(g[u],b0[s]) for u in J if not bad[s][u])/n for s in J]
    H=b0[min(J,key=lambda s:xi[s]+barr[s])]
    p=[dist(x,H) for x in point]
    delta=sum(dist(x,H) for x in g)/n
    eps=max(sum(dist(point[t[y][z]],g[(y,z)[U]]) for y,z in product(J,repeat=2))/n**2,
            sum(mu[a]*xi[a] for a in J)/n**2,sum(barr)/n)
    assert delta*tau<=2*eps+1e-12
    lam=[min(mu[a]/n**2,p[a]/n) for a in J]
    assert sum(lam)<=15*sqrt(eps)+1e-12
    selected=[a for a in J if mu[a] and p[a]>4*delta and xi[a]<=0.5]
    # Check the stronger intermediate inequality even when eps is large.
    lhs=sum(lam[s]*lam[a] for s,a in product(selected,repeat=2) if p[s]<=p[a])
    assert sum(lam[v] for v in selected)**2/2<=lhs+1e-12 and lhs<=9*eps+1e-12
    return len(selected)

def abstract():
    stats=Counter()
    def dist(x,y):return abs(x-y)
    for bits in product(range(2),repeat=15):
        t=[bits[:2],bits[2:4]]
        bad=[bits[10:12],bits[12:14]]
        stats[lemma(2,t,bits[4:6],bits[6:8],bits[8:10],bad,bits[14],dist)]+=1
    print('binary abstract instances',sum(stats.values()),'selected sizes',sorted(stats.items()))
    R=Counter()
    for _ in range(4000):
        n=rng.choice((3,5,7,11))
        ub=rng.randrange(1,n+1)
        t=[[rng.randrange(ub) if rng.random()<.75 else j for j in range(n)] for i in range(n)]
        point,g,b0=([rng.choice([0,0,0,1,2,4,16])/16 for _ in range(n)] for q in range(3))
        bad=[[rng.random()<.3 for a in range(n)] for s in range(n)]
        R[lemma(n,t,point,g,b0,bad,rng.randrange(2),dist)]+=1
    print('nonuniform abstract samples',sum(R.values()),'selected sizes',sorted(R.items()))

def mode(row):
    return Counter(row).most_common(1)[0][0]
def repair(f,i):
    n=len(f)
    J=list(range(n))
    col=list(zip(*f))
    mu=Counter(v for row in f for v in row)
    eps=fail(f,i)/n**4
    if not eps:
        return 'exact',0
    a=eps**(1/3 if i==4543 else 0.5)
    w=[min(mu[s],n) for s in J]
    def outcome(out,tag):
        assert fail(out,i)==0,(i,tag,f,out)
        changed=sum(x!=y for p,q in zip(f,out) for x,y in zip(p,q))
        return tag,changed
    def clear(S,tag):
        if not S:
            return outcome([[0]*n for x in J],'empty')
        b=min(S)
        g=[[b if x in S or y in S or f[x][y] not in S else f[x][y] for y in J] for x in J]
        return outcome(g,tag)
    def diff(u,v):
        return sum(x!=y for x,y in zip(u,v))
    r=[mode(row) for row in f]
    rho=[n-row.count(r[s]) for s,row in enumerate(f)]
    if i==4543:
        # Find h by weighted averaging over the first auxiliary variable.
        h=min((col[r[s]] for s in J if w[s]),key=lambda g:sum(r[f[z][x]]!=g[x] for x,z in product(J,repeat=2)))
        c=mode(h)
        S={s for s in J if r[s]==c and mu[s]>=n*a}
        if not S:return clear(S,'empty')
        fill=c if c in S else min(S)
        g=[[fill if x in S or y in S else f[x][y] if f[x][y] in S else min(S)
            for y in J] for x in J]
        return outcome(g,'cubic')
    if i==4535:
        G=[[mode([f[x][v] for v in f[y]]) for x in J] for y in J]
        def e(y,z):
            v=f[y][z]
            return diff(col[v],G[y])+diff(f[v],G[y])
        s=min(J,key=lambda s:2*n*diff(col[s],f[s])+sum(e(y,s)+e(s,y) for y in J))
        h=G[s][:]
        S={s for s in J if 2*mu[s]>diff(col[s],h)+diff(f[s],h)}
        if not S:return clear(S,'empty')
        c=mode([h[s] for s in sorted(S)])
        for s in S:h[s]=c
        project=lambda x:x if x in S else min(S)
        out=[[project(h[x] if y in S else h[y] if x in S else f[x][y]) for y in J] for x in J]
        return outcome(out,'symmetric')
    assert i==4517
    G=[[r[f[x][z]] for x in J] for z in J]
    s=min(J,key=lambda s:n*rho[s]+sum(diff(col[f[s][z]],G[z]) for z in J))
    h=col[r[s]]
    bad={s for s in J if r[r[s]]!=r[s]}
    assert sum(w[s] for s in bad)*sum(w)<=4*eps*n**4+1e-8
    S={s for s in J if mu[s]>diff(col[s],h) and mu[s]>=a*n and (s not in bad or mu[s]>=n)}
    F={s for s in S if r[s]==s}
    if not F:return clear(S,'no-fixed')
    b=min(F)
    proj=lambda x:x if x in S else b
    kappa=lambda x:x if x in F else b
    rp=list(map(kappa,r))
    H=[rp[x] if x in S else kappa(h[x]) for x in J]
    out=[[proj(v) for v in row] for row in f]
    for s in S:
        for x in J:
            out[s][x]=rp[s]
            out[x][s]=H[x]
    for x,z in product(set(J)-S,repeat=2):
        if rp[out[x][z]]!=H[x]:
            out[x][z]=H[x]
    assert all(out[x][z] in S and rp[out[x][z]]==H[x] for x,z in product(J,repeat=2))
    return outcome(out,'fixed')

def exercise():
    cases=[]
    for n in (4,7,10,13):
        for _ in range(90):
            f=[[rng.randrange(n) if rng.random()<.15 else 0 for y in range(n)] for x in range(n)]
            cases.append(f)
            f=[[rng.randrange(n) for y in range(n)] for x in range(n)]
            cases.append(f)
            f=[[0]*n for x in range(n)]
            for a in rng.sample(range(n),rng.randrange(1,n)):
                f[a]=[rng.randrange(n)]*n
            cases.append(f)
    cases+= [blocks(i,4517)[0] for i in range(1,5)]+[rare(i,4543)[0] for i in (1,2)]
    for i in (4517,4535,4543):
        tests=[repair(f,i) for f in cases]
        print(i,len(tests),'postconditions',sorted(Counter(t for t,c in tests).items()))
if __name__=='__main__':
    assert __debug__
    abstract()
    exercise()
    print('PASS')

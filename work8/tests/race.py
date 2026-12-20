"""Exact first-step computations for an adaptive tester. Includes nonsymmetric relations."""
from fractions import Fraction as F
from itertools import product
from random import Random

def dist(w):
    return [F(x,sum(w)) for x in w]

def verify(left,right,R):
    n=len(left)
    I=range(n)
    a=[sum(right[v] for v in I if R[u][v]) for u in I]
    b=[sum(left[u] for u in I if R[u][v]) for v in I]
    success,wait,lower=F(),[F(),F()],F()
    dead=0
    for u,v in product(I,repeat=2):
        if not R[u][v]:continue
        gate=(right[v]/n,left[u]/n)
        if a[u]+b[v]==0:
            assert not any(gate)
            dead+=1
            continue
        # Independent first-step equations, one coin per toss.
        fail=1-(a[u]+b[v])/F(2)
        wins=[(rate/F(2))/(1-fail) for rate in (b[v],a[u])]
        assert sum(wins)==1
        share=F()
        for side in range(2):
            wait[side]+=gate[side]/(1-fail)
            share+=gate[side]*wins[side]/2
        assert share>=min(left[u],right[v])/(2*n)
        lower+=min(left[u],right[v])/(2*n)
        success+=share
    assert 0<=lower<=success<=1 and max(wait)<=2
    assert bool(success)==any(left[u]*right[v] and R[u][v] for u,v in product(I,repeat=2))
    return max(wait),success,dead

def main():
    count=dead=zero=0
    worst=0
    for x,y in product(range(6),repeat=2):
        for r in product(range(2),repeat=4):
            t,p,d=verify(dist([x,5-x]),dist([y,5-y]),[r[:2],r[2:]])
            count+=1
            dead+=d
            zero+=not p
            worst=max(worst,t)
    print('two labels / biases multiple of 1/5',count,'zero success',zero,'unreachable bad pairs',dead,'max mean',worst)
    rng=Random(8913)
    trials=0
    def pair(a,b):
        w=[F()]*n
        for u,v in product(I,repeat=2):w[f[u][v]]+=a[u]*b[v]
        return w
    for _ in range(500):
        n=rng.randrange(3,11)
        I=range(n)
        f=[[rng.randrange(n) if rng.random()<.4 else 0 for v in I] for u in I]
        R=[[f[u][v]!=f[v][u] for v in I] for u in I]
        P=[F(1,n)]*n
        Q=pair(P,P)
        for left,right in [(Q,Q),(P,pair(Q,P)),(pair(Q,Q),Q)]:
            verify(left,right,R)
            trials+=1
    print('fresh table / term combinations',trials)
    delta=F(1,10**12)
    t,p,_=verify([delta,1-delta],[delta,1-delta],[[1,0],[0,0]])
    assert t==F(1,2) and p==delta/4
    print('rare gate / conditional mean 10^12, unconditional',t,'rejection',p)
    # Use a concrete operation and exact product distributions to refute
    # a pointwise version of the recursive induction.
    for groups in (2,4,8,16):
        n=3*groups; alpha=F(1,groups); I=range(n)
        f=[[u if u//3==v//3 else 0 for v in I] for u in I]
        p=pair([F(1,n)]*n,[F(1,n)]*n)
        assert min(p)==alpha/n and pair(p,p)[-1]==alpha**3/n
        print('pointwise ratio',groups,'blocks',pair(p,p)[-1]*n/alpha**2)
    print('PASS')
if __name__=='__main__':
    assert __debug__
    main()

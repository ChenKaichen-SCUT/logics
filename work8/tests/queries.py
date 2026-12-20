"""Finite falsification attempts for hidden shifts, output aliases and deferred coins.
No input or code from earlier rounds. The asymptotic bounds are mathematical.
"""
from collections import Counter
from itertools import permutations,product
from fractions import Fraction
from math import prod
from random import Random

PAIR=((1,2),(4,8))
ALT=((2,1),(4,8))
THIRD=(1,(2,(4,8)))

def trace(tree,env,op,cells):
    if type(tree)==int:
        return env[tree]
    x=trace(tree[0],env,op,cells)
    y=trace(tree[1],env,op,cells)
    cells.append((x,y))
    return op(x,y)

def fixed_table(m,c,seed):
    rng=Random(seed)
    local=list(product(range(m),range(1<<m),range(c)))
    names={}
    inv={}
    for s in range(1,15):
        labels=list(range(1+(s-1)*len(local),1+s*len(local)))
        # Retain public scalar blocks and scramble the vector/copy names.
        for i in range(m):
            start=i*(1<<m)*c
            z=labels[start:start+(1<<m)*c]
            rng.shuffle(z)
            labels[start:start+len(z)]=z
        for label,v in zip(labels,local):
            inv[label]=(s,)+v
            names[s,v]=label
    perm={}
    priority=[1,4,2,8]
    def make(shift):
        def op(x,y):
            if x<=0 or y<=0:
                return 0
            a,i,u,p=inv[x]
            b,j,v,q=inv[y]
            if a&b:
                return 0
            key=(x,b,j,v)
            if next(z for z in priority if z&(a|b))&b:
                i,j,u=j,i,v
            if (a,b)==(1,2) and shift is not None:
                u^=1<<((i+j+shift)%m)
            if (a&1 and b&4) or (b&1 and a&4):
                u=((u>>j)|(u<<(m-j)))&((1<<m)-1)
            if a|b==15:
                return -1-(u&1)
            if key not in perm:
                perm[key]=rng.sample(range(c),c)
            return names[a|b,(i,u,perm[key][q])]
        return op
    return names,inv,make,local

def shift_test():
    m,C=2,2
    names,inv,make,local=fixed_table(m,C,801)
    slots=len(local)
    roles=(1,2,4,8)
    # Include all proper nonempty types, nonordinary inputs and repetitions.
    def coarse(a,b):
        return a|b if a and b and not a&b and a!=15 and b!=15 else 0
    count=0
    for types in product(range(15),repeat=4):
        env=dict(zip(roles,types))
        for t in (PAIR,ALT,THIRD):
            assert (trace(t,env,coarse,[])==15)==(sorted(types)==list(roles))
        count+=1
    print('k=4 type patterns incl. one consolidated inert type',count)
    yes=make(None)
    # For each type permutation, check all scalar and vector inputs. Copies
    # vary on the NO support below, where they matter for address marginals.
    traces=0
    for perm in permutations(roles):
        options=[[names[s,v] for v in local if v[2]==0] for s in perm]
        for w in product(*options):
            env=dict(zip(roles,w))
            u=trace(PAIR,env,yes,[])
            assert u==trace(ALT,env,yes,[])==trace(THIRD,env,yes,[])<0
            traces+=1
    print('YES singleton assignments (one copy per vector)',traces)
    for H in range(m):
        no=make(H)
        freq=[Counter() for _ in range(9)]
        total=0
        for a,b,c,d in product(local,repeat=4):
            if (a[0]+b[0]+H)%m!=c[0]:
                continue
            env={s:names[s,v] for s,v in zip(roles,(a,b,c,d))}
            path=[]
            x,y,z=(trace(t,env,no,path) for t in (PAIR,ALT,THIRD))
            assert x!=y==z and max(x,y,z)<0
            for f,p in zip(freq,path):
                f[p]+=1
            total+=1
        assert all(len(f)==slots**2 and set(f.values())=={total//slots**2} for f in freq)
        joined=freq[0].copy()
        for f in freq[1:6]:
            joined.update(f)
        assert max(joined.values())<=2*total//slots**2
        print('NO shift',H,'selected',total,'cells per node',slots**2,
              'multiplicity',total//slots**2,'max combined',max(joined.values()))

def attacks():
    # Opposite orders on singleton roles x and y have independent copy maps.
    for C in (1,2,3,4):
        pairs=list(product(permutations(range(C)),repeat=2))
        hit=Counter()
        for a,b in pairs:
            for H in range(4):
                for yes in (True,False):
                    u=(0 if yes else 1<<H,a[0])
                    v=(0,b[0])
                    hit[yes]+=u==v
        assert hit[True]*C==len(pairs)*4 and hit[False]==0
        print('reverse alias C',C,'YES',Fraction(hit[True],4*len(pairs)),'NO 0')
    # An adaptive adversary chooses a second tested coordinate using its first bit.
    # A repeated query is never counted twice. The first mismatch pins H.
    m=5
    first=Counter()
    for a,H in product(range(1<<m),range(m)):
        u=a^(1<<H)
        for j in [0,1+(a&1),1+(a&1)]:
            if (a>>j)&1 != (u>>j)&1:
                first[j,H]+=1
                break
    assert all(j==h for j,h in first) and sum(first.values())==2*(1<<m)
    print('adaptive terminal mismatch rate',Fraction(sum(first.values()),m*(1<<m)),
          'posterior H equals revealed coordinate')

def coins():
    # Strengthened ideal unordered oracle. Use fixed external colours, a mixed
    # list of disabled and enabled paths, and adapt calls to observed asymmetries.
    # 0=spare, 1,2->3(disabled in YES), 4,5->6, 3,6->root.
    def run(bits,yes):
        col=[1,2,4,5,3,6,1,2]
        memo={}
        used=set()
        history=[]
        private=[]
        for i in range(7):
            if i==0: a,b=0,1
            elif i==1: a,b=2,3
            elif i==2: a,b=4,5
            elif i==3: a,b=8,9 if history[2][1] else 5
            elif i==4: a,b=8,5 if history[3][1] else 9
            elif i==5: a,b=1,0
            else: a,b=6,6
            key=tuple(sorted((a,b)))
            if key in memo:
                history.append(memo[key])
                continue
            match={(1,2):3,(4,5):6,(3,6):-1}.get(tuple(sorted((col[a],col[b]))),0)
            if yes and match==3: match=0
            if match:
                used.add(i)
                private.append((i,bits[i]))
            val=match if match and bits[i] else 0
            ans=(len(col),val<0)
            col.append(max(val,0))
            if val<0: col.append(0)
            history.append(ans)
            memo[key]=ans
        return (tuple(history),tuple(col),tuple(private)),used
    groups={}
    for bits in product(range(2),repeat=7):
        hist,used=run(bits,True)
        groups.setdefault(hist,[]).append(bits)
        if hist[0]!=run(bits,False)[0][0]:
            assert 0 not in used and bits[0]
            i=next(i for i,(x,y) in enumerate(zip(hist[0],run(bits,False)[0][0])) if x!=y)
            assert i in (3,4) and i not in used and bits[i]
    for hist,rows in groups.items():
        unused=sorted(set(range(7))-{a for a,b in hist[2]})
        assert len(rows)==2**len(unused)
        assert len(set(tuple(t[k] for k in unused) for t in rows))==len(rows)
    print('ideal adaptive seven-step histories',len(groups),'coin tapes',2**7,
          'all unused coordinates conditionally free')

if __name__=='__main__':
    assert __debug__
    attacks()
    coins()
    shift_test()
    print('PASS')

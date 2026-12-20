"""Adversarial check of the small-order argument for the exceptional block.
Enumerate meet orders K by height. No assumption of isomorphism-free output.
"""
from collections import Counter
from itertools import combinations,product
from audit import failures,pairs


def generate(order,heights):
    full=(1<<len(order))-1
    # A downset for a possible new maximal point. It must have a largest
    # element below each existing label, namely that label's meet with it.
    ids={v:i for i,v in enumerate(order)}
    acts={s:[ids[v&s] for v in order] for s in range(1,full+1)
          if all(v&s in ids for v in order)}
    yield order,acts
    if len(order)<8:
        for d in acts:
            level=1+heights[d.bit_length()-1]
            if level<heights[-1] or (level==heights[-1] and d<order[-1]-(1<<(len(order)-1))):
                continue
            yield from generate(order+[d+full+1],heights+[level])


def materialize(K,acts,sets):
    u,x,y,f,g,t=sets
    a=[[0]*5+[5+j for j in acts[s]] for s in (u,x,y,f,g)]
    for i in range(5):
        a[i][i]=i
    a[1][3]=a[3][1]=1
    a[2][4]=a[4][2]=2
    a[3][4]=a[4][3]=5+K.index(t)
    for i,d in enumerate(K):
        a.append([a[j][5+i] for j in range(5)]+[5+v for v in acts[d]])
    return a


def trial(a,K,acts,sets):
    u,x,y,f,g,t=sets
    # Test the three explicit low-cost moves in both orientations.
    hit=set()
    for i,j,l,r,z in [(1,2,3,4,x),(2,1,4,3,y)]:
        def change(which,mask,mods):
            b=[row.copy() for row in a]
            for v,w in enumerate(acts[mask]):
                b[which][v+5]=b[v+5][which]=w+5
            for m,n,k in mods:
                b[m][n]=b[n][m]=k
            assert not failures(b),(K,sets,b)
            return sum(a[q][s]!=b[q][s] for q,s in pairs(len(a)))<=4
        if change(l,z,[(l,r,0)]):
            hit.add(1)
        if change(l,t,[(i,l,0),(l,r,l)]):
            hit.add(2)
        for k,v in enumerate(K):
            if (u&v)==u and (z&v)==v:
                c=5+K.index(u)
                if change(i,v,[(i,l,5+k),(0,l,c),(j,l,c)]):
                    hit.add(3)
    assert hit,(K,sets)
    return hit


def run():
    orders=Counter()
    hard=Counter()
    trials=0
    for K,acts in generate([1],[0]):
        orders[len(K)]+=1
        for f,g in combinations(acts,2):
            t=f&g
            if t not in K:
                continue
            def candidates(f):
                for x in acts:
                    if x&f!=x or x&t==t:
                        continue
                    if len(K)>5:
                        if x in K:
                            continue
                        if sum(K[v]&~t!=0 for v in acts[f])<3:
                            continue
                        if sum(K[v]&~x!=0 for v in acts[f])<4:
                            continue
                    yield x
            for x,y in product(candidates(f),candidates(g)):
                u=x&t
                if u not in K or u!=y&t:
                    continue
                sets=u,x,y,f,g,t
                a=materialize(K,acts,sets)
                assert len(failures(a))==12
                moves=trial(a,K,acts,sets)
                trials+=1
                if len(K)>5:
                    hard[len(K),tuple(sorted(moves))]+=1
    print('Height-sorted generating records',sorted(orders.items()))
    print('Direct test of three repair templates on',trials,'records')
    print('Survivors of first filters for |K|=6..8, by working moves',dict(hard))


if __name__=='__main__':
    run()

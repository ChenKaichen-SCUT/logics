"""Try to refute the extension theorem with intermediate nucleus labels.
Check all nonassociative m<=4 blocks having at least one ordinary nuclear point.
"""
from itertools import product,combinations
from collections import Counter
from extension_test import worst
from audit import allowed, failures, table, pairs


def minimum(a,edges,domains):
    best=float('inf')
    for v in product(*domains):
        cost=sum(a[i][j]!=x for (i,j),x in zip(edges,v))
        if cost>=best:
            continue
        b=[row.copy() for row in a]
        for (i,j),x in zip(edges,v):
            b[i][j]=b[j][i]=x
        if not failures(b):
            best=cost
    return best


def run():
    counts=Counter()
    for m in (3,4):
        for code in product(range(m+2),repeat=len(pairs(m))):
            a=table(m,code)
            bad=failures(a)
            active={v for row in bad for v in row[:3]}
            if not active or len(active)==m:
                continue
            edges=list(combinations(sorted(active),2))
            opts=allowed(m,a)
            cost=minimum(a,edges,[sorted({v[0] for v in opts[e]}) for e in edges])
            b=worst(m,a)
            assert [r[:3] for r in failures(b)]==[r[:3] for r in bad]
            # Independent pruning by all fixed rows. Any preserving repair
            # must give d*(i*j) = (d*i)*(d*j). Use only rows whose projections
            # of both inputs are nuclear, so every term on the right is known.
            fixed=set(range(len(b)))-active
            dom=[]
            for i,j in edges:
                tests=[d for d in fixed if b[d][i] in fixed and b[d][j] in fixed]
                dom.append([v for v in range(len(b)) if all(b[d][v]==b[b[d][i]][b[d][j]] for d in tests)])
            assert minimum(b,edges,dom)==cost,(m,code,cost)
            proper=any(a[x][d] in active-{x} for x in active for d in set(range(m))-active)
            counts[m,len(active),proper,cost]+=1
    print('m active proper_active_projection cost labelled_blocks')
    for k in sorted(counts):
        print(*k,counts[k])
    print('All',sum(counts.values()),'worst-extension minima agree.')


if __name__=='__main__':
    run()

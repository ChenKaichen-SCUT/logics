"""Adversarial checks for removing one isolated defective input set."""
from collections import Counter,defaultdict
from itertools import combinations,permutations,product
from audit import failures,pairs,table,ROOT,DIGITS


def check(a,counter):
    bad=failures(a)
    by=defaultdict(list)
    for r in bad:
        by[frozenset(r[:3])].append(r)
    hits=0
    for e,rows in by.items():
        if any(e!=q and e&q for q in by):
            continue
        target=[r[:3] for r in bad if not e.issuperset(r[:3])]
        edits=set()
        if len(e)==2:
            x,y=sorted(e)
            v=a[x][y]
            assert len(rows)==4 and a[x][v]==x and a[y][v]==y
            edits={(x,y,x),(x,y,y)}
        else:
            for x,y,z in permutations(e):
                if a[x][y]!=x:
                    continue
                v=a[y][z]
                if a[x][z]==x and v not in e:  # fork
                    edits.add((x,y,a[x][v]))
                if v==y and a[x][z] not in e:  # chain
                    edits.add((x,y,a[x][z]))
                if v==y and a[x][z]==z:  # cycle
                    edits.add((x,y,y))
        assert edits,(a,e)
        applies=False
        for x,y,d in edits:
            if any(a[i][j] in (x,y) for i,j in combinations(set(range(len(a)))-e,2)):
                continue
            applies=True
            b=[r.copy() for r in a]
            assert a[x][y]!=d
            b[x][y]=b[y][x]=d
            assert [r[:3] for r in failures(b)]==target,(a,e,x,y,d)
        if applies:
            counter[len(e),len(rows)]+=1
            hits+=1
    return bool(hits)


def run():
    for n in range(1,5):
        ct=Counter()
        for vals in product(range(n),repeat=len(pairs(n))):
            a=[r[:n] for r in table(n,vals)[:n]]
            check(a,ct)
        print('all tables n',n,'isolated sets',sorted(ct.items()))
    for k in (12,14):
        ct=Counter()
        yes,no=Counter(),Counter()
        for row in (ROOT/f'cert{k}.tsv').read_text().splitlines():
            size,s,*_=row.split()
            m=int(size)
            a=table(m,bytes(map(DIGITS.index,s)))
            (yes if check(a,ct) else no)[m]+=1
        print('D',k,'orbits with isolated sets',sum(yes.values()),sorted(yes.items()))
        print('D',k,'other orbits',sum(no.values()),sorted(no.items()))


if __name__=='__main__':
    run()

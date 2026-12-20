"""Brute force before larger pattern searches. Also attack the isolated-set lemma."""
from collections import Counter, defaultdict
from itertools import combinations,product,permutations
from shapes16 import root,read

def failures(a,n):
    return {(i,j,k) for i,j,k in product(range(n),repeat=3) if a[a[i][j]][k]!=a[i][a[j][k]]}

def form(bad):
    edges=Counter(tuple(sorted(t)) for t in bad)
    p=[]
    for e,w in edges.items():
        if len(set(e))==3:
            p.append(('T' if w==4 else 'U',e))
            continue
        x=e[1]
        y=e[0] if x!=e[0] else e[2]
        if tuple(sorted((y,y,x))) in edges:
            if x<y:p.append(('B',(x,y)))
        else:p.append(('A',(x,y)))
    return tuple(p)

def isolation(a,n,bad):
    sets={frozenset(q) for q in bad}
    count=0
    for E in sets:
        if any(e!=E and e&E for e in sets):continue
        other=set(range(n))-E
        for z in other:
            assert all(a[z][x]==x for x in E) or all(a[z][x] in other for x in E)
        blocked=False
        for z,w in combinations(other,2):
            if a[z][w] in E:
                assert a[z][a[z][w]]!=a[z][w]!=a[w][a[z][w]]
                blocked=True
        if blocked:continue
        found=0
        for q in permutations(E):
            x,y=q[:2]
            if len(E)==2:
                assert a[x][a[x][y]]==x and a[y][a[x][y]]==y
                v=x
            else:
                z=q[2]
                if a[x][y]!=x: continue
                u,w=a[x][z],a[y][z]
                if u==x and w in other:v=a[x][w]
                elif w==y and u in other:v=u
                elif w==y and u==z:v=y
                else:continue
            assert a[x][y]!=v
            b=[row[:] for row in a]
            b[x][y]=b[y][x]=v
            assert failures(b,n)=={t for t in bad if frozenset(t)!=E}
            found+=1
        assert found
        count+=1
    return count

def run():
    by=defaultdict(list)
    for row in (root/'patterns16.tsv').read_text().splitlines():
        i,m,kind,s=row.split('\t')
        if int(m)<=4:
            assert kind=='check'
            by[int(m)].append((int(i),read(s)))
    for m in range(1,5):
        pairs=list(combinations(range(m),2))
        a=[[i if i==j else None for j in range(m)] for i in range(m)]
        isolated=0
        for vals in product(range(m),repeat=len(pairs)):
            for (i,j),v in zip(pairs,vals):a[i][j]=a[j][i]=v
            isolated+=isolation(a,m,failures(a,m))
        print('unrestricted n',m,'labelled',m**len(pairs),'isolation tests',isolated)
        fixed=defaultdict(set)
        a=[[i if i==j else m+1 if m+1 in (i,j) else j if i==m else i if j==m else None
            for j in range(m+2)] for i in range(m+2)]
        for vals in product(range(m+2),repeat=len(pairs)):
            for (i,j),v in zip(pairs,vals):a[i][j]=a[j][i]=v
            bad=failures(a,m)
            isolation(a,m+2,bad)
            if len(bad)==16 and set().union(*bad)==set(range(m)):
                fixed[frozenset(form(bad))].add(''.join(map(str,vals)))
        covered=set()
        for i,p in by[m]:
            got=(root/f'tmp/all/{i}.txt').read_text().splitlines()
            assert len(got)==len(set(got)) and set(got)==fixed.get(frozenset(p),set())
            for f in permutations(range(m)):
                covered.add(frozenset((c,tuple(f[j] for j in e) if c=='A' else tuple(sorted(f[j] for j in e))) for c,e in p))
        assert set(fixed)<=covered
        print('active slots',m,'all labelled fillings',(m+2)**len(pairs),'D=16 fully active',sum(map(len,fixed.values())),
              'fixed patterns checked',len(by[m]))

if __name__=='__main__':run()

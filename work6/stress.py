"""Targeted falsification attempts. These finite loops do not prove the lemmas."""
from collections import Counter
from itertools import product, combinations
from random import Random
from verify import ROOT, SOURCE, M, table, require, WORDS, defect, split

rng=Random(624190)


def local(n,kind):
    if kind=='mid':
        return [[(x+y)*pow(2,-1,n)%n for y in range(n)] for x in range(n)]
    a=[[min(x,y) for y in range(n)] for x in range(n)]
    if kind=='mix':
        for i,j in combinations(range(n),2):
            a[i][j]=a[j][i]=rng.randrange(n)
    return a


def glue(s,labels,style,blocks):
    # Label 0..s-1 denotes an ordinary type and s..2s-1 a barred type.
    # In the cyclic version the labels are increments instead.
    t=len(labels)
    n=2*s+t
    out=[[-1]*n for _ in range(n)]
    for off,b in zip([0,s,2*s],blocks):
        for i,row in enumerate(b):
            for j,y in enumerate(row):
                out[off+i][off+j]=off+y
    def set_pair(i,j,v):
        out[i][j]=out[j][i]=v
    for x in range(s):
        for y in range(s):
            set_pair(x,s+y,2*s+x)
        for j,p in enumerate(labels):
            if style=='I':
                a,b=(p-x,p-x) if p<s else (x+p,x+1-p)
            elif style=='II':
                a,b=x,x
            elif style=='cyclic':
                a,b=x,x+p
            else:
                raise ValueError(style)
            set_pair(x,2*s+j,s+a%s)
            set_pair(s+x,2*s+j,b%s)
    require(all(0<=v<n for row in out for v in row),out)
    return out


def inspect(s,labels,style,blocks,negative=False):
    n=2*s+len(labels)
    a=glue(s,labels,style,blocks)
    # Compute the full tensor and partition successes by outer/middle block.
    owner=[0]*s+[1]*s+[2]*len(labels)
    found=Counter()
    d=0
    for x,y,z in product(range(n),repeat=3):
        u,v=a[a[x][y]][z],a[x][a[y][z]]
        if u!=v:
            d+=1
            require(x!=z,('equal outer',x,y,z))
        elif x!=z:
            require(owner[x]==owner[z],('different outer',x,y,z))
            if owner[y]!=owner[x]:
                found[owner[x],owner[y]]+=1
    sizes=Counter(labels if style!='II' else [0]*len(labels))
    per=s*sum(k*(k-1) for k in sizes.values())
    if negative:
        require(sum(found.values())>0 and per==0,found)
        f=ROOT/'even_control.txt'
        with f.open('w',encoding='utf-8') as w:
            print('Invalid extension of I to s=t=2. Internal blocks are chains.',file=w)
            for row in a:
                print(*row,file=w)
            print('D',d,'extra mixed successes',dict(found),file=w)
            print('All ordered failures',file=w)
            for x,y,z in product(range(n),repeat=3):
                if a[a[x][y]][z]!=a[x][a[y][z]]:
                    print(x,y,z,file=w)
        return
    require(found==Counter({(2,0):per,(2,1):per}) if per else not found,(labels,found,a))
    require(M(n)-d==sum(M(len(b))-defect(b) for b in blocks)+2*per,(s,style,labels,d))
    # An address used twice would invalidate the repair packing.
    seen=set()
    for x,y in product(range(s),repeat=2):
        u,v=x,s+y
        w=a[u][v]
        require(a[v][w]!=w,('no obstruction',s,x,y))
        for e in (frozenset([u,v]),frozenset([v,w])):
            require(len(e)==2 and e not in seen,e)
            seen.add(e)
    return a


def tests():
    total=Counter()
    for s in (3,5,7,9,15):
        # Every subset for s<=7. At composite moduli also force both endpoints,
        # interior sizes, and shuffled bars with ordinary namesakes.
        if s<=7:
            masks=range(1<<s)
        else:
            masks=[0,1,(1<<s)-1]+[rng.randrange(1<<s) for _ in range(5)]
        for m in masks:
            extra=[s+i for i in range(s) if (m>>i)&1]
            rng.shuffle(extra)
            labels=list(range(s))+extra
            blocks=[local(n,'mix') for n in (s,s,len(labels))]
            for sty in ('I','II'):
                inspect(s,labels,sty,blocks)
                total[sty]+=1
    # Repetition of ordinary and barred types, including all short patterns.
    for s in (1,2,3,4,5):
        for t in range(s,14):
            for sty in (['cyclic','I'] if s in (3,5) else ['cyclic']):
                labels=list(range(s))
                k=2*s if sty=='I' else s
                labels += [rng.randrange(k) for _ in range(t-s)]
                for v in (labels,[i%k for i in range(t)]):
                    inspect(s,v,sty,[local(n,'mix') for n in (s,s,t)])
                    total['extended']+=1
    for tail in product(range(6),repeat=3):
        inspect(3,[0,1,2,*tail],'I',[local(n,'mix') for n in (3,3,6)])
        total['extended']+=1
    print('Constructed instances',dict(total))
    a=inspect(5,list(range(7)),'I',[table(5,WORDS[5]),local(5,'mid'),local(7,'mid')])
    expected=[list(map(int,line.split('\t'))) for line in (SOURCE/'example17.tsv').read_text().splitlines()]
    require(a==expected and defect(a)==4622,'example17')
    print('Example order 17 matches cell by cell. D=4622. 25 disjoint obligations.')
    inspect(2,[0,1],'I',[local(2,'chain') for _ in range(3)],True)
    print('Negative control s=t=2 for I found extra successes. See even_control.txt.')


def arithmetic():
    for n in range(17,100001):
        s,t,S,J=split(n)
        require(4*s>=n and S-J>4 and S+J>=M(n)-M(n-1)+2,n)
        if n<56:
            continue
        b0=n//3-1
        for L in {24,28,46,48,94,96,n//2,n-1,n}:
            if not 24<=L<=n:
                continue
            m,r=max(1,L//48),n//16
            b=n-1-14*m-6*r
            require(b>=b0 and 3072*m*r>=n*L and 4*(b0+1)>=n,(n,L,b))
    print('Arithmetic boundary checks for 17 <= n <= 100000 and selected L passed.')
    for n in range(56,201):
        for k in range(24,M(n//3-1)+1,2):
            L=min(n,k)
            m,r=max(1,L//48),n//16
            b=n-1-14*m-6*r
            q=k-24*m
            require(0<=q<=M(b) and (q==2)==(k==26) and 3072*m*r>=n*L,(n,k,q))
    print('All even sparse k >=24 for 56 <= n <= 200 passed including control k=26.')


if __name__=='__main__':
    tests()
    arithmetic()

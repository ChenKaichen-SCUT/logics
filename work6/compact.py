"""Check the small printed certificate and the second proof from integer sets.
Requires Python 3.9+. Reads no supplied files. All ranges are inclusive, step 2.
"""

BASE = {
    5: '2112040432',
    6: '315324504431220',
    7: '216545062030344611320',
    8: '2146116053374013507270213262',
    9: '714815346258280153063207821760164401',
    10:'918713523785686579339463605958180704227941254',
    13:'7195491A433AA7C29467C29788B6B54912B2ACC049076C305290BC17B52889106B0135A586A297',
    14:'DC98314136D14DD70DC26290079C944A1DA890C126D77A055A80C8389AB87A38C348971326343442B6118C2BA43'
}
# n, zero prefix length, gaps in ascending order, one independent replacement per gap
PATCH = """
5 0 0-10,14-16 043 012 014 032 124 024 010 011
5 1 18,22,28 032 022 020
5 3 32-52 121 022 010 231 044 132 133 233 230 130 131
5 8 54-56 021 014
6 0 0-10,14 013 042 031 012 010 011 233
6 2 16-28 014 010 012 032 031 055 030
6 6 70,74-78 012 014 011 031
7 0 0-14 012 014 013 032 023 016 010 011
7 1 18-22,26,32 031 033 040 044 050
7 2 36-38 031 033
8 0 0-18 012 035 015 017 014 032 013 010 022 060
8 1 20-28 032 036 066 022 033
9 0 2-6,10 023 027 013 010
10 0 0-4 019 016 013
13 0 2-10 017 02A 012 013 015
14 0 0-22 015 024 012 016 018 013 022 019 010 033 177 191
"""
# One-step shift in the proof for n>=15. Left and right entries are
# the shifts with one type and with the types distributed evenly.
SHIFTS = {11:(954,1074),12:(1188,1368),13:(1446,1686),
          14:(1728,2040),15:(2034,2430),16:(None,2856)}


def check(test, why):
    if not test:
        raise ValueError(why)


def even(lo,hi):
    return set(range(lo, hi+1, 2))


def F(u):
    return {0} | even(4,u)


def M(n):
    return n*n*(n-1)


def gap(n,word,edit):
    # Independent of verify.py. Compare opposite entries in the matrix
    # L_y(x,z)=(x*y)*z. The entry with x<z represents two ordered triples.
    x,z,v = map(lambda c:int(c,16),edit)
    check(0 <= x < z < n and v < n and len(word)==n*(n-1)//2, (n,word,edit))
    a = [list(range(n)) for _ in range(n)]
    for j in range(n):
        for i in range(j):
            value = int(word[i*(2*n-i-1)//2+j-i-1],16)
            check(value<n,(word,i,j))
            a[j][i]=a[i][j]=value
    a[x][z]=a[z][x]=v
    return 2*sum(a[row[i]][j]==a[row[j]][i] for row in a
                 for i in range(n) for j in range(i+1,n))


def patches():
    extra = {n:set() for n in range(5,17)}
    for line in PATCH.strip().splitlines():
        N,P,intervals,*codes=line.split()
        n,p=int(N),int(P)
        w='0'*p+BASE[n][p:]
        targets=[]
        for interval in intervals.split(','):
            b=list(map(int,interval.split('-')))
            targets+=sorted(even(b[0],b[-1]))
        check(len(targets)==len(codes),line)
        for r,code in zip(targets,codes):
            check(gap(n,w,code)==r and M(n)-r not in extra[n],(line,r,code))
            extra[n].add(M(n)-r)
    print('Gap codes checked',sum(map(len,extra.values())))
    return extra


def add(a,b):
    return {i+j for i in a for j in b}


def move(a,d):
    return {i+d for i in a}


def shift(n,s,one=False):
    t=n-2*s
    check(t>=s and s in (1,2,3,5), (n,s))
    slots=1 if one or s==1 else 2 if s==2 else 2*s
    q,h=divmod(t,slots)
    loads=[q+1]*h+[q]*(slots-h)
    return M(n)-2*M(s)-M(t)-2*s*sum(a*(a-1) for a in loads)


def small(extra):
    data={1:{0},2:{0},3:{0,4,6,10,18},4:F(42)}
    for n in range(5,17):
        base=data[n-1].copy()
        for s in (1,2,3,5):
            if 3*s<=n:
                loc=add(add(data[s],data[s]),data[n-2*s])
                base |= move(loc,shift(n,s))
        if n==13:
            base.add(M(n))   # odd midpoint
        check(F(M(n))-base==extra[n] and base<=F(M(n)),(n,extra[n]^(F(M(n))-base)))
        data[n]=base|extra[n]
        print('Full spectrum',n,'extra',len(extra[n]),'total',len(data[n]))


def mesh(a):
    b=sorted(a)
    return max(j-i for i,j in zip(b,b[1:]))


def large():
    # Independent, using only the stated small substitutions. All even
    # maximum tables also checked in verify.py without reading PATCH.
    for n,codes in [(5,'012 014 032'),(7,'014 013 032 023'),(9,'023 027')]:
        for r,c in enumerate(codes.split(),1):
            check(gap(n,BASE[n],c)==2*r,(n,c))
    a={3:{0,4,6,10,18},4:F(42)}
    b=add(a[3],a[3])
    check(b==F(24)|{28,36},'two threes')
    a[5]=a[4]|move(a[3],70)|even(94,100)
    a[6]=a[5]|move(a[4],108)|{180}
    a[7]=a[6]|move(a[5],154)|move(a[3],shift(7,2))|even(286,294)
    a[8]=a[7]|move(a[6],208)|{448}
    a[9]=a[8]|move(a[7],270)|move(add(a[3],b),shift(9,3))|{644,646,648}
    ends=[136,186,330,394,600,600]
    a[10]=a[9]|{900}
    check(add(a[7],a[7])==F(588),'n=7')
    for t,u in enumerate(ends,5):
        check(F(u)<=add(b,a[t]),(t,u))
    sweep=set()
    for n,(l,h) in SHIFTS.items():
        check(shift(n,3)==h and (l is None or shift(n,3,True)==l),n)
        local=even(4,ends[n-11])
        for d in (l,h):
            if d is not None:
                sweep|=move(local,d)
        if n==11:
            a[11]=a[9]|move(a[9],418)|sweep
        print('Shifts',n,l,h,'high end',h+max(local))
        if n==15:
            check(F(2652)<=sweep|add(a[4],a[11]),'low 15')
        if n==16:
            check(even(3152,3162)<=move(local,h),'low 16')
    for s in (5,7,9,11):
        check(mesh(a[s])<=40 and add(a[s],a[s])==F(2*M(s)),s)
        print('Double sum',s,'mesh',mesh(a[s]),'complete through',2*M(s))
    # Coarser mesh from s=1 alone suffices for the third block.
    u={3:a[3],4:a[4]}
    for n in range(5,15):
        u[n]=u[n-1]|move(u[n-2],shift(n,1))|{M(n)}
        check(mesh(u[n])<=max(30,2*(n-2)*(n-3)),n)
    for n in range(15,53):
        s=((n+3)//4)|1
        if s==13:
            s=15
        t=n-2*s
        check(5<=s<=t<=2*s and t<n and s in (5,7,9,11,15),n)
        if t<15:
            check(mesh(u[t])<=2*M(s)-2,n)
        S,J=2*M(s)+M(t),2*s*t*(t-1)
        check(S-J>=4 and (n<17 or S+J>=M(n)-M(n-1)+2),n)
    print('Archive-independent interval checks passed.')


if __name__=='__main__':
    large()
    small(patches())

"""Independent twelve-law checks. Count by conditioning on the shared variables."""
from collections import Counter
from itertools import product, permutations
from pathlib import Path
import csv, json, hashlib

BASE=Path(__file__).resolve().parents[1]
BASELINE=BASE.parent/'work7/results/status.tsv'
assert hashlib.sha256(BASELINE.read_bytes().replace(b'\r\n',b'\n')).hexdigest()=='e63aa52b837c5f67ec3343b8062fa9a87fc2c35843e9d4e0c73c1d88d7bb8838'
with BASELINE.open(encoding='utf8') as h:
    rows={int(t['id'][1:]):t for t in csv.DictReader(h,delimiter='\t')}
assert len(rows)==338
dual={4513:4564,4371:4686,4526:4568,4543:4553,4517:4537,4535:4567}
def parse(s):
    s=s.replace(' ','')
    if len(s)==1:
        assert s in 'xyzwuv'
        return s
    level=0
    for i,ch in enumerate(s):
        level+=(ch=='(')-(ch==')')
        if not level and ch=='◇':
            return parse(s[:i]),parse(s[i+1:])
    assert s[0]+s[-1]=='()'
    return parse(s[1:-1])

def law(i):
    return tuple(parse(s) for s in rows[i]['law'].split('='))

def atoms(t):
    return t if type(t)==str else ''.join(map(atoms,t))

def mirror(i,j):
    for p in permutations('xyzw'):
        ren=dict(zip('xyzw',p))
        def rev(t):
            return ren[t] if type(t)==str else (rev(t[1]),rev(t[0]))
        x=tuple(map(rev,law(i)))
        if x==law(j) or x==law(j)[::-1]:
            return ''.join(p),x!=law(j)
    raise AssertionError((i,j))

def value(t,e,f,calls=None):
    if type(t)==str:
        return e[t]
    a,b=(value(s,e,f,calls) for s in t)
    if calls is not None:
        calls.add((a,b))
    return f[a][b]

def fail(f,i):
    L,R=law(i)
    n=len(f)
    common=sorted(set(atoms(L))&set(atoms(R)))
    extra=[list(set(atoms(t))-set(common)) for t in (L,R)]
    assert len(common)==2 and list(map(len,extra))==[1,1]
    hits=0
    for x,y in product(range(n),repeat=2):
        e=dict(zip(common,(x,y)))
        a,b=[Counter(value(t,e|{u[0]:j},f) for j in range(n))
             for t,u in zip((L,R),extra)]
        hits+=sum(m*b[s] for s,m in a.items())
    return n**4-hits

def sample(f,i):
    for w in product(range(len(f)),repeat=4):
        e=dict(zip('xyzw',w))
        trace=set()
        a,b=[value(t,e,f,trace) for t in law(i)]
        if a!=b:
            return [e,a,b,sorted(trace)]
    raise AssertionError(i)

def table(points,op):
    D={a:i for i,a in enumerate(points)}
    assert len(D)==len(points)
    return [[D[op(a,b)] for b in points] for a in points]

def cube(m,i):
    N=2**m
    ell=(N+m-1)//m
    V=[(s,v) for s in 'UV' for v in range(N)]
    tags=[(s,j,l) for s in 'JX' for j in range(m) for l in range(ell)]
    D=[('D',j) for j in range(m)] if i==4371 else []
    points=V+tags+D+[('b',0),('b',1)]
    def op(a,b):
        if i==4513:
            if a[0]=='U':
                return 'V',a[1]^((1<<b[1]) if b[0]=='J' else 0)
            if a[0]!='X':
                return a
            return 'b',((b[1]>>a[1])&1 if b[0] in 'UV' else 0)
        if b[0]=='U':
            return 'V',b[1]^((1<<a[1]) if a[0]=='J' else 0)
        if b[0]=='X':
            return 'D',b[1]
        if a[0]+b[0]=='XV':
            return 'b',(b[1]>>a[1])&1
        if a[0]+b[0]=='UD':
            return 'b',(a[1]>>b[1])&1
        return 'b',0
    f=table(points,op)
    for a,b in product(range(N),repeat=2):
        assert sum(f[x][a+N]!=f[x][b+N] for x,s in enumerate(points) if s[0]=='X')==ell*(a^b).bit_count()
    return f,(1 if i==4513 else 2)*N*m*ell**2*len(f)

def rare(m,i):
    if i==4526:
        points=[(s,j) for s in 'AFB' for j in range(m)]+[('0',0),('t',0)]
        def op(a,b):
            if a[0]=='t': return 'B',0
            if a[0]!='A' or b[0]=='0': return '0',0
            if b[0]=='A': return 't',0
            return 'B',b[1] if b[0]=='F' else 0
    else:
        points=[(s,j) for s,count in zip('AZVupq',[m**3,m*m,m*m,1,1,1]) for j in range(count)]
        # Independent transcription as six words in the displayed column order.
        word=dict(A='uVpppp',Z='uqpqpq',V='qqqqpq',u='pppppp',p='qqqqqq',q='pppppp')
        def op(a,b):
            letter=word[a[0]]['AZVupq'.index(b[0])]
            return letter,b[1] if letter=='V' else 0
        assert all(op(('V',j),('p',0))==('p',0) for j in range(m*m))
    n=len(points)
    f=table(points,op)
    # Check the safe cases at the level of input classes. Products read only
    # the class except for the index directly copied into B or V.
    restricted=[j for j,a in enumerate(points) if a[0] in ('AFB' if i==4526 else 'AZV')]
    for x,y,z in product(restricted,repeat=3):
        if i==4543 and min(x,y,z)>=m**3:
            continue
        u=f[y if i==4526 else z][x]
        assert all(f[x][f[y][z]]==f[u][w] for w in restricted)
    charged=set()
    for j in range(m if i==4526 else m*m):
        arow={a for a,p in enumerate(points) if p[0]=='A'}
        col=points.index(('F' if i==4526 else 'Z',j))
        target=points.index(('B' if i==4526 else 'V',j))
        first={(a,col) for a in arow}
        assert {f[x][y] for x,y in first}=={target}
        row1={(a,target) for a in arow}
        row2=({(a,target) for a,p in enumerate(points) if p[0]=='F'}
               if i==4526 else {(target,a) for a in arow})
        assert len(first)==len(row1)==len(row2)
        assert {f[x][y] for x,y in row1}.isdisjoint({f[x][y] for x,y in row2})
        union=first|row1|row2
        assert len(union)==3*len(first) and not charged&union
        charged|=union
    return f,8*n**3 if i==4526 else 12*n**3+(2*m*m)**3*n

def blocks(r,i):
    f=[[0]*(5*r+1) for _ in range(5*r+1)]
    previous=set()
    for a in range(1,5*r+1,5):
        b,c,d,e=range(a+1,a+5)
        f[b][c]=d
        f[a][d]=e
        seen=set()
        assert [value(t,dict(x=a,y=b,z=c,w=e),f,seen) for t in law(i)]==[e,0]
        assert not seen&previous and (0,0) not in seen
        previous|=seen
    return f,r*len(f)

def main():
    saved={}
    for i,j in dual.items():
        rename,swap=mirror(i,j)
        print(i,j,rename,'swap',swap)
        for t in range(1,4):
            f,bound=(cube(t,i) if i in (4513,4371) else
                     rare(t,i) if i in (4526,4543) else blocks(t,i))
            d=fail(f,i)
            assert d==fail(list(zip(*f)),j)
            assert 0<d<=bound and (d==bound or i in (4526,4543))
            print('  parameter',t,'n',len(f),'D',d,'benchmark',bound)
            if t==1:
                saved[i]=dict(law=rows[i]['law'],table=f,D=d,example=sample(f,i))
    (BASE/'results/witnesses.json').write_bytes((json.dumps(saved,ensure_ascii=False,indent=1)+'\n').encode())
    print('PASS')

if __name__=='__main__':
    assert __debug__
    main()

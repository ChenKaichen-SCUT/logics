"""New families and the status delta. No baseline experiments are imported or run."""
from itertools import product
from collections import Counter
from io import StringIO
from laws import BASE, rows, fail, mirror, dual, law, table, sample, value, blocks
import csv, json

assignments=[
    (4513,4564,'none','none','12.1'),(4371,4686,'none','none','12.1'),
    (4526,4568,'none','none','12.2'),(4543,4553,'1/3','1/3','12.2'),
    (4517,4537,'1/2','1/2','12.4'),(4535,4567,'1/2','1/2','12.5'),
    (4552,4552,'none','none','A1'),(4562,4562,'none','none','A1'),
    (4558,4558,'none','none','A2'),(3338,4150,'1','1','B1'),
    (3535,4001,'none','1/2','B2'),(3541,3947,'none','sup=1/2 (endpoint open)','B3'),
    (3634,3933,'none','none','B4'),(3738,3798,'1/2','1/2','C'),
    (3744,3744,'[1/8,1/2]','1/2','C'),(4519,4559,'[1/3,1/2]','[1/3,1/2]','C'),
    (4520,4520,'[1/9,1/2]','[1/3,1/2]','C')]
def emit():
    new={}
    status=lambda e:'unstable' if e=='none' else 'stable'
    for i,j,a,b,ref in assignments:
        print(i,j,*mirror(i,j))
        for key in {i,j}:
            assert rows[key]['fixed']=='open' and key not in new
            new[key]=status(a),status(b),a,b,ref
    assert set(new)=={k for k in rows if rows[k]['extension']=='open'}
    stream=StringIO()
    keys=list(rows[1])[:-4]
    out=csv.writer(stream,delimiter='\t',lineterminator='\n')
    out.writerow(keys+['fixed','extension','exponent_fixed','exponent_extension','proof'])
    counts=[Counter(),Counter()]
    for key,v in rows.items():
        tail=new.get(key,(v['fixed'],v['extension'],v['exponent'],v['exponent'],'7.'+v['proof']))
        out.writerow([v[k] for k in keys]+list(tail))
        for i in range(2):
            counts[i][tail[i],tail[2+i]]+=1
    for t in counts:print(sorted(t.items()))
    (BASE/'results/status.tsv').write_bytes(stream.getvalue().encode())

def four(f,i):
    if len(rows[i]['shared'])==2 and rows[i]['leaves_L']=='3':return fail(f,i)
    # Count equalities by repeated array indexing, one slice for each x.
    import numpy as np
    g=np.array(f)
    L,R=law(i)
    def evalterm(t):
        if type(t)==str:return env[t]
        return g[evalterm(t[0]),evalterm(t[1])]
    n=len(g)
    env=dict(zip('yzw',np.ogrid[:n,:n,:n]))
    D=0
    for x in range(n):
        env['x']=x
        D+=int(np.count_nonzero(evalterm(L)!=evalterm(R)))
    return D

def special(i,r):
    a2=i==4558
    t=2 if a2 else 3
    ordinary=[(s,j) for s in 'UTV' for j in range(r)]
    tags=[('e',a,b) for a,b in product(range(t),repeat=2)]
    def cl(x):return (0 if a2 and x[0]=='V' else 'UTV'.index(x[0]))
    def op(x,y):
        if x[0]==y[0]=='e':return ('e',t-1,t-1) if not a2 else ('e',0,0)
        if y[0]!='e' and x[0]!='e':
            if x[0]=='U' and y[0]==('U' if a2 else 'T'):return ('V',x[1])
            return ('e',cl(x),cl(y))
        if a2:return ('e',x[2],cl(y)) if x[0]=='e' else ('e',cl(x),y[1])
        u=cl(y if x[0]=='e' else x)
        flag=i==4562
        bit=x[1+flag] if x[0]=='e' else y[2-flag]
        if bit==2:return ('e',2,2)
        return ('e',2,u) if bit==flag else ('e',u,2)
    f=table(ordinary+tags,op)
    L,R=law(i)
    for w in product(range(len(ordinary)),repeat=4):
        e=dict(zip('xyzw',w))
        assert value(L,e,f)==value(R,e,f)
    return f,4*t*t*len(f)**3

def family(i,r):
    if i in [4552,4562,4558]:return special(i,r)
    if i in [4519,4520]:return blocks(r,i)
    if i in [3738,3744]:
        n=2*r+2
        f=[[2*r+((1-(a%2)) if a>=2*r else a//r) for b in range(n)] for a in range(n)]
        for a,b in product(range(2*r,n),repeat=2):f[a][b]=a
        return f,16*r*n
    if i==3338:
        n=r+2
        f=[list(range(n)) for _ in range(n)]
        f[0][1]=0
        return f,4*n*n
    if i in [3535,3541]:
        a,h,n=r,r+1,r+2
        f=[[h if i==3541 or x>=r else a for _ in range(n)] for x in range(n)]
        seen=set()
        for s in range(n):f[s][a]=s if s<r else (0 if i==3535 else a)
        for s in range(r):
            trace=set()
            u,v=[value(t,dict(x=s,y=a,z=s,w=a),f,trace) for t in law(i)]
            assert u!=v and trace=={(s,a),(s,s)} and not seen&trace
            seen|=trace
        return f,n*n if i==3535 else r*n
    m=r
    N=1<<m
    l=(N+m-1)//m
    pts=[(s,v) for s in 'UV' for v in range(N)]
    pts+=[(s,j,a) for s in 'JT' for j in range(m) for a in range(l)]
    pts+=[('d',j,b) for j in range(m) for b in range(2)]
    def op(a,b):
        if b[0]=='U':return ('V',b[1]^((1<<a[1]) if a[0]=='J' else 0))
        if b[0]=='T':return ('d',b[1],((a[1]>>b[1])&1) if a[0] in 'UV' else 0)
        return b
    return table(pts,op),N*m*l*l*len(pts)

def separation(i,m):
    N=1<<m
    n=N*(m+2) if i==3535 else N+2
    f=[[((y//(m+2))*(m+2) if x%(m+2)>=2 else x) if i==3535 else
        (N+((x&(y%N if y<N else 0)).bit_count()%2) if x<N else y)
        for y in range(n)] for x in range(n)]
    cols=list(zip(*f))
    if i==3541:cols=[col[:N] for col in cols[:N]]  # the statement compares ordinary columns
    distinct=list(dict.fromkeys(cols))
    assert len(distinct)==N
    assert all(sum(a!=b for a,b in zip(u,v))==(N*m if i==3535 else N//2)
               for u in distinct for v in distinct if u!=v)
    return f,(2*N if i==3535 else 2)*n**3

def run():
    saved={}
    for i,j,*_ in assignments[6:]:
        for kind in [family]+([separation] if i in [3535,3541] else []):
            for r in range(1,4):
                f,bound=kind(i,r)
                D=four(f,i)
                print(i,kind.__name__,r,'n',len(f),'D',D,'<=',bound)
                assert 0<D<=bound and D==four(list(zip(*f)),j)
                if i in [4519,4520,3738,3744,3634,3535,3541] and kind==family:
                    assert D==bound
                if r==1:saved[str(i)+kind.__name__]=dict(law=rows[i]['law'],table=f,D=D,example=sample(f,i))
    (BASE/'results/additional.json').write_bytes((json.dumps(saved,ensure_ascii=False,indent=1)+'\n').encode())
    print('PASS')

if __name__=='__main__':
    assert __debug__
    emit()
    run()

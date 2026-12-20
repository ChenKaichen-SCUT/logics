"""Check small exact models and independent, concrete witnesses in extension.md."""
from itertools import product
from collections import Counter
import csv, json
import numpy as np
from catalogue import BASE, records, seq
from core import evaluate
from chains import mir

laws={i:(a,b) for i,_,a,b in records()}
with (BASE/'results/status.tsv').open(encoding='utf8') as h:
    rows={int(d['id'][1:]):d for d in csv.DictReader(h,delimiter='\t')}

def check_models(n):
    # Every n by n ordered table, without isomorphism reduction. A vector
    # index enumerates all the tables for a single fixed variable assignment.
    T=np.array(list(product(range(n),repeat=n*n)),dtype=np.int16).reshape(-1,n,n)
    count=len(T)
    ix=np.arange(count)
    diag=T[:,0,0]
    constant=np.all(T==diag[:,None,None],axis=(1,2))
    left=np.all(T==T[:,:,:1],axis=(1,2))
    right=np.all(T==T[:,:1,:],axis=(1,2))
    def op(a,b):
        return T[ix,a,b]
    minimum_gap=1.
    matches=[]
    for i,(A,B) in laws.items():
        code=rows[i]['proof']
        atoms=sorted(set(seq(A)+seq(B)))
        if n==3 and rows[i]['group']=='original-16':
            # Core checks run separately. Exact-model classification here concerns the 322.
            continue
        if n==3 and code=='D0':
            # Independence also gives a direct test on n=2.
            continue
        d=np.zeros(count,dtype=np.int32)
        for v in product(range(n),repeat=len(atoms)):
            env=dict(zip(atoms,v))
            d+=evaluate(A,op,env)!=evaluate(B,op,env)
        mask=d==0
        if rows[i]['exact_orders']=='only-1':
            assert not np.any(mask),i
        else:
            assert np.any(mask),i
        if code in ('D2','UC','UU','BC'):
            assert np.array_equal(mask,constant),i
        if code in ('U1','U2','V1','VU') and rows[i]['exact_orders']=='all':
            if len(seq(A))==1:
                forward=seq(B).startswith('x')
                start=0
            else:
                forward='x' in seq(B)
                start=1
            g=T[:,:,0] if forward else T[:,0,:]
            expected=(left if forward else right).copy()
            for a in range(n):
                y=a
                for _ in rows[i]['pattern']:
                    y=g[ix,y]
                expected&=(y==(a if start==0 else g[:,a]))
            assert np.array_equal(mask,expected),i
        if code in ('V0','D0'):
            minimum_gap=min(minimum_gap,float(np.min(d))/n**len(atoms))
        if code in ('BA','BI','BP','BL','TM','TS','TH'):
            matches.append((i,int(mask.sum())))
        if code=='TH':
            for f in T[mask]:
                for b in range(n):
                    assert len({f[a,f[b,c]] if i==4363 else f[f[c,b],a]
                                for a,c in product(range(n),repeat=2)})==1
    print('n',n,'tables',count,'equations',len(rows) if n==2 else 299,
          'min gap sample',round(minimum_gap,6),'selected exact counts',matches)

def witness(i,T,save=False):
    A,B=laws[i]
    v=sorted(set(seq(A)+seq(B)))
    n=len(T)
    def op(x,y):
        return T[x][y]
    failures=0
    first=None
    for u in product(range(n),repeat=len(v)):
        e=dict(zip(v,u))
        l,r=evaluate(A,op,e),evaluate(B,op,e)
        if l!=r:
            failures+=1
            if first is None:
                first=[e,l,r]
    if save:
        assert failures>0
        examples.append(dict(id=i,formula=rows[i]['law'],table=T,D=failures,total=n**len(v),first=first))
    return failures

def codes():
    samples=0
    for i,d in rows.items():
        if d['proof'] not in ('BC','UU','BF'):
            continue
        a,b=laws[i]
        if d['proof']=='UU' and 'x' not in seq(b):
            a,b=mir(a),mir(b)
        colors=[0,1]
        def expand(u):
            return [u] if type(u)!=tuple else expand(u[0])+expand(u[1])
        def op(x,y):
            w=expand(x)+expand(y)
            if len(w)==len(seq(b)):
                if d['proof']=='UU':
                    return w[seq(b).index('x')],None
                return w[seq(b).index('x')],w[seq(b).index('y')]
            if d['proof']=='UU' and type(x)==type(y)==int:
                return x,None
            return x,y
        # Unread second leaf of a cherry is represented by None.
        for p in product(colors,repeat=len(set(seq(a)+seq(b)))):
            e=dict(zip(sorted(set(seq(a)+seq(b))),p))
            x=evaluate(a,op,e)
            assert x==evaluate(b,op,e) and x[0] is not None,i
            samples+=1
    print('UU, BC and BF ordinary colour assignments',samples)

def cubes():
    for m in (2,3,4,5):
        N=2**m
        per=(N+m-1)//m
        n=N+3*m*per
        def q1(a,b):
            if a<N:
                return a^(1<<((b-N)//per)) if N<=b<N+m*per else a
            if a<N+m*per:
                return a
            start=N+m*per
            bit=((b>>((a-start)//(2*per)))&1) if b<N else 0
            return a-(a-start)%2+bit
        table=[[q1(a,b) for b in range(n)] for a in range(n)]
        for v in range(N):
            for j in range(m):
                s=N+per*j
                assert q1(v,s)==(v^(1<<j)) and q1(s,v)==s and q1(v,v)==v
                assert sum(t[v]!=t[v^(1<<j)] for t in table)==2*per
        n2=2*N+2*m*per+2
        def q2(a,b):
            if b<N:
                return n2-2+((b>>((a-2*N)//per))&1) if 2*N<=a<2*N+m*per else n2-2
            if b<2*N:
                return (b-N)^(1<<((a-2*N-m*per)//per)) if 2*N+m*per<=a<n2-2 else b-N
            return n2-2
        other=[[q2(a,b) for b in range(n2)] for a in range(n2)]
        for v in range(N):
            for j in range(m):
                s=2*N+m*per+per*j
                assert q2(s,v+N)==(v^(1<<j)) and q2(v,v+N)==v
                assert sum(t[v]!=t[v^(1<<j)] for t in other)==per
        if m==2:
            for i,t in [(327,table),(3324,table),(3527,table),(4357,table),(4360,other)]:
                witness(i,t,True)
    print('Q1 and Q2 bit tests m=2..5. Full assignment traces saved for m=2.')

def other():
    for n in [5,7]:
        points=range(n)
        for i,rec in rows.items():
            if rec['proof'] in ('BA','BL','BI'):
                f=[[0 if a==0 and b==1 else b for b in points] for a in points]
                if i in (379,381,4136):
                    f=list(map(list,zip(*f)))
                assert 0<witness(i,f)<=4*n**(len(set(''.join(map(seq,laws[i]))))-2)
            if rec['proof']=='U2':
                g=[0,2,1]+[0]*(n-3)
                f=[[a if a<3 and b<3 else g[a] for b in points] for a in points]
                if 'y' in seq(laws[i][1]):
                    f=list(map(list,zip(*f)))
                assert 0<witness(i,f,n==5)<=27*n**3
            if rec['proof']=='BP':
                f=[[0]*n for _ in points]
                f[1][0]=1
                if i==3837:
                    f=list(map(list,zip(*f)))
                assert witness(i,f,n==5)==1
    for r in (1,2,4,6):
        p,q=2*r,2*r+1
        f=[[p]*(q+1) for _ in range(q+1)]
        for j in range(r):
            f[j]=[r+j]*r+[p]*r+[p,q]
            f[j+r]=[q]*(2*r)+[q,p]
        for i,t in [(4363,f),(4691,list(map(list,zip(*f))))]:
            assert 0<witness(i,t,r==2)<=8*(q+1)**3
    for i in (4,12):
        witness(i,[[a,0,0] for a in range(3)],True)
    print('BA BL BI BP U2 n=5,7. TH blocks r=1,2,4,6. E4 and E12 concrete examples saved.')

def projection_family():
    total=0
    for i,rec in rows.items():
        if rec['proof']!='VU':
            continue
        a,b=laws[i]
        n=7
        if len(rec['pattern'])==2:
            t=[[x if y==0 else y if x==0 else 0 for y in range(n)] for x in range(n)]
            limit=4
        else:
            reverse=b[1]=='x'
            normalized=mir(b) if reverse else b
            sub=normalized[1]
            h=0
            while type(sub)==tuple:
                h+=1
                sub=sub[1]
            t=[[x if y==h-1 else y+1 if y<h-1 else 0 for y in range(n)] for x in range(n)]
            if reverse:
                t=list(map(list,zip(*t)))
            limit=h
        assert 0<witness(i,t)<=limit*n**(len(seq(b))-1),i
        total+=1
    print('Projection and hidden-path witnesses n=7',total)

if __name__=='__main__':
    assert __debug__
    examples=[]
    codes()
    other()
    projection_family()
    cubes()
    for n in [2,3]:
        check_models(n)
    (BASE/'results/examples.json').write_bytes((json.dumps(examples,ensure_ascii=False,indent=1)+'\n').encode())
    print('PASS')

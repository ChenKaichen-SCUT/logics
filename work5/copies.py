"""Counterexample searches for replication. The sampler includes *all*
unital tables at n<=4 with a distinguished last identity, before copying.
"""
from itertools import product,combinations
from math import prod
from growth_check import root,seed,bad
from pysat.card import CardEnc
from pysat.formula import IDPool
from pysat.solvers import Solver
from verify16 import table

def replicate(t,labels,w):
    pi={i:i for i in labels}
    for a,n in w.items():
        for j in range(1,n):pi[f'{a}_{j}']=a
    copy={(a,b):a if a==b else t[pi[a],pi[b]] for a,b in product(pi,repeat=2)}
    f=bad(labels,t)
    assert set(w)<=set().union(*f)
    assert len(bad(pi,copy))==sum(prod(w.get(i,1) for i in q) for q in f)
    assert set(pi)-set().union(*bad(pi,copy))==set(labels)-set().union(*f)
    return list(pi),copy

def minimize(t,L,locked,weights=None,allowed=None):
    pool=IDPool()
    pairs=list(combinations(L,2))
    # Total commutative idempotent multiplication. Associativity via the
    # induced partial order, with every chosen value required to be a glb.
    with Solver(name='cadical195') as s:
        add=s.add_clause
        le={(x,y):pool.id() for x,y in product(L,repeat=2)}
        for x in L:add([le[x,x]])
        for x,y in pairs:add([-le[x,y],-le[y,x]])
        for x,y,z in product(L,repeat=3):
            add([-le[x,y],-le[y,z],le[x,z]])
        cost=[]
        vals={}
        for i,j in pairs:
            cand=L if allowed is None else allowed[i,j]
            if i in locked or j in locked:cand=[t[i,j]]
            vals[i,j]={v:pool.id() for v in cand}
            add(list(vals[i,j].values()))
            for v,h in vals[i,j].items():
                add([-h,le[v,i]])
                add([-h,le[v,j]])
                for u in L:add([-h,-le[u,i],-le[u,j],le[u,v]])
            if len(cand)>1:
                n=1 if weights is None else weights.get(i,1)*weights.get(j,1)
                for _ in range(n):
                    unit=pool.id()
                    add([unit,vals[i,j][t[i,j]]])
                    cost.append(unit)
        best=None
        while s.solve():
            model=set(s.get_model())
            b=t.copy()
            for p,choices in vals.items():
                v,=[v for v,h in choices.items() if h in model]
                b[p]=b[p[::-1]]=v
            assert not bad(L,b)
            val=sum(1 if weights is None else weights.get(i,1)*weights.get(j,1)
                    for i,j in pairs if b[i,j]!=t[i,j])
            assert best is None or val<best[0]
            best=val,b
            if not val:break
            s.append_formula(CardEnc.atmost(cost,val-1,vpool=pool).clauses)
        return (None,None) if best is None else best

def small():
    for n in range(1,5):
        L=list(range(n))
        z=n-1
        pairs=list(combinations(range(z),2))
        count=0
        for vals in product(L,repeat=len(pairs)):
            a={(x,y):min(x,y) for x,y in product(L,repeat=2)}
            for p,v in zip(pairs,vals):a[p]=a[p[::-1]]=v
            active=sorted(set().union(*bad(L,a)))
            locked=set(L)-set(active)
            for ww in product((1,2),repeat=len(active)):
                w=dict(zip(active,ww))
                R,b=replicate(a,L,w)
                assert all(b[z,x] in L for x in R)
                u=minimize(a,L,locked,w)[0]
                v=minimize(b,R,locked)[0]
                assert u==v,(n,vals,w,u,v)
                count+=1
        print('n',n,'unital labelled with specified identity',n**len(pairs),'weight tests',count)

def tight():
    for code in [row.split()[2] for row in (root/'cert16.tsv').read_text().splitlines() if len(row.split())==10]:
        m=6
        L=list(range(m+2))
        a=table(m,code)
        t={(i,j):a[i][j] for i,j in product(L,repeat=2)}
        zero=[(i,j) for i,j in combinations(range(m),2) if a[i][j]==m+1]
        good=[b+(1,) for b in product((0,1),repeat=m) if all(b[i]*b[j]==(b+(1,))[a[i][j]]
                for i,j in combinations(range(m),2) if a[i][j]<=m)]
        allowed={}
        for i,j in combinations(L,2):
            ok=[t[i,j]]
            if j<m:
                ok.extend(v for v in range(m) if all(b[v]==b[i]*b[j] for b in good))
                if any(all(b[i]*b[j]<=b[x]*b[y] for b in good) for x,y in zero):ok.append(m+1)
            allowed[i,j]=sorted(set(ok))
        cost,_=minimize(t,L,{m,m+1},allowed=allowed)
        assert cost==7
        print('universal optimum at',code,cost)

def write(file,lines):
    (root/file).write_text('\n'.join('\t'.join(map(str,row)) for row in lines)+'\n',encoding='ascii',newline='\n')

def checkseed():
    L=list('uxyfg0cpqtz')
    B=seed()
    t={(a,b):B[a,b] for a,b in product(L,repeat=2)}
    for u,x,y in [(2,1,1),(1,2,2),(1,1,2),(2,3,1),(3,1,3)]:
        w=dict(zip('uxy',(u,x,y)))
        R,b=replicate(t,L,w)
        D=len(bad(R,b))
        assert D==4*(u+x+y)
        fixed=set('0cpqtz')
        a0=minimize(t,L,fixed,w)[0]
        a1=minimize(b,R,fixed)[0]
        assert a0==a1==x*y+x+y+u*(1+min(x,y))
        print('uxy',u,x,y,'D',D,'preserving',a1)
        if (u,x,y) in [(2,1,1),(1,2,2)]:
            val,repair=minimize(b,R,set())
            print('ordinary minimum by SAT',val,'edits',[(a,v,repair[a,v]) for a,v in combinations(R,2) if b[a,v]!=repair[a,v]])
            for typ,grid in [('table',b),('fixed',repair)]:
                write(f'copy{D}_{typ}.tsv',[['*',*R]]+[[i]+[grid[i,j] for j in R] for i in R])
            write(f'copy{D}_failures.tsv',[['a','b','c','(ab)c','a(bc)']]+[[a,d,c,b[b[a,d],c],b[a,b[d,c]]] for a,d,c in bad(R,b)])

if __name__=='__main__':
    small()
    checkseed()
    tight()

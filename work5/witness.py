"""A 69-element ordinary witness at D=16. The lower bound is analytic."""
from pathlib import Path
from itertools import product,combinations
import csv

root=Path(__file__).resolve().parent

def read(path):
    with path.open(encoding='ascii') as f:
        rows=csv.reader(f,delimiter='\t')
        L=next(rows)[1:]
        a={(r[0],s):v for r in rows for s,v in zip(L,r[1:])}
    assert len(a)==len(L)**2 and all(a[x,x]==x and a[x,y]==a[y,x] in L for x,y in a)
    return L,a

def failures(L,t):
    for i,j,k in product(L,repeat=3):
        x,y=t[t[i,j],k],t[i,t[j,k]]
        if x!=y:yield i,j,k,x,y

def save(name,rows):
    (root/name).write_text('\n'.join('\t'.join(row) for row in rows)+'\n',encoding='ascii',newline='\n')

def run():
    L,A=read(root/'copy16_table.tsv')
    base=list(failures(L,A))
    N=set(L)-{i for r in base for i in r[:3]}
    assert N==set('0cpqtz') and len(base)==16
    old=L+['e']
    N.add('e')
    for x in old:A[x,'e']=A['e',x]=x
    proj={x:x for x in old}
    for c in sorted(N):
        for i in range(8):proj[c+str(i)]=c
    labels=list(proj)
    assert len(labels)==69
    op={(i,j):(i if i==j else A[proj[i],proj[j]]) for i,j in product(labels,repeat=2)}
    new=op.copy()
    edits=[('x','y'),('x','g'),('y','f'),('u','g'),('u','y'),('u_1','g'),('u_1','y')]
    for i,j in edits:
        assert op[i,j]=='u'
        new[i,j]=new[j,i]='c'
    assert all(new[x,y]==op[x,y] for x in N for y in labels)
    assert all(op[x,y]==proj[y] for x in (f'e{i}' for i in range(8)) for y in labels if x!=y)
    for suffix,t in [('table',op),('fixed',new)]:
        save(f'witness69_{suffix}.tsv',[['*']+labels]+[[x]+[t[x,y] for y in labels] for x in labels])
    save('witness69_failures.tsv',[['a','b','c','(ab)c','a(bc)']]+base)
    _,A=read(root/'witness69_table.tsv')
    _,B=read(root/'witness69_fixed.tsv')
    assert list(failures(labels,A))==base and not list(failures(labels,B))
    assert sum(A[x,y]!=B[x,y] for x,y in combinations(labels,2))==7
    print('ordinary witness n=69, D=16, checked seven-edit repair')
    print('all changed to c:',edits)
    print('lower bound by protected rows and closure, see g16.md section 1.2')
if __name__=='__main__':run()

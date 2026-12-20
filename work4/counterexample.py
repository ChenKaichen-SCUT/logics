"""Smallest failure of the unguarded structural rule, fixed edit address 0,1.
Relabel any ordered proposal so that the exceptional set is the initial segment.
"""
from itertools import product,combinations
from audit import ROOT, failures


def examples(n,size):
    if n<size:
        return
    E=set(range(size))
    cells=list(combinations(range(n),2))
    # All absorptions involving E must hold, except the isolated double itself.
    # Try the internal pairs first and then the mixed pairs.
    a=[[i if i==j else -1 for j in range(n)] for i in range(n)]
    inside=[e for e in cells if max(e)<size]
    def rec(pos):
        if pos==len(todo):
            bad=failures(a)
            if any(set(t[:3])&E and set(t[:3])!=E for t in bad):
                return
            if not any(set(t[:3])==E for t in bad):
                return
            if size==2:
                if sum(set(t[:3])==E for t in bad)!=4:
                    return
                ds=[0,1]
            else:
                if a[0][1]!=0:
                    return
                ac,bc=a[0][2],a[1][2]
                if ac==0 and bc not in E:
                    ds=[a[0][bc]]
                elif bc==1 and ac not in E:
                    ds=[ac]
                elif bc==1 and ac==2:
                    ds=[1]
                else:
                    return
            for d in ds:
                b=[r.copy() for r in a]
                b[0][1]=b[1][0]=d
                if [t[:3] for t in failures(b)] != [t[:3] for t in bad if set(t[:3])!=E]:
                    yield a,b
            return
        i,j=todo[pos]
        for v in range(n):
            if pos==0 and size==3 and v!=0:
                continue
            a[i][j]=a[j][i]=v
            if all((size==2 and {x,y}==E) or x>=size and y>=size or
                   a[x][a[x][y]] in (-1,a[x][y]) and a[y][a[x][y]] in (-1,a[x][y])
                   for x,y in todo[:pos+1]):
                yield from rec(pos+1)
            a[i][j]=a[j][i]=-1
    todo=inside+[e for e in cells if e not in inside]
    yield from rec(0)


def run():
    for n in range(2,6):
        for size in (2,3):
            for a,b in examples(n,size):
                print('smaller failure',n,size,a,b)
                return
        print('no counterexample through n =',n)
    code='003453345345450'
    a=[[i if i==j else -1 for j in range(6)] for i in range(6)]
    for (i,j),c in zip(combinations(range(6),2),code):
        a[i][j]=a[j][i]=int(c)
    b=[r.copy() for r in a]
    b[0][1]=b[1][0]=3
    for name,op in [('before',a),('after',b)]:
        print(name,'D',len(failures(op)))
        for row in op:
            print(*row)
        print('x y z (xy)z x(yz)')
        for e in failures(op):
            print(*e)


if __name__=='__main__':
    run()

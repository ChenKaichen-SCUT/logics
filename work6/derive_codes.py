"""Reproduce the printed substitutions from the selected original rows.
This optional discovery script is unnecessary for verification.
"""
from itertools import combinations
from compact import BASE, PATCH, shift, F
from verify import SOURCE, M, table, defect, require, HEX

orders={5:2,6:0,7:0,8:0,9:0,10:0,13:2,14:0}
prefixes={5:[0,1,3,8],6:[0,2,6],7:[0,1,2],8:[0,1]}
rows={}
for line in (SOURCE/'spectrum.tsv').read_text(encoding='ascii').splitlines():
    order,d,w=line.split('\t')
    n=int(order)
    if n in orders and int(d)==M(n)-orders[n]:
        rows[n]=w
require(rows==BASE,'selected words differ')


def describe(a):
    intervals=[]
    for r in sorted(a):
        if not intervals or intervals[-1][-1]+2!=r:
            intervals.append([r])
        else:
            intervals[-1].append(r)
    return ','.join(str(g[0]) if len(g)==1 else f'{g[0]}-{g[-1]}' for g in intervals)


# Compute the targets still missing after padding and the allowed shifts.
# By induction smaller orders have already been checked.
spectra={1:{0},2:{0},3:{0,4,6,10,18},4:F(42)}
codes=[]
for n in range(5,15):
    covered=spectra[n-1].copy()
    for s in (1,2,3,5):
        if 3*s>n:
            continue
        start=shift(n,s)
        covered|={start+x+y+z for x in spectra[s] for y in spectra[s] for z in spectra[n-2*s]}
    if n==13:
        covered.add(M(n))
    need={M(n)-d for d in F(M(n))-covered}
    if need:
        for p in prefixes.get(n,[0]):
            a=table(n,'0'*p+rows[n][p:])
            found={}
            for i,j in combinations(range(n),2):
                orig=a[i][j]
                for v in range(n):
                    a[i][j]=a[j][i]=v
                    r=M(n)-defect(a)
                    if r in need:
                        found.setdefault(r,HEX[i]+HEX[j]+HEX[v])
                a[i][j]=a[j][i]=orig
            if found:
                seq=' '.join(found[r] for r in sorted(found))
                codes.append(f'{n} {p} {describe(found)} {seq}')
                need-=found.keys()
    require(not need,(n,need))
    spectra[n]=F(M(n))
require(codes==PATCH.strip().splitlines(),'certificate differs')
print('\n'.join(codes))

"""Check the literal manuscript data by ordered triples, not just script constants."""
import re
from itertools import product
from verify import ROOT, require, M, table, defect
from compact import BASE, PATCH, SHIFTS, F

src=(ROOT/'paper.tex').read_text(encoding='utf-8-sig')
bases={}
claims={}
for order,w,extra in re.findall(r'^(\d*)&\\word\{([0-9A-F]+)\}&(\w*)',src,re.M):
    if order:
        n=int(order)
        bases[n]=w
        claims[n]=[] if extra=='none' else [extra]
    else:
        bases[n]+=w
u=src.split('$W_{13}$ formed')[1].split(r'\end{center}')[0]
bases[13]=''.join(re.findall(r'\\word\{([0-9A-F]+)\}',u))
require(bases==BASE,'seed transcription')


def successes(a):
    return ['%d%d%d'%(x,y,z) for x,y,z in product(range(len(a)),repeat=3)
            if x<z and a[a[x][y]][z]==a[x][a[y][z]]]


def patched(n,p,code):
    i,j,v=[int(c,16) for c in code]
    a=table(n,'0'*p+bases[n][p:])
    require(0<=i<j<n and v<n,code)
    a[i][j]=a[j][i]=v
    return a


for n,L in claims.items():
    require(successes(table(n,bases[n]))==L,(n,L))
edits=re.findall(r'^([579])&(\d{3})&(\d)&(.*)',src,re.M)
require(len(edits)==9,'edits')
for order,code,r,entries in edits:
    n=int(order)
    out=successes(patched(n,0,code))
    require(sorted(out)==sorted(re.findall(r'\d{3}',entries)) and 2*len(out)==int(r),(n,code,out))
print('Printed base words and nine success lists verified.')

words=re.findall(r'^\d{6}(?:&\d{6}){4}',src,re.M)
require([defect(table(4,w)) for row in words for w in row.split('&')]==list(range(4,43,2)),words)
sets={1:{0},2:{0},3:{0,4,6,10,18},4:F(42)}
partial={n:set() for n in range(5,15)}
read=[]
for order,prefix,desc,items in re.findall(r'^(\d+)&(\d+)&([^&\n]+)&\\word\{([^}]+)\}',src,re.M):
    n,p=int(order),int(prefix)
    expected=[]
    for token in desc.split(', '):
        a=[int(x) for x in token.split('--')]
        expected.extend(range(a[0],a[-1]+1,2))
    got=[defect(patched(n,p,c)) for c in items.split()]
    require(got==[M(n)-r for r in expected],(order,desc,got))
    partial[n].update(got)
    read.append(f"{order} {prefix} "+desc.replace(', ',',').replace('--','-')+' '+items)
require(read==PATCH.strip().splitlines(),'table in script differs')
for n in range(5,15):
    found=sets[n-1].copy()|partial[n]
    if n==13:
        found.add(M(n))
    for s,d in [(1,1),(2,2),(3,6),(5,10)]:
        if 3*s>n:
            continue
        t=n-2*s
        q,h=divmod(t,d)
        k=2*s*((d-h)*q*(q-1)+h*q*(q+1))
        offset=M(n)-2*M(s)-M(t)-k
        found |= {offset+x+y+z for x in sets[s] for y in sets[s] for z in sets[t]}
    require(found==F(M(n)),n)
    sets[n]=found
print('Printed order-four witnesses and 96 codes re-evaluated by ordered triples.')

ends=list(map(int,re.search(r'^u_t&([0-9&]+)',src,re.M)[1].split('&')))
for n,(l,h) in SHIFTS.items():
    t=n-6
    def translate(d):
        return r'\text{--}' if d is None else '[%d,%d]'%(d+4,d+ends[t-5])
    row=next(s for s in src.splitlines() if s.startswith(str(n)+'&') and '&[' in s)
    cells=row.replace(' ','').rstrip('\\').split('&')
    require(cells[1:]==[str(l) if l else r'\text{--}',str(h),translate(l),translate(h)],cells)
print('All printed shift endpoints verified.')

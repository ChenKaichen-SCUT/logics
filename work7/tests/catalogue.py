"""Filter the pinned ETP list without importing either submitted checker."""
import hashlib
from collections import Counter
from pathlib import Path
from zipfile import ZipFile
from itertools import product
import csv

BASE=Path(__file__).resolve().parents[1]
def parse(t):
    t=t.replace(' ','')
    if len(t)==1:
        assert t in 'xyzwuv'
        return t
    depth=0
    for i,c in enumerate(t):
        depth+=(c=='(')-(c==')')
        if depth==0 and c in '◇*':
            return parse(t[:i]),parse(t[i+1:])
    assert depth==0 and t[0]=='(' and t[-1]==')'
    return parse(t[1:-1])

def seq(t):
    return t if type(t)==str else seq(t[0])+seq(t[1])

def records():
    path=BASE/'data/equations.txt'
    if not path.exists():
        path=BASE/'tmp/equations.txt'
    data=path.read_bytes()
    assert hashlib.sha256(data).hexdigest()=='e30e1a6735011ff36fdb228d37b232eb7cda9d4a836cbbefc69c07e6871c8010'
    lines=data.decode('utf8').splitlines()
    assert len(lines)==4694
    for i,line in enumerate(lines,1):
        L,R=map(parse,line.split('='))
        if all(len(seq(t))==len(set(seq(t))) for t in (L,R)):
            yield i,line,L,R

def supplied():
    reg={}
    proj={}
    for i,raw,L,R in records():
        if set(seq(L))==set(seq(R)):
            reg[i]=L,R
        if L=='x' and isinstance(R,tuple) and L in R:
            proj[i]=L,R
    assert (len(reg),len(proj))==(16,18)
    archive=BASE.parent/'linear-regular.zip'
    if archive.exists():
        with ZipFile(archive) as src:
            for name,expect in [('laws.tsv',reg),('projection.tsv',proj)]:
                lines=src.read(name).decode('utf-8-sig').splitlines()
                observed={}
                for row in lines:
                    key,law=row.split('\t')
                    observed[int(key[1:])]=tuple(map(parse,law.split('=')))
                assert len(lines)==len(expect) and observed==expect
        print('Submitted lists agree exactly (16 + 18).')
    return reg,proj
def path(t):
    p=''
    while isinstance(t,tuple):
        j=int('x' in seq(t[1]))
        p+=('l' if j==0 else 'r') if type(t[1-j])==str else ('L' if j==0 else 'R')
        t=t[j]
    assert t=='x'
    return p

def assigned(i,L,R,bf):
    from chains import mir
    a,b=seq(L),seq(R)
    shared=set(a)&set(b)
    if set(a)==set(b):
        if L==R:
            return 'I','-'
        if L[::-1]==R:
            return ('LR2' if len(a)==2 else 'LR3'),'-'
        return 'LRU','-'
    if not shared:
        return 'D'+str(0 if len(a)==1 else len(a)),'-'
    if len(a)==1:
        p=path(R)
        return ('VU' if p.isupper() else 'V1' if len(set(p.lower()))==1 else 'V0'),p
    if len(a)==2 and len(shared)==1:
        p=path(R if 'x' in shared else mir(R))
        if set(p.lower())=={'l'}:
            return ('U2' if len(p)==2 and p!='ll' else 'U1'),p
        return ('UC' if p[-1]=='r' else 'UU'),p
    if len(a)==2:
        if i in bf:
            return 'BF','chain'
        for code,ids in {'BC':[346,386,3435,4163,3589,3995,3602,4008],
                         'BI':[3431,4136],'BA':[343,379],'BP':[3730,3837],'BL':[329,381],
                         'Q1':[327,395,3324,4243,3527,4040]}.items():
            if i in ids:
                return code,'-'
        return '?','-'
    orient=lambda t:'R' if type(t[0])==str else 'L'
    f,g=orient(L),orient(R)
    if f=='L':
        a=a[::-1]
    if g=='L':
        b=b[::-1]
    if f==g:
        d=set(a)
        for _ in range(3):
            d={y for x,y in zip(a,b) if x in d}
        pattern=''.join(str(a.index(x)+1) if x in d and x in a else '.' for x in b)
        return {'12.':'Q1','1.3':'Q2','1..':'T1','...':'T0','..3':'T3',
                '.2.':'T2','.23':'T23','.32':'TS','21.':'TH'}.get(pattern,'?'),f+g+pattern
    assert f+g=='RL'
    pattern=''.join(str(a.index(x)+1) if x in a else '.' for x in b)
    if pattern[0]=='.' and '1' not in pattern:
        return 'TC',f+g+pattern
    if len(shared)==1:
        code='T2' if '2' in pattern or pattern[1]!='.' else ('TO' if pattern=='1..' else 'TM')
        return code,f+g+pattern
    return '?',f+g+pattern

def generate():
    from chains import write_chains
    bf=write_chains()
    reg,proj=supplied()
    results=[]
    summary=Counter()
    for i,s,L,R in records():
        a,b=seq(L),seq(R)
        common=''.join(x for x in a if x in b)
        code,pat=assigned(i,L,R,bf)
        if code=='I':
            status,ex='identical','all'
        elif code in ['D0','V0']:
            status,ex='gap','all (vacuous)'
        elif code in ['LRU','VU','UU','BF','BC','TH','Q1','Q2']:
            status,ex='unstable','none'
        elif code in ['LR2','V1','U1','UC','BA','BI','BL','D2']:
            status,ex='stable','1'
        elif code in ['LR3','D3','U2','BP','T0','T1','T23','T2','T3','TC','TO']:
            status,ex='stable','1/2'
        elif code in ('TM','TS'):
            status,ex='stable','1/2'
        else:
            assert code=='?'
            status,ex='open','?'
        group='original-16' if i in reg else 'original-18' if i in proj else 'additional-304'
        model='only-1' if code in ('D0','V0') or (code=='VU' and len(set(pat.lower()))>1) else 'all'
        if status=='open':
            print('open',i,s,pat)
        results.append([f'E{i}',s,group,len(a),len(b),common or '-',pat,model,status,status,ex,code])
        summary[group,status]+=1
    assert len(results)==338
    with (BASE/'results/status.tsv').open('w',encoding='utf8',newline='') as h:
        writer=csv.writer(h,delimiter='\t',lineterminator='\n')
        writer.writerow('id law group leaves_L leaves_R shared pattern exact_orders fixed extension exponent proof'.split())
        writer.writerows(results)
    print(summary)
    print(Counter(r[-3] for r in results))
    print(Counter(r[-2] for r in results))
    print(Counter(r[-1] for r in results))
    print('empty nontrivial targets',sum(r[-5]=='only-1' for r in results))

if __name__=='__main__':
    assert __debug__
    generate()

"""Build certificates for the residual shapes only. No historical input."""
from collections import Counter
from itertools import combinations, product
from shapes16 import root, normal, read
from pilot import failures, form

def decode(m,code):
    t=[[j if i==m else i if j==m or i==j else m+1 for j in range(m+2)] for i in range(m+2)]
    assert len(code)==m*(m-1)//2
    for (i,j),x in zip(combinations(range(m),2),code):
        t[i][j]=t[j][i]=int(x,16)
        assert t[i][j]<m+2
    return t

def options(t,m):
    cells=list(combinations(range(m),2))
    zeros=[(i,j) for i,j in cells if t[i][j]==m+1]
    edges=[(1<<i|1<<j,1<<t[i][j]) for i,j in cells if t[i][j]!=m+1]
    def close(x):
        x|=1<<m
        last=0
        while x!=last:
            last=x
            for e,v in edges:
                if x&v:x|=e
                if x&e==e:x|=v
        return x
    singles=[close(1<<v) for v in range(m)]
    choices={}
    for i,j in cells:
        c=close((1<<i)|(1<<j))
        vals=[(v,) for v in range(m) if singles[v]==c and v!=t[i][j]]
        if t[i][j]!=m+1:
            for r,s in zeros:
                if (c>>r)&(c>>s)&1:
                    vals.append((m+1,r,s))
                    break
        if vals: choices[i,j]=vals
    return choices

def solve(t,m):
    choices=options(t,m)
    tests=list((x,y,z) for x,z in combinations(range(m),2) for y in range(m))
    def go(d):
        best=None
        for x,y,z in tests:
            a,b=t[x][y],t[y][z]
            if t[a][z]==t[x][b]: continue
            if not d:return
            hits={e for i,j in ((x,y),(a,z),(y,z),(x,b))
                  if (e:=((i,j) if i<j else (j,i))) in choices}
            if not hits:return
            score=sum(len(choices[q]) for q in hits)
            if best is None or score<best[0]:
                best=score,hits
                if score==1:break
        if best is None:return []
        for x,y in sorted(best[1]):
            vals=choices.pop((x,y))
            old=t[x][y]
            for opt in vals:
                t[x][y]=t[y][x]=opt[0]
                a=go(d-1)
                if a is not None:return [(x,y,*opt)]+a
            t[x][y]=t[y][x]=old
            choices[x,y]=vals
    for d in (2,3,4,5,6,7):
        a=go(d)
        if a is not None:return a
    raise ValueError('no short certificate',m,t)

def transform(m,group):
    cells=list(combinations(range(m),2))
    for p in group:
        rev=[p.index(i) for i in range(m)]
        slots=[cells.index(tuple(sorted((rev[i],rev[j])))) for i,j in cells]
        mapping=''.join(format(x,'x') for x in p+(m,m+1))
        yield slots,mapping

def run():
    totals=Counter()
    allrows=[]
    full=[]
    for line in (root/'patterns16.tsv').read_text().splitlines():
        k,size,tag,shape=line.split('\t')
        if tag=='lemma': continue
        m=int(size)
        p=read(shape)
        group=normal(m,p,True)
        actions=list(transform(m,group))
        raw=(root/f'tmp/all/{k}.txt').read_text().splitlines()
        data=set(raw)
        assert len(raw)==len(data)
        local=0
        for code in sorted(raw):
            if code not in data: continue
            orbit={''.join(v[int(code[j],16)] for j in slots) for slots,v in actions}
            assert orbit<=data
            data-=orbit
            t=decode(m,code)
            assert frozenset(form(failures(t,m)))==frozenset(p)
            edits=solve(t,m)
            fields=' '.join(''.join(format(v,'x') for v in e) for e in edits)
            row=f'{k}\t{m}\t{code}\t{fields}'
            allrows.append(row)
            local+=1
            totals[m,len(edits)]+=1
            if len(edits)>=7 and totals[m,len(edits)]<=3: print('sample',row,flush=True)
        assert not data
        full.append(f'{k}\t{len(group)}\t{len(raw)}\t{local}')
        if int(k)%200==0:print('through id',k,'rows',len(allrows),flush=True)
    for name,rows in [('cert16',allrows),('counts16',full)]:
        (root/f'{name}.tsv').write_text('\n'.join(rows)+'\n',encoding='ascii',newline='\n')
    print('length counts per m')
    for m in range(3,11): print(m,*(totals[m,l] for l in range(1,8)))
    print('residual certificates',len(allrows))
if __name__=='__main__': run()

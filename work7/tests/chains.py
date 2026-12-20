"""Produce short equational derivations, then check them by direct substitution."""
from catalogue import records, seq, BASE

law={i:(a,b) for i,raw,a,b in records()}
def mir(t):
    return (mir(t[1]),mir(t[0])) if isinstance(t,tuple) else t.translate(str.maketrans('xy','yx'))

def key(t):
    return seq(t).translate(str.maketrans('zw','dd')) if type(t)==str else (key(t[0]),key(t[1]))

def substitute(t,e):
    return e[t] if type(t)==str else tuple(substitute(c,e) for c in t)

def show(t):
    return t if type(t)==str else '('+show(t[0])+show(t[1])+')'

def bindings(template,t):
    if type(template)==str:
        return {template:t}
    if type(t)==str:
        return None
    a,b=(bindings(u,v) for u,v in zip(template,t))
    if a and b:
        assert not a.keys()&b.keys()
        return a|b

def search(i,limit):
    a,b=law[i]
    def near(t,expand):
        if type(t)==str:
            return
        u,v=t
        if expand:
            yield substitute(b,dict(x=u,y=v,z='d',w='d'))
        e=bindings(b,t)
        if e:
            yield e['x'],e['y']
        for p in near(u,expand):
            yield (p,v)
        for p in near(v,expand):
            yield (u,p)
    last={a:None}
    todo=[a]
    for t in todo:
        for nxt in near(t,len(seq(t))<limit):
            if nxt in last:
                continue
            last[nxt]=t
            if len(seq(nxt))==2:
                path=[nxt]
                while path[-1]!=a:
                    path.append(last[path[-1]])
                return path[::-1]
            todo.append(nxt)
    raise ValueError(i)

def check(i,path):
    # Verification has no dependence on the search bound, choice of dummy, or direction.
    def instance(s,t,a,b):
        env={}
        def unify(template,expr):
            if type(template)==str:
                return env.setdefault(template,expr)==expr
            return type(expr)==tuple and all(unify(u,v) for u,v in zip(template,expr))
        return unify(a,s) and unify(b,t)
    def step(s,t):
        if any(instance(s,t,a,b) for a,b in (law[i],law[i][::-1])):
            return True
        if type(s)==str or type(t)==str:
            return False
        return any(s[1-j]==t[1-j] and step(s[j],t[j]) for j in (0,1))
    assert path[0]==law[i][0]!=path[-1] and len(seq(path[-1]))==2
    assert all(step(s,t) for s,t in zip(path,path[1:])), (i,path)

BASE_IDS=(334,338,3332,3351,3365,3374,3386,3392,3399,3408,3554,3568,3577,
          3595,3611,3638,3757,3771,3780,3792,3805)
def masters():
    lookup={key(b):i for i,(a,b) in law.items() if a==('x','y') and set('xy')<=set(seq(b))}
    for i in BASE_IDS:
        yield i,lookup[key(mir(law[i][1]))]

def write_chains():
    result={}
    for i,j in masters():
        path=search(i,17 if i==3577 else 11)
        for k,proof in [(i,path),(j,list(map(mir,path)))]:
            check(k,proof)
            result[k]=proof
    lines=['id\tsteps\tderivation']
    for i,path in sorted(result.items()):
        lines.append(f'E{i}\t{len(path)-1}\t'+' = '.join(map(show,path)))
    (BASE/'results/chains.tsv').write_bytes(('\n'.join(lines)+'\n').encode())
    print(len(result),'checked chains,',sum(len(p)-1 for p in result.values()),'single rewrites')
    return set(result)

if __name__=='__main__':
    assert __debug__
    write_chains()

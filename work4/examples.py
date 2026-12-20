"""Two smaller witnesses from the fifth stage. Standalone generation and SAT checks."""
from audit import ROOT, failures, meet_formula, pairs, Solver


def base(k,extra,signature):
    # k is a list of names, extra lists strict inequalities in the nuclear part.
    down = {v:{'0',v} for v in k}
    for x,y in extra:
        down[y].add(x)
    for _ in k:
        for y in k:
            down[y] = set().union(*(down[x] for x in down[y]))
    down.update({x:set('0'+s) for x,s in zip('uxyfg',signature)})
    for x in down:
        for y in down[x]:
            assert down[y] <= down[x]
    names = list('uxyfg'+k)
    def value(x,y):
        if x==y:
            return x
        if x in k or y in k:
            common = down[x] & down[y]
            v, = [i for i in k if down[i]==common]
            return v
        return {'fx':'x','gy':'y','fg':'t'}.get(''.join(sorted([x,y])),'u')
    return names,[[names.index(value(x,y)) for y in names] for x in names]


def ordinary():
    return base('0acpqbtrs',['ab','at','ct','pr','qr','ts'],
                ['c','cp','cq','acpbt','acqts'])


def obstruction():
    ns,a = base('0cpqt',['ct'],['c','cp','cq','cpt','cqt'])
    for i,row in enumerate(a):
        row.append(i)
    ns.append('z')
    a.append(list(range(len(ns))))
    pts = [(i,0) for i in ns]+[(i,1) for i in 'uxy0']
    b = [[pts.index((ns[a[ns.index(x)][ns.index(y)]],r&s)) for y,s in pts] for x,r in pts]
    return ns+list('UXYi'),b


def persist(name, labels, rows):
    text = ['\t'.join(labels)]
    text.extend('\t'.join(r) for r in rows)
    (ROOT/(name+'.tsv')).write_text('\n'.join(text)+'\n',encoding='ascii',newline='\n')


def run():
    for names,a in (ordinary(),obstruction()):
        n = len(a)
        bad = failures(a)
        assert len(bad)=={14:12,15:24}[n]
        assert all(a[i][i]==i for i in range(n)) and all(a[i][j]==a[j][i] for i,j in pairs(n))
        active = {i for r in bad for i in r[:3]}
        fixed = set(range(n))-active
        print('order',n,'defect',len(bad),'nucleus',''.join(names[i] for i in sorted(fixed)))
        def write(tag,b):
            persist(tag+str(n),['*']+names,[[x]+[names[v] for v in row] for x,row in zip(names,b)])
        write('table',a)
        persist('failures'+str(n),['x','y','z','(xy)z','x(yz)'],[[names[i] for i in r] for r in bad])
        if n==14:
            b = [row.copy() for row in a]
            for x,y in ('xg','fy','xy','ug','uy'):
                i,j = map(names.index,(x,y))
                assert names[b[i][j]]=='u'
                b[i][j] = b[j][i] = names.index('c')
            assert not failures(b)
            write('fixed',b)
            for h in (4,5):
                with Solver(name='glucose42',bootstrap_with=meet_formula(a,h).cl) as s:
                    assert s.solve()==(h==5)
                    print('ordinary <=',h,'SAT' if h==5 else 'UNSAT')
        else:
            with Solver(name='glucose42',bootstrap_with=meet_formula(a,None,fixed).cl) as s:
                assert not s.solve()
                print('preserving UNSAT')


if __name__=='__main__':
    run()

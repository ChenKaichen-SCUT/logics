"""Read the *specific* historical entries needed for the D=16 descent.
No archived generator, solver, or coverage test is run.
"""
from ast import literal_eval
from collections import Counter
from itertools import combinations
from math import prod
from verify16 import root, table, failed, verify, digits

def order_pair(x,y):return ''.join(digits[i] for i in sorted((x,y)))

def marked():
    H={}
    for line in (root.parent/'work4/heavy.tsv').read_text().splitlines():
        d,ms,code,mark,*edits=line.split()
        if d!='8':continue
        m=int(ms)
        h=tuple(map(int,mark))
        assert len(set(h))==3 and list(h)==sorted(h) and max(h)<m
        key=(m,code,h)
        assert key not in H
        t=table(m,code)
        edits=verify(m,t,edits)
        assert len(edits)<=2
        for i,j in combinations(h,2):
            if t[i][j] in h or t[i][j]>=m: assert (i,j) not in edits
        H[key]=edits
    assert len(H)==194
    print('static D=8 triples of marks',len(H),'lengths',sorted(Counter(map(len,H.values())).items()))
    allmarks=set()
    oldfour={}
    costs=Counter()
    rows=0
    alt=Counter()
    for line in (root.parent/'work/certificates.tsv').read_text().splitlines()[1:]:
        ms,code,d,_,old,why=line.split('\t')
        if d!='8':continue
        rows+=1
        m=int(ms)
        t=table(m,code)
        p=failed(t)
        assert sum(p.values())==4
        def W(h):return sum(2*w*prod(1+(a in h) for a in e) for e,w in p.items())
        for h in combinations(range(m),3):
            if W(h)==24:allmarks.add((m,code,h))
        if m==4:
            if sorted(p.values())!=[2,2]:
                if len(literal_eval(old))==2: assert code=='013255' and sorted(p.values())==[1,1,2]
                continue
            a,b=map(set,p)
            i,j=sorted(a^b)
            edits=[''.join(map(str,(*e,*(w or ())))) for e,w in zip(literal_eval(old),literal_eval(why))]
            pairs=verify(m,t,edits)
            assert (i,j) not in pairs and len(pairs)<=2
            if len(pairs)==2:oldfour[code]=(order_pair(i,j),tuple(order_pair(*c) for c in sorted(pairs)))
        for h in combinations(range(m),2):
            if W(h)!=16:continue
            assert list(p.values())==[2,2] and all(len(set(e)&set(h))==1 for e in p)
            choices=[v for v in range(m) if v not in h and sum(v in e for e in p)==1]
            if not choices:
                assert m==4
                alt['four']+=1
            else:
                alt['mark']+=1
                for v in choices:
                    key=(m,code,tuple(sorted((*h,v))))
                    edits=H[key]
                    if t[h[0]][h[1]] in h or t[h[0]][h[1]]>=m:assert h not in edits
                    cost=sum(prod(1+(a in h) for a in e) for e in edits)
                    assert cost<=6
                    costs[cost]+=1
    assert allmarks==H.keys() and rows==41
    assert oldfour=={
        '000005':('01',('02','12')), '000015':('01',('02','12')),
        '000115':('01',('02','12')), '005015':('02',('01','12')),
        '005152':('01',('02','12')), '005533':('03',('01','13')),
        '023555':('23',('02','03'))}
    print('relative to 41 stored representatives, possible pairs of marks',sorted(alt.items()))
    print('per augmented choice, original cost',sorted(costs.items()))
    for code,(h,cells) in oldfour.items():print(code,h,*cells)

def exceptional():
    # Labels u,x,y,g,f. Match page 7 in both orientations.
    a=table(5,'0000001206')
    assert sum(failed(a).values())==6
    for xy in ('12','21'):
        x,y=xy
        f,g='43' if x=='1' else '34'
        cells=[order_pair(int(i),int(j)) for i,j in [(x,g),(y,f),(x,y),('0',g),('0',y)]]
        pairs=verify(5,a,[e+'634' for e in cells])
        costs=[sum(1+(v in e) for e in pairs) for v in range(3)]
        print('D=12 exceptional changes',*cells,'costs at u,x,y',costs)
        assert costs==([7,7,8] if x=='1' else [7,8,7])
    # The independently proposed tight block in the residual search.
    t=table(6,'722252242222222')
    assert failed(t)=={(0,1,i):2 for i in range(2,6)}
    C=verify(6,t,[e+'701' for e in ('04','15','45','12','24','13','34')])
    assert len(C)==7
    print('D=16 tight block f,g,u,U,y,x 722252242222222. Seven edits checked.')

def budget():
    vals={0:0,4:1,6:1,8:2,10:2,12:5,14:3}
    top=lambda d:max(v for x,v in vals.items() if x<=d)
    for d in list(vals)[1:]:
        base=vals[d]+top(16-d)
        costs=[w*vals[d]+top(16-d-4*(w-1)) for w in range(2,2+(16-d)//4)]
        if d<=10:assert max(costs,default=0)<=6
        assert base<=6
        print('image',d,'unweighted',base,'one heavy w=2,3,...',costs if d!=12 else 'special argument')
if __name__=='__main__':
    budget()
    marked()
    exceptional()

"""Try to falsify the single-layer theorem on all fully active blocks with m<=3.
Compute the certificate optimum by trying lists of final outputs, the extension
optimum independently by a SAT model of the meet order. No defect cutoff.
"""
from itertools import product
from collections import Counter
from audit import allowed, table, pairs, failures, meet_formula, Solver


def worst(m, a):
    # Explicit sets, two replicas per Boolean vector.
    omega = [(v+(1,),j) for v in product((0,1), repeat=m) for j in range(2)
             if all(a[x][y]==m+1 or v[x]*v[y] == (v+(1,))[a[x][y]] for x,y in pairs(m))]
    sig = [frozenset(b for b in omega if b[0][x]) for x in range(m+1)]
    lower = {frozenset()} | {frozenset([b]) for b in omega}
    lower.update(sig[x]&sig[y] for x,y in pairs(m) if a[x][y]==m+1)
    while True:
        t = lower | {d & s for d in lower for s in sig}
        if t == lower:
            break
        lower = t
    sign = sig + sorted(lower, key=lambda d:(len(d),sorted(d)))
    return [[a[i][j] if max(i,j)<=m and a[i][j]!=m+1 else sign.index(x&y,m+1)
             for j,y in enumerate(sign)] for i,x in enumerate(sign)]


def run():
    counts = Counter()
    for m in range(2,4):
        for code in product(range(m+2),repeat=len(pairs(m))):
            a = table(m,code)
            errors = failures(a)
            if {x for row in errors for x in row[:3]} != set(range(m)):
                continue
            opts = allowed(m,a)
            cost = min(sum(x!=y for x,y in zip(code,trial))
                       for trial in product(*[{val[0] for val in opts[e]} for e in pairs(m)])
                       if not failures(table(m,trial)))
            b = worst(m,a)
            assert [e[:3] for e in failures(b)] == [e[:3] for e in errors]
            for h in (cost-1,cost):
                f = meet_formula(b,h,range(m,len(b)))
                with Solver(name='glucose42',bootstrap_with=f.cl) as solver:
                    assert solver.solve() == (h==cost), (m,code,cost,h)
            counts[m,cost] += 1
    print('m certificate_minimum labelled_blocks')
    for e in sorted(counts):
        print(*e,counts[e])
    print('All',sum(counts.values()),'extension minima agree.')


if __name__ == '__main__':
    run()

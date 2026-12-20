"""Independent coverage and certificate checks. python -B work4/audit.py
Requires python-sat. No project code or supplied enumeration is imported.
"""
from collections import Counter, defaultdict
from itertools import combinations, permutations, product
from math import factorial
from pathlib import Path
from pysat.solvers import Solver
from pysat.card import CardEnc
import sys

ROOT = Path(__file__).resolve().parent
DIGITS = '0123456789ABCDEF'
if not __debug__:
    raise RuntimeError('Run with assertions enabled')


def pairs(m):
    return list(combinations(range(m), 2))


def table(m, code):
    n = m + 2
    a = [[i if i == j else m + 1 if m + 1 in (i, j) else j if i == m else i
          for j in range(n)] for i in range(n)]
    assert len(code) == len(pairs(m))
    for (i, j), v in zip(pairs(m), code):
        assert 0 <= v < n
        a[i][j] = a[j][i] = v
    return a


def failures(a):
    return [(i,j,k,a[a[i][j]][k],a[i][a[j][k]]) for i,j,k in product(range(len(a)), repeat=3)
            if a[a[i][j]][k] != a[i][a[j][k]]]


def support(m, a, defect):
    errors = failures(a)
    assert len(errors) == defect
    assert {i for e in errors for i in e[:3]} == set(range(m))
    arrows = sorted((i,k) for i,j,k,_,_ in errors if i == j)
    bad = Counter(tuple(sorted((i,j,k))) for i,j,k,_,_ in errors if len({i,j,k}) == 3)
    assert all(q in (4,6) for q in bad.values())
    return tuple(arrows), tuple(sorted((q//2, *e) for e,q in bad.items()))


def patterns(m, defect):
    """No first-appearance order, no input list. All covers by 2- and 3-sets."""
    r = range(m)
    tr = list(combinations(r, 3))
    ed = pairs(m)
    for nt in range(defect//4 + 1):
        for weights in product((2,3), repeat=nt):
            rem = defect//2 - sum(weights)
            if rem < 0 or 3*nt+2*(rem//2) < m:
                continue
            for ts in combinations(tr, nt):
                used = set().union(*ts)
                if len(used)+2*(rem//2) < m:
                    continue
                inner = set(e for t in ts for e in combinations(t, 2))
                for nb in range((m-len(used)+1)//2, rem//2 + 1):
                    ns = rem - 2*nb
                    if ns > len(inner):
                        continue
                    for both in combinations(ed, nb):
                        if len(used.union(*both)) != m:
                            continue
                        fixed = list(both) + [(j,i) for i,j in both]
                        for one in combinations(sorted(inner.difference(both)), ns):
                            for dirs in product((1,-1), repeat=ns):
                                ar = tuple(sorted(fixed+[e[::d] for e,d in zip(one,dirs)]))
                                yield ar, tuple(sorted((w,*t) for w,t in zip(weights,ts)))


def rename(pat, p):
    ar, ts = pat
    return (tuple(sorted((p[i],p[j]) for i,j in ar)),
            tuple(sorted((w,*sorted((p[i],p[j],p[k]))) for w,i,j,k in ts)))


def pattern_orbits(m, defect):
    pool = set(patterns(m, defect))
    while pool:
        t = min(pool)
        maps, group = {}, []
        for p in permutations(range(m)):
            u = rename(t,p)
            maps.setdefault(u, p+(m,m+1))
            if u == t:
                group.append(p+(m,m+1))
        assert set(maps) <= pool and len(group)*len(maps) == factorial(m)
        pool.difference_update(maps)
        yield t, maps, group


def translate(m, code, p):
    a = table(m, code)
    q = [p.index(i) for i in range(m)]
    return bytes(p[a[q[i]][q[j]]] for i,j in pairs(m))


class Formula:
    def __init__(self, n):
        self.n = n
        self.top = 0
        self.cl = []
        self.val = {}
        for i in range(n):
            for j in range(i,n):
                cell = self.vector()
                self.val[i,j] = self.val[j,i] = cell
                if i == j:
                    self.cl.append([cell[i]])

    def new(self):
        self.top += 1
        return self.top

    def vector(self):
        v = [self.new() for _ in range(self.n)]
        self.cl.append(v)
        self.cl.extend([-x,-y] for x,y in combinations(v,2))
        return v

    def outer(self, i, j, k, result):
        # One-hot mux for (ij)k. The selected cell and result coincide.
        for v, sel in enumerate(self.val[i,j]):
            for x,y in zip(self.val[v,k], result):
                self.cl.append([-sel,-x,y])
                self.cl.append([-sel,x,-y])

    def same(self, a,b):
        eq = self.new()
        for x,y in zip(a,b):
            self.cl.extend([[-x,-y,eq],[-eq,-x,y],[-eq,x,-y]])
        return eq

    def read(self, solver, m):
        model = set(solver.get_model())
        return bytes(next(v for v,x in enumerate(self.val[e]) if x in model) for e in pairs(m))

    def ban(self, m, code):
        return [-self.val[e][v] for e,v in zip(pairs(m),code)]


def block_formula(m, pat):
    f = Formula(m+2)
    for i in range(m+2):
        f.cl += [[f.val[i,m][i]], [f.val[i,m+1][m+1]]]
    arrows, triples = pat
    for i,j in permutations(range(m), 2):
        for v,x in enumerate(f.val[i,j]):
            y = f.val[i,v][v]
            f.cl.append([-x, -y if (i,j) in arrows else y])
    bad = {(i,j,k):w for w,i,j,k in triples}
    for i,j,k in combinations(range(m), 3):
        kind = bad.get((i,j,k), 0)
        a = f.vector()
        b,c = (f.vector(), f.vector()) if kind else (a,a)
        f.outer(i,j,k,a)
        f.outer(j,k,i,b)
        f.outer(k,i,j,c)
        if kind:
            flags = [f.same(x,y) for x,y in combinations([a,b,c],2)]
            if kind == 3:
                f.cl.extend([-x] for x in flags)
            else:
                f.cl.append(flags)
                f.cl.extend([-x,-y] for x,y in combinations(flags,2))
    return f


def allowed(m,a):
    # A bit mask is an assignment, including the unit bit.
    models = [s for s in range(1<<m, 1<<(m+1)) if all(
        a[i][j] == m+1 or ((s>>i)&(s>>j)&1) == (s>>a[i][j])&1 for i,j in pairs(m))]
    sig = [{s for s in models if (s>>i)&1} for i in range(m)]
    opts = {}
    for i,j in pairs(m):
        target = sig[i] & sig[j]
        opt = {(v,) for v in range(m) if target == sig[v]}
        opt |= {(m+1,r,s) for r,s in pairs(m) if a[r][s] == m+1 and target <= sig[r] & sig[s]}
        opts[i,j] = opt
    return opts


def certificate(m, code, edits):
    a = table(m,code)
    opts = allowed(m,a)
    seen = set()
    for edit in edits:
        i,j,v,*w = edit
        assert (i,j) not in seen and a[i][j] != v and (v,*w) in opts[i,j]
        seen.add((i,j))
        a[i][j] = a[j][i] = v
    assert not failures(a)


def records(k):
    data = defaultdict(list)
    sizes = Counter()
    for line in (ROOT/f'cert{k}.tsv').read_text().splitlines():
        num, s, *parts = line.split()
        m = int(num)
        assert 2 <= m <= 3*k//4
        code = bytes(map(DIGITS.index,s))
        edits = [tuple(map(DIGITS.index,t)) for t in parts]
        pat = support(m,table(m,code),k)
        certificate(m,code,edits)
        data[m,pat].append(code)
        sizes[len(edits)] += 1
        if len(edits) > 3:
            print('long certificate',m,s,len(edits))
    print('length counts',sorted(sizes.items()))
    return data


def tiny(m, k):
    # Direct enumeration before using pattern restrictions or SAT.
    for v in product(range(m+2), repeat=len(pairs(m))):
        a = table(m,v)
        bad = failures(a)
        if len(bad) == k and len({x for e in bad for x in e[:3]}) == m:
            yield bytes(v)


def audit(k):
    data = records(k)
    total = [0]*5
    print('m shapes labelled_shapes fixed_tables orbits labelled_tables')
    for m in range(2,3*k//4+1):
        raw = set(tiny(m,k)) if m <= 4 else None
        sums = [0]*5
        for t,maps,group in pattern_orbits(m,k):
            fixed = set()
            count = 0
            for u,p in maps.items():
                for v in data.pop((m,u),[]):
                    count += 1
                    q = tuple(p.index(i) for i in range(m+2))
                    rep = translate(m,v,q)
                    assert support(m,table(m,rep),k) == t
                    orbit = {translate(m,rep,g) for g in group}
                    assert not fixed.intersection(orbit)
                    fixed.update(orbit)
            if raw is not None:
                for p in maps.values():
                    for code in fixed:
                        raw.remove(translate(m,code,p))
            f = block_formula(m,t)
            with Solver(name='cadical195',bootstrap_with=f.cl) as s:
                if fixed:
                    assert s.solve(assumptions=[-lit for lit in f.ban(m,min(fixed))])
                for v in sorted(fixed):
                    s.add_clause(f.ban(m,v))
                if s.solve():
                    missing = f.read(s,m)
                    assert support(m,table(m,missing),k) == t
                    raise ValueError(('missing',m,missing.hex(),t))
            for i,x in enumerate((1,len(maps),len(fixed),count,len(fixed)*len(maps))):
                sums[i] += x
        assert not raw
        print(m,*sums,flush=True)
        total = [x+y for x,y in zip(total,sums)]
    assert not data
    print('totals',*total)
    print('All residual SAT instances UNSAT. Direct enumeration through m=4 agrees.')


def meet_formula(a, budget=None, frozen=(), domains=None):
    # Semilattice via the graph of the order, without bracket variables.
    n = len(a)
    f = Formula(n)
    r = range(n)
    le = [[f.val[i,j][i] for j in r] for i in r]
    for i,j,k in product(r, repeat=3):
        f.cl.append([-le[i][j],-le[j][k],le[i][k]])
    changed = []
    for i,j in pairs(n):
        same = f.val[i,j][a[i][j]]
        changed.append(-same)
        if i in frozen or j in frozen:
            f.cl.append([same])
        if domains and (i,j) in domains:
            f.cl.append([f.val[i,j][v] for v in domains[i,j]])
        for v,x in enumerate(f.val[i,j]):
            f.cl += [[-x,le[v][i]],[-x,le[v][j]]]
            for w in r:
                f.cl.append([-x,-le[w][i],-le[w][j],le[w][v]])
    if budget is not None:
        f.cl.extend(CardEnc.atmost(changed, bound=budget, top_id=f.top).clauses)
    return f


def read_table(name):
    rows = [s.split() for s in (ROOT/name).read_text().splitlines()]
    labels = rows[0][1:]
    assert labels == [row[0] for row in rows[1:]] and len(set(labels)) == len(labels)
    a = [[labels.index(t) for t in row[1:]] for row in rows[1:]]
    assert all(len(row) == len(a) for row in a)
    assert all(a[i][i] == i for i in range(len(a))) and all(a[i][j] == a[j][i] for i,j in pairs(len(a)))
    return labels,a


def lower16():
    names,a = read_table('table16.tsv')
    labels,b = read_table('fixed16.tsv')
    assert labels == names and len(a) == 16 and len(failures(a)) == 12 and not failures(b)
    edits = [(names[i]+names[j], names[b[i][j]]) for i,j in pairs(16) if a[i][j]!=b[i][j]]
    assert len(edits) == 5
    print('16-point edits',edits)
    for row in failures(a):
        print(*(names[i] for i in row))
    for h in [4,5]:
        with Solver(name='glucose42',bootstrap_with=meet_formula(a,h).cl) as s:
            assert s.solve() == (h == 5)
            print('16-point ordinary cost <=',h,'SAT' if h == 5 else 'UNSAT')
    a = table(5,bytes(map(int,'0000001206')))
    dom = {e:{v[0] for v in vals} for e,vals in allowed(5,a).items()}
    for h in [4,5]:
        with Solver(name='glucose42',bootstrap_with=meet_formula(a,h,[5,6],dom).cl) as s:
            assert s.solve() == (h == 5)
            print('exceptional certificate <=',h,'SAT' if h == 5 else 'UNSAT')


def nonminimal():
    # Counterexample to interpreting uniqueness as mere existence of five edits.
    code = bytes(map(int, '000125'))
    a = table(4,code)
    support(4,a,12)
    print('m=4 unit=4 zero=5 code=000125')
    for row in a:
        print(*row)
    print('x y z (xy)z x(yz)')
    for row in failures(a):
        print(*row)
    for s in ('122 232','01523 02523 03523 122 13523'):
        certificate(4,code,[tuple(map(int,v)) for v in s.split()])
        print('valid edits',s)


if __name__ == '__main__':
    k = int(sys.argv[1]) if len(sys.argv)>1 else 12
    if k == 12:
        lower16()
        nonminimal()
    audit(k)

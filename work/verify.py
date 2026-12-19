"""Independent certificate checker. No imports from the search programs.

python verify.py                check edits, characters, orbits, small orders
python verify.py --sat          also prove coverage through m=6 with python-sat
"""
from ast import literal_eval
from itertools import combinations, permutations, product
from pathlib import Path
import sys


def check(ok, data):
    if not ok:
        raise AssertionError(data)


def decode(m, s):
    # Unit m and zero m+1 are fixed; use a dictionary for the full table.
    z = m+1
    t = {(x, x): x for x in range(z+1)}
    for x in range(z+1):
        t[x, m] = t[m, x] = x
        t[x, z] = t[z, x] = z
    for (i, j), d in zip(combinations(range(m), 2), s):
        t[i, j] = t[j, i] = int(d)
    check(len(t) == (m+2)**2 and all(0 <= v <= z for v in t.values()), s)
    return t


def errors(m, t):
    return [(i, j, k) for i, j, k in product(range(m+2), repeat=3)
            if t[t[i, j], k] != t[i, t[j, k]]]


def closure(t, m, start):
    # Smallest 1-set of an admissible character containing start.
    s = set(start) | {m}
    while True:
        old = s.copy()
        for i, j in combinations(range(m), 2):
            v = t[i, j]
            if v != m+1:
                if v in s:
                    s.update((i, j))
                if i in s and j in s:
                    s.add(v)
        if s == old:
            return s


def certify(m, code, d, k, edits, witnesses):
    t = decode(m, code)
    bad = errors(m, t)
    check(len(bad) == d and set().union(*map(set, bad)) == set(range(m)), code)
    stats = {}
    for f in bad:
        key = tuple(sorted(f))
        stats[key] = stats.get(key, 0) + 1
    check(k == tuple(list(stats.values()).count(i) for i in (2, 4, 6)), code)
    check(1 <= len(edits) == len(witnesses) <= d//4 and d <= 8, code)
    new = t.copy()
    for (x, y, v), w in zip(edits, witnesses):
        check(0 <= x < y < m and new[x, y] == t[x, y] != v, code)
        forced = closure(t, m, (x, y))
        if v == m+1:
            check(w is not None and 0 <= w[0] < w[1] < m and t[w] == v, code)
            check(set(w) <= forced, code)
        else:
            check(0 <= v < m and v in forced and w is None, code)
            check({x, y} <= closure(t, m, (v,)), code)
        new[x, y] = new[y, x] = v
    check(not errors(m, new), code)
    orbit = set()
    for p in permutations(range(m)):
        q = p + (m, m+1)
        a = {(q[i], q[j]): q[v] for (i, j), v in t.items()}
        orbit.add("".join(str(a[pair]) for pair in combinations(range(m), 2)))
    check(code == min(orbit), code)
    return orbit


def direct(m):
    for row in product(range(m+2), repeat=m*(m-1)//2):
        bad = errors(m, decode(m, row))
        if len(bad) <= 8 and {x for f in bad for x in f} == set(range(m)):
            yield "".join(map(str, row))


def sat(m, covered):
    """Find any missing labelled block. No assumptions about support patterns."""
    from pysat.card import CardEnc
    from pysat.formula import IDPool
    from pysat.solvers import Solver
    ids = IDPool()
    a = range(m)
    b = range(m+2)
    clauses = []
    def var(i, j, v):
        return ids.id(("value", min(i, j), max(i, j), v))
    def one(xs):
        clauses.append(xs)
        clauses.extend([[-x, -y] for x, y in combinations(xs, 2)])
    for i in b:
        for j in range(i, m+2):
            one([var(i, j, v) for v in b])
        clauses.extend([[var(i, i, i)], [var(i, m, i)], [var(i, m+1, m+1)]])
    def term(i, j, k, v):
        return ids.id(("left", min(i, j), max(i, j), k, v))
    for i in a:
        for j in range(i, m):
            for k in a:
                one([term(i, j, k, v) for v in b])
                for u, v in product(b, b):
                    clauses.append([-var(i, j, u), -var(u, k, v), term(i, j, k, v)])
    flags = {}
    for i, k in combinations(a, 2):
        for j in a:
            f = flags[i, j, k] = ids.id(("bad", i, j, k))
            for v in b:
                l, r = term(i, j, k, v), term(j, k, i, v)
                clauses.extend([[-l, r, f], [-l, -r, -f]])
    for x in a:
        clauses.append([f for t, f in flags.items() if x in t])
    clauses.extend(CardEnc.atmost(list(flags.values()), bound=4, vpool=ids).clauses)
    pairs = list(combinations(a, 2))
    with Solver(name="g4", bootstrap_with=clauses) as solver:
        def block(code):
            solver.add_clause([-var(i, j, int(v)) for (i, j), v in zip(pairs, code)])
        def decoded_model():
            model = set(solver.get_model())
            return "".join(str(v) for i, j in pairs for v in b if var(i, j, v) in model)
        # Positive control: withhold one known model before the final coverage query.
        control = min(covered)
        for code in sorted(covered - {control}):
            block(code)
        check(solver.solve(), ("control missing", m, control))
        recovered = decoded_model()
        check(recovered == control, ("uncovered", m, recovered, errors(m, decode(m, recovered))))
        print("recovered omitted control:", control)
        block(control)
        if solver.solve():
            missing = decoded_model()
            raise AssertionError(("uncovered", m, missing, errors(m, decode(m, missing))))
    return "UNSAT"


def main():
    lines = Path(__file__).with_name("certificates.tsv").read_text(encoding="ascii").splitlines()
    for m in range(2, 7):
        seen, count = set(), 0
        for line in lines[1:]:
            size, code, d, k, e, w = line.split("\t")
            if int(size) != m:
                continue
            orbit = certify(m, code, int(d), literal_eval(k), literal_eval(e), literal_eval(w))
            check(not orbit & seen, code)
            seen |= orbit
            count += 1
        print("m", m, "certificates", count, "all labelled blocks", len(seen))
        check((count, len(seen)) == {2: (1, 1), 3: (10, 44), 4: (17, 354),
                                     5: (10, 750), 6: (9, 4050)}[m], ("size", m))
        if m <= 4:
            check(set(direct(m)) == seen, ("direct", m))
            print("direct comparison OK")
        if "--sat" in sys.argv:
            print("uncovered block:", sat(m, seen))
    print("edits, characters and orbits verified")
    if "--sat" not in sys.argv:
        print("Use --sat for the independent coverage check at m=5,6.")


if __name__ == "__main__":
    main()

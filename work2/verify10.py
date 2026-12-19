"""Independent D=10 witness, orbit and SAT checks. No search program imports."""
import sys
from ast import literal_eval
from collections import Counter
from itertools import combinations, permutations, product
from pathlib import Path

if not __debug__:
    raise RuntimeError("Enable assertions")


def decode(m, code):
    pairs = list(combinations(range(m), 2))
    assert len(code) == len(pairs) and all(0 <= int(x) <= m+1 for x in code)
    a = {}
    for i, j in product(range(m+2), repeat=2):
        if i == j or m+1 in (i, j):
            a[i, j] = max(i, j)
        elif m in (i, j):
            a[i, j] = min(i, j)
    for (x, y), v in zip(pairs, code):
        a[x, y] = a[y, x] = int(v)
    return a


def failures(m, a):
    return [(x, y, z) for x, y, z in product(range(m+2), repeat=3)
            if a[a[x, y], z] != a[x, a[y, z]]]


def closure(a, m, *seed):
    s = set(seed) | {m}
    while True:
        prior = s.copy()
        for (i, j), k in a.items():
            if k != m+1:
                if k in s:
                    s.update((i, j))
                if i in s and j in s:
                    s.add(k)
        if s == prior:
            return s


def check(m, code, spec, edits):
    a = decode(m, code)
    bad = failures(m, a)
    assert len(bad) == 10 and {i for f in bad for i in f} == set(range(m))
    nums = Counter(Counter(tuple(sorted(f)) for f in bad).values())
    assert spec == (nums[2], nums[4], nums[6])
    b = a.copy()
    assert 1 <= len(edits) <= 2
    for x, y, v, witness in edits:
        assert 0 <= x < y < m and b[x, y] == a[x, y] != v
        forced = closure(a, m, x, y)
        if v == m+1:
            i, j = witness
            assert 0 <= i < j < m and a[i, j] == v and {i, j} <= forced
        else:
            assert witness is None and 0 <= v < m and v in forced
            assert {x, y} <= closure(a, m, v)
        b[x, y] = b[y, x] = v
    assert not failures(m, b)
    orbit = set()
    pairs = list(combinations(range(m), 2))
    for p in permutations(range(m)):
        q = p+(m, m+1)
        image = {(q[i], q[j]): q[v] for (i, j), v in a.items()}
        orbit.add("".join(str(image[pair]) for pair in pairs))
    assert min(orbit) == code
    return orbit


def coverage(m, known):
    """Independent SAT question. Compare outer cells conditional on both inner values."""
    from pysat.card import CardEnc
    from pysat.formula import IDPool
    from pysat.solvers import Solver
    ids = IDPool()
    labels = range(m)
    values = range(m+2)
    pairs = list(combinations(labels, 2))
    clauses = []

    def val(i, j, v):
        return ids.id((min(i, j), max(i, j), v))

    for i in values:
        for j in range(i, m+2):
            row = [val(i, j, v) for v in values]
            clauses.append(row)
            clauses.extend([-p, -q] for p, q in combinations(row, 2))
        clauses.extend([[val(i, i, i)], [val(i, m, i)], [val(i, m+1, m+1)]])

    flags = {}
    for i, k in pairs:
        for j in labels:
            f = flags[i, j, k] = ids.id(("F", i, j, k))
            for u, v in product(values, repeat=2):
                guards = [-val(i, j, u), -val(j, k, v)]
                for w in values:
                    l, r = val(u, k, w), val(i, v, w)
                    clauses.append(guards+[-l, r, f])
                    clauses.append(guards+[-l, -r, -f])
    for i in labels:
        clauses.append([f for triple, f in flags.items() if i in triple])
    # m=2 gives only two flags, so a sum of five is impossible.
    if len(flags) < 5:
        clauses.append([-val(0, 0, 0)])
    else:
        clauses.extend(CardEnc.equals(list(flags.values()), bound=5, vpool=ids).clauses)

    def exclude(s):
        return [-val(i, j, int(v)) for (i, j), v in zip(pairs, s)]

    with Solver(name="cadical195", bootstrap_with=clauses) as solver:
        control = min(known, default=None)
        for code in sorted(known-{control}):
            solver.add_clause(exclude(code))
        if control is not None:
            # Force the control explicitly. The final solve has no assumptions.
            assert solver.solve(assumptions=[-x for x in exclude(control)])
            solver.add_clause(exclude(control))
        if solver.solve():
            model = set(solver.get_model())
            code = "".join(str(v) for i, j in pairs for v in values if val(i, j, v) in model)
            raise AssertionError(("missing", m, code, failures(m, decode(m, code))))
        print(m, "control", control, "uncovered UNSAT", flush=True)


def main():
    rows = Path(__file__).with_name("certificates10.tsv").read_text(encoding="ascii").splitlines()
    assert rows[0] == "m\tcode\tR,T,U\tedits_with_witness"
    seen = {m: set() for m in range(2, 7)}
    counts = Counter()
    for row in rows[1:]:
        size, code, spec, edits = row.split("\t")
        m = int(size)
        e = literal_eval(edits)
        orbit = check(m, code, literal_eval(spec), e)
        assert not seen[m].intersection(orbit)
        seen[m].update(orbit)
        counts[m, len(e)] += 1
    for m in seen:
        print(m, "labelled", len(seen[m]), "one/two", counts[m, 1], counts[m, 2], flush=True)
        if m <= 4:
            # Independent full comparison, no profile formula.
            found = set()
            for s in product(range(m+2), repeat=m*(m-1)//2):
                bad = failures(m, decode(m, s))
                if len(bad) == 10 and len({x for f in bad for x in f}) == m:
                    found.add("".join(map(str, s)))
            assert found == seen[m]
            print(m, "direct comparison OK")
        if "--sat" in sys.argv:
            coverage(m, seen[m])
    print("verified", sum(map(len, seen.values())), "labelled", sum(counts.values()), "classes")


if __name__ == "__main__":
    main()

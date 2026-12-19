"""Generate marked direct-product subalgebras. All labels in a repaired cell are legal.

A fast product witness is sufficient. On failure call the unrestricted SAT
decision procedure. No low-D base classification is regenerated.
"""
from collections import Counter
from functools import lru_cache
from itertools import combinations, product, permutations
from pathlib import Path

if not __debug__:
    raise RuntimeError("Enable assertions")

ROOT = Path(__file__).resolve().parents[1]


def block(m, code):
    t = [[i if i == j else -1 for j in range(m+2)] for i in range(m+2)]
    for x in range(m+2):
        t[x][m] = t[m][x] = x
        t[x][m+1] = t[m+1][x] = m+1
    for (x, y), v in zip(combinations(range(m), 2), code):
        t[x][y] = t[y][x] = int(v)
    return tuple(map(tuple, t))


def errors(t, domain=None):
    if domain is None:
        domain = range(len(t))
    return [(x, y, z) for x, y, z in product(domain, repeat=3)
            if t[t[x][y]][z] != t[x][t[y][z]]]


def unrestricted(t):
    """One variable per unordered cell and possible output; no candidate filters."""
    from pysat.solvers import Solver
    n = len(t)
    dom = range(n)
    bad = errors(t)
    active = {x for f in bad for x in f}
    def val(i, j, k):
        return 1 + n*(n*min(i, j)+max(i, j)) + k
    with Solver(name="cadical195") as solver:
        for i in dom:
            for j in range(i, n):
                labels = [val(i, j, k) for k in dom]
                solver.add_clause(labels)
                for x, y in combinations(labels, 2):
                    solver.add_clause([-x, -y])
                if i == j or i not in active or j not in active:
                    solver.add_clause([val(i, j, t[i][j])])
        # Lazy constraints are universally valid: ij=u, jk=v, uk=w imply iv=w.
        while solver.solve():
            model = set(solver.get_model())
            s = [[next(k for k in dom if val(i, j, k) in model) for j in dom] for i in dom]
            failures = errors(s)
            if not failures:
                return s
            for i, j, k in failures:
                u, v = s[i][j], s[j][k]
                w = s[u][k]
                solver.add_clause([-val(i, j, u), -val(j, k, v), -val(u, k, w), val(i, v, w)])
    return None


def marks(h):
    # Rays of each nonempty support type occur twice, to separate them from singletons.
    for used in range(1, 1 << ((1 << h)-1)):
        tag = [0]*h
        for j in range(1, 1 << h):
            if used & (1 << (j-1)):
                for i in range(h):
                    if j & (1 << i):
                        tag[i] |= 3 << (2*(j-1))
        if all(tag):
            yield tuple(tag)


def close(t, lifted, tags):
    n = len(t)
    points = {(i, 0) for i in range(n)} | set(zip(lifted, tags))
    # The singletons in the zero fibre multiply into themselves or zero.
    rays = 0
    for v in tags:
        rays |= v
    while rays:
        points.add((n-1, rays & -rays))
        rays &= rays-1
    todo = list(points)
    done = []
    while todo:
        x, a = todo.pop()
        for y, b in done:
            key = t[x][y], a & b
            if key not in points:
                points.add(key)
                todo.append(key)
        done.append((x, a))
    fibres = [set() for _ in t]
    for i, a in points:
        fibres[i].add(a)
    return fibres


def materialize(t, fibres):
    pts = [(i, a) for i, f in enumerate(fibres) for a in sorted(f)]
    ids = {p: i for i, p in enumerate(pts)}
    return [[ids[t[x][y], a & b] for y, b in pts] for x, a in pts]


def weight(bad, sizes):
    return sum(sizes[x]*sizes[y]*sizes[z] for x, y, z in bad)


@lru_cache(None)
def targets(m):
    # Generate meet tables directly from partial orders on m points with a bottom.
    # A designated top is added only after the internal meets are determined.
    vs = range(m)
    pairs = list(combinations(vs, 2))
    arr = []
    for ternary in product((-1, 0, 1), repeat=len(pairs)):
        low = [{i} for i in vs]
        for (i, j), z in zip(pairs, ternary):
            if z < 0:
                low[j].add(i)
            if z > 0:
                low[i].add(j)
        if any(not low[j] <= low[i] for i in vs for j in low[i]):
            continue
        if any(low[i] == low[j] for i, j in pairs):
            continue
        lookup = {frozenset(b): i for i, b in enumerate(low)}
        lookup[frozenset()] = m+1
        cells = tuple(lookup.get(frozenset(low[i] & low[j])) for i, j in pairs)
        if None not in cells:
            assert not errors(block(m, cells))
            arr.append(cells)
    return arr


def liftable(m, fibres):
    # Candidate labels in the base, for a product witness only.
    allowed = []
    for x, y in combinations(range(m), 2):
        want = {i & j for i in fibres[x] for j in fibres[y]}
        allowed.append(tuple(z for z, f in enumerate(fibres) if want <= f))
    return choose(m, tuple(allowed))


@lru_cache(None)
def choose(m, allowed):
    return next((s for s in targets(m) if all(x in ok for x, ok in zip(s, allowed))), None)


def factors(m, h):
    # Fix lifted points 0,...,h-1. Use the archived low-D representatives as inputs.
    labels = range(m)
    pairs = list(combinations(labels, 2))
    seen = set()
    for name in ("work/certificates.tsv", "work2/certificates10.tsv"):
        for row in (ROOT / name).read_text().splitlines()[1:]:
            size, code, *_ = row.split("\t")
            if int(size) == m:
                a = block(m, code)
                for p in permutations(labels):
                    q = p+(m, m+1)
                    s = tuple(q.index(a[q[i]][q[j]]) for i, j in pairs)
                    seen.add(s)
    for code in product(range(m+2), repeat=len(pairs)):
        a = block(m, code)
        bad = errors(a, labels)
        if len(bad) < 12 and code not in seen:
            continue
        if {x for f in bad for x in f} != set(labels):
            continue
        if weight(bad, [2 if i < h else 1 for i in labels]) <= 50:
            yield a, bad, code


def test(t, bad, ids, tags, record, key):
    fs = close(t, ids, tags)
    d = weight(bad, list(map(len, fs)))
    if d > 50:
        return
    m = len(t)-2
    cat = "<48" if d < 48 else str(d)
    product_fix = liftable(m, fs)
    if product_fix is not None:
        record[cat, "product"] += 1
        return
    table = materialize(t, fs)
    assert len(errors(table)) == d
    repair = unrestricted(table)
    if repair is None:
        record[cat, "obstruction"] += 1
        key.setdefault((cat, "obstruction"), (ids, tags, len(table), d))
        if d < 48 or d == 50:
            raise AssertionError(("investigate", d, t, ids, tags, table, errors(table)))
    else:
        record[cat, "general"] += 1
        key.setdefault((cat, "general"), (ids, tags, len(table), d))


def main():
    total = Counter()
    for m in (2, 3, 4):
        for h in range(2, min(3, m)+1):
            count, first, n = Counter(), {}, 0
            taglist = list(marks(h))
            for t, bad, code in factors(m, h):
                n += 1
                for tags in taglist:
                    test(t, bad, tuple(range(h)), tags, count, first)
            print("m,h", m, h, "bases", n, "tags", len(taglist), "counts", sorted(count.items()),
                  "first", first, flush=True)
            total.update(count)
    print("distinct-generator total", sorted(total.items()), flush=True)
    # Choose each possible repeated label in the two three-active bases.
    for code in ("004", "024"):
        t = block(3, code)
        bad = errors(t)
        for repeated in range(3):
            ids = (0, 1, 2, repeated)
            count, first = Counter(), {}
            for tags in marks(4):
                if tags[repeated] >= tags[3]:
                    continue
                test(t, bad, ids, tags, count, first)
            print("four", code, ids, sorted(count.items()), "first", first, flush=True)


if __name__ == "__main__":
    main()

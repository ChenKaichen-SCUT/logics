"""Construct a nucleus-preserving repair for D<24 or D=26."""
from itertools import product

if not __debug__:
    raise RuntimeError("Enable assertions")


def bad(a):
    n = len(a)
    return {(i, j, k) for i, j, k in product(range(n), repeat=3)
            if a[a[i][j]][k] != a[i][a[j][k]]}


def meet_completion(a, h, lower, layer, heavy):
    """Return an associative table on lower + layer + {h}. Labels stay global."""
    I = lower | layer | {h}
    sig = {x: frozenset(d for d in lower if a[d][x] == d) for x in I}
    principal = {sig[d]: d for d in lower}
    assert len(heavy) <= 2
    anchor = {}
    for x in sorted(layer):
        if sig[x] not in principal:
            anchor[sig[x]] = x
    edge = None
    if len(heavy) == 2:
        x, y = sorted(heavy)
        v = a[x][y]
        assert v != h
        if v in (x, y):
            if v == y:
                x, y = y, x
            assert sig[x] <= sig[y]
            if sig[x] in principal:
                edge = x, y
            else:
                anchor[sig[x]] = x
    reps = set(anchor.values())
    # Principal lower sets of the new poset. Add all heavy comparisons.
    low = {x: {y for y in lower if a[x][y] == y} for x in I}
    low[h] = set(I)
    for x in layer:
        low[x].add(x)
        low[x].update(r for r in reps if sig[r] <= sig[x])
    if edge:
        x, y = edge
        low[y].add(x)
    for x in sorted(I):
        for y in I:
            if x in low[y]:
                low[y].update(low[x])
    assert all(x in low[x] for x in I)
    idx = {frozenset(v): k for k, v in low.items()}
    assert len(idx) == len(I)
    star = {(x, y): idx[frozenset(low[x] & low[y])] for x, y in product(I, repeat=2)}
    assert all(star[x, y] == a[x][y] for x in lower | {h} for y in I)
    assert all(star[x, y] == a[x][y] for x, y in product(heavy, repeat=2)
               if a[x][y] not in layer-heavy)
    return star


def single_absorption(a, defects, heavy):
    """At D=26 with three heavy points, remove the unique bad absorption."""
    dom = range(len(a))
    (x, y), = [(i, j) for i in dom for j in dom if a[i][a[i][j]] != a[i][j]]
    v = a[x][y]
    w = a[x][v]
    assert v in heavy and a[y][v] == v
    assert all(set(f) == {v, x, y} for f in defects if v in f)
    J = set(a[v])
    assert y not in J and w in J
    assert all(a[i][j] in J for i in J for j in dom)
    assert all(w not in f for f in defects if set(f) <= J)
    b = [row[:] for row in a]
    b[x][y] = b[y][x] = w
    assert all(b[v][b[i][j]] == b[b[v][i]][j] for i, j in product(dom, repeat=2))
    assert len(bad(b)) <= 20
    return b


def repair(table, log=None):
    n = len(table)
    assert all(len(row) == n for row in table)
    assert all(0 <= v < n and v == table[y][x] and (x != y or v == x)
               for x, row in enumerate(table) for y, v in enumerate(row))
    dom = set(range(n+1))
    a = [list(row)+[x] for x, row in enumerate(table)] + [list(range(n+1))]
    defects = bad(a)
    if len(defects) >= 24 and len(defects) != 26:
        raise ValueError("This constructor requires D < 24 or D = 26")
    old_core = dom - {x for f in defects for x in f}
    while defects:
        active = {x for f in defects for x in f}
        core = dom-active
        h = min((c for c in core if any(a[c][x] == x for x in active)),
                key=lambda c: (sum(a[c][d] == d for d in core), c))
        proj = a[h]
        I = set(proj)
        F, L = I & active, (I & core)-{h}
        H = F & {proj[x] for x in dom-I}
        if len(H) == 3:
            assert len(defects) == 26
            b = single_absorption(a, defects, H)
        else:
            star = meet_completion(a, h, L, F, H)
            b = [[star[proj[i], proj[j]] if a[i][j] in I else a[i][j]
                  for j in range(n+1)] for i in range(n+1)]
            assert all(proj[b[i][j]] == star[proj[i], proj[j]] for i, j in product(dom, repeat=2))
        assert all(a[c] == b[c] for c in core)
        new = bad(b)
        assert new < defects
        if log is not None:
            log.append((len(defects), len(F), len(H), len(new)))
        a, defects = b, new
    assert all(a[c][:-1] == list(table[c]) for c in old_core-{n})
    assert all(v < n for row in a[:-1] for v in row[:-1])
    return [row[:-1] for row in a[:-1]]

"""Operations on labelled symmetric idempotent tables. No dependency on lab.py."""
from itertools import combinations, permutations, product
from functools import lru_cache


@lru_cache(None)
def cells(n):
    return tuple(combinations(range(n), 2))


def read(n, code):
    if not 1 <= n <= 10 or len(code) != len(cells(n)) or any(
            s not in "0123456789"[:n] for s in code):
        raise ValueError((n, code))
    t = [[x] * n for x in range(n)]
    for (i, j), s in zip(cells(n), code):
        t[i][j] = t[j][i] = int(s)
    return t


def write(t):
    return "".join(str(t[i][j]) for i, j in cells(len(t)))


def rename(t, p):
    n = len(t)
    assert sorted(p) == list(range(n))
    new = [[None] * n for _ in range(n)]
    for x in range(n):
        for y in range(n):
            new[p[x]][p[y]] = p[t[x][y]]
    return write(new)


def classes(n, codes):
    """Verify that the input is closed under relabelling. Return rep, size, |Aut|."""
    unseen = set(codes)
    for code in sorted(unseen):
        if code not in unseen:
            continue
        t = read(n, code)
        images = [rename(t, p) for p in permutations(range(n))]
        orbit = set(images)
        assert min(orbit) == code and orbit <= unseen
        aut = images.count(code)
        assert len(orbit) * aut == len(images)
        unseen -= orbit
        yield code, len(orbit), aut
    assert not unseen


def failures(t):
    for x, y, z in product(range(len(t)), repeat=3):
        if t[t[x][y]][z] != t[x][t[y][z]]:
            yield x, y, z


def profile(t):
    """R contains oriented (x,y) with x(xy) != xy. B stores distinct bad triples."""
    a = range(len(t))
    r = [(x, y) for x, y in permutations(a, 2) if t[x][t[x][y]] != t[x][y]]
    b = {}
    for x, y, z in combinations(a, 3):
        v = t[t[x][y]][z], t[t[x][z]][y], t[t[y][z]][x]
        if len(set(v)) > 1:
            b[x, y, z] = v
    return r, b


def kind(t):
    r, b = profile(t)
    u = sum(len(set(v)) == 3 for v in b.values())
    return len(r), len(b) - u, u


def footprint(t, xyz):
    x, y, z = xyz
    return frozenset(tuple(sorted((i, j))) for i, j in
                     [(x, y), (t[x][y], z), (y, z), (x, t[y][z])] if i != j)


def changed(t, edits):
    s = [list(row) for row in t]
    for i, j, v in edits:
        assert 0 <= i < j < len(t) and 0 <= v < len(t) and s[i][j] != v
        s[i][j] = s[j][i] = v
    return s


def fixes(t, k):
    """All repairs with exactly k different changed pairs. No footprint pruning."""
    n = len(t)
    for positions in combinations(cells(n), k):
        values = [[v for v in range(n) if v != t[i][j]] for i, j in positions]
        for vs in product(*values):
            edits = tuple((i, j, v) for (i, j), v in zip(positions, vs))
            if next(failures(changed(t, edits)), None) is None:
                yield edits


def first_fix(t, limit=2):
    for k in range(limit + 1):
        fix = next(fixes(t, k), None)
        if fix is not None:
            return fix
    return None

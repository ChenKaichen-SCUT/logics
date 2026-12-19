"""Test the trace quotient and the small subtable on amplified examples."""
from itertools import combinations, product
from obstructions import errors, unrestricted
from obstruction24 import small, build

if not __debug__:
    raise RuntimeError("Enable assertions")


def core(a):
    return set(range(len(a)))-{i for f in errors(a) for i in f}


def copies(a, m):
    n = len(a)
    u = [r+[i] for i, r in enumerate(a)]+[list(range(n+1))]
    proj = list(range(n+1))+sorted(core(u))*(m+1)
    return [[i if i == j else u[x][y] for j, y in enumerate(proj)] for i, x in enumerate(proj)]


def generated(a, seeds):
    chosen = set(seeds)
    while True:
        more = {a[i][j] for i, j in combinations(chosen, 2)}-chosen
        if not more:
            order = sorted(chosen)
            return [[order.index(a[i][j]) for j in order] for i in order]
        chosen.update(more)


def compress(a):
    n = len(a)
    t = [r+[i] for i, r in enumerate(a)]+[list(range(n+1))]
    C = core(t)
    S = set(range(n+1))-C
    if not S:
        return [[0]], [[0]]
    down = [frozenset(c for c in C if t[c][x] == c) for x in range(n+1)]
    height = {x: min((c for c in C if t[c][x] == x), key=lambda c: len(down[c])) for x in S}
    tests = {n} | set(height.values())
    distinguish = {down[x] for x in S}
    for x, y in combinations(S, 2):
        if t[x][y] in C:
            tests.add(t[x][y])
        L = down[x] & down[y]
        distinguish.add(L)
        maximal = [c for c in sorted(L) if not any(c != d and c in down[d] for d in L)]
        tests.update(maximal[:2])
    for x, y in combinations(sorted(distinguish, key=sorted), 2):
        if not tests & (x ^ y):
            tests.add(min(x ^ y))
    sub = generated(t, S | tests)
    for x, y, z in errors(t):
        l, r = t[t[x][y]][z], t[x][t[y][z]]
        if l in C and r in C:
            tests.add(min(down[l] ^ down[r]))
    size = len(S)
    assert len(tests) <= 2*size**2+len(errors(t))
    traces = [d & tests for d in down]
    tag = [x if x in S else traces[x] for x in range(n+1)]
    # Reconstruct from masks, checking all representatives independently.
    def action(M, x):
        active = [v for v in S if height[v] in M and t[height[v]][x] == v]
        if not active:
            return M & traces[x]
        u = max(active, key=lambda v: len(traces[height[v]]))
        assert all(height[v] in traces[height[u]] for v in active)
        return u
    def multiply(i, j):
        if i in S and j in S:
            return tag[t[i][j]]
        if i in S:
            return action(tag[j], i)
        if j in S:
            return action(tag[i], j)
        return tag[i] & tag[j]
    indices = list(dict.fromkeys(tag))
    table = [[None]*len(indices) for _ in indices]
    ids = [indices.index(v) for v in tag]
    for i, j in product(range(n+1), repeat=2):
        assert multiply(i, j) == tag[t[i][j]]
        table[ids[i]][ids[j]] = ids[t[i][j]]
    quotient = generated(table, {ids[i] for i in S | tests})
    return sub, quotient


if __name__ == "__main__":
    for labels, table in (small(), small(True), build(), build(True)):
        amplified = copies(table, 2)
        sub, q = compress(amplified)
        d = len(errors(table))
        assert all(len(errors(a)) == d for a in [amplified, sub, q])
        assert all((unrestricted(a) is None) == (d == 24) for a in [sub, q])
        print("base", len(table), "expanded", len(amplified), "sub", len(sub),
              "trace", len(q), "D", d, "obstruction", d == 24)

"""Construct a repair for D=10. Also test the lifts on explicitly built extensions."""
from ast import literal_eval
from itertools import combinations, permutations, product
from pathlib import Path

if not __debug__:
    raise RuntimeError("Enable assertions")

ROOT = Path(__file__).resolve().parents[1]


def library():
    out = {}
    for line in (ROOT/"work/certificates.tsv").read_text(encoding="ascii").splitlines()[1:]:
        m, code, d, _, edits, ws = line.split("\t")
        if d in ("4", "6"):
            out[int(m), code] = [(*e, w) for e, w in zip(literal_eval(edits), literal_eval(ws))]
    for line in (ROOT/"work2/certificates10.tsv").read_text(encoding="ascii").splitlines()[1:]:
        m, code, _, edits = line.split("\t")
        out[int(m), code] = literal_eval(edits)
    return out


def errors(a, domain):
    return [(x, y, z) for x, y, z in product(domain, repeat=3)
            if a[a[x][y]][z] != a[x][a[y][z]]]


def plan(a, domain, cert, trace):
    bad = errors(a, domain)
    active = {x for f in bad for x in f}
    core = set(domain) - active
    for c in sorted(core):
        p = a[c]
        if any(p[x] in active and p[x] != x for x in active):
            image = sorted({p[x] for x in domain})
            trace.append(("merged", c, image))
            assert len(errors(a, image)) == 6
            (r, s, v), = plan(a, image, cert, trace)
            return [(i, j, v) for i, j in combinations(domain, 2) if {p[i], p[j]} == {r, s}]
    layers = {}
    for x in sorted(active):
        fix = [c for c in core if a[c][x] == x]
        h, = [c for c in fix if all(a[c][d] == c for d in fix)]
        layers.setdefault(h, []).append(x)
    result = []
    for h, layer in layers.items():
        m = len(layer)
        for order in permutations(layer):
            ids = {x: i for i, x in enumerate(order+(h,))}
            code = "".join(str(ids.get(a[x][y], m+1)) for x, y in combinations(order, 2))
            if (m, code) in cert:
                break
        else:
            raise AssertionError(("missing class", layer))
        trace.append(("layer", h, order, code))
        for x, y, v, w in cert[m, code]:
            i, j = sorted((order[x], order[y]))
            if w is None:
                value = order[v]
            else:
                r, s = (order[z] for z in w)
                value = a[a[i][j]][a[r][s]]
            assert all(a[d][value] == a[d][a[i][j]] for d in core
                       if d != h and a[d][h] == d)
            result.append((i, j, value))
    return result


def repair(table, trace=None):
    n = len(table)
    assert all(len(row) == n for row in table)
    assert all(0 <= v < n and v == table[j][i] and (i != j or v == i)
               for i, row in enumerate(table) for j, v in enumerate(row))
    failures = errors(table, range(n))
    if len(failures) != 10:
        raise ValueError("Expected D=10")
    active = {i for f in failures for i in f}
    a = [list(row)+[i] for i, row in enumerate(table)] + [list(range(n+1))]
    edits = plan(a, list(range(n+1)), library(), [] if trace is None else trace)
    assert 1 <= len(edits) <= 2
    b = [list(row) for row in table]
    for i, j, v in edits:
        assert {i, j} <= active and i < j and 0 <= v < n and b[i][j] == table[i][j] != v
        b[i][j] = b[j][i] = v
    assert not errors(b, range(n))
    return edits


def extension(m, code):
    # Realize all admissible Boolean assignments simultaneously by intersections.
    pairs = dict(zip(combinations(range(m), 2), map(int, code)))
    chars = []
    for bits in product((0, 1), repeat=m):
        b = bits+(1,)
        if all(k == m+1 or b[i]*b[j] == b[k] for (i, j), k in pairs.items()):
            chars.append(b)
    sets = [frozenset(j for j, b in enumerate(chars) if b[i]) for i in range(m+1)]
    lower = {frozenset()} | {frozenset({j}) for j in range(len(chars))}
    lower.update(sets[i] & sets[j] for (i, j), k in pairs.items() if k == m+1)
    while True:
        more = {s & t for s in lower for t in sets+list(lower)} - lower
        if not more:
            break
        lower.update(more)
    sets.extend(sorted(lower, key=lambda s: tuple(sorted(s))))
    index = {sets[i]: i for i in range(m+1, len(sets))}
    def mul(i, j):
        if max(i, j) > m:
            return index[sets[i] & sets[j]]
        if i == j or m in (i, j):
            return min(i, j)
        v = pairs[tuple(sorted((i, j)))]
        return v if v <= m else index[sets[i] & sets[j]]
    return [[mul(i, j) for i in range(len(sets))] for j in range(len(sets))]


def test():
    from check_sum import example
    sizes = []
    for m, code in library():
        if m == 3 and code in ("011", "040"):
            a = extension(m, code)
            x, y = next((i, j) for i, j in permutations(range(m), 2)
                        if a[i][a[i][j]] != a[i][j])
            u = a[x][y]
            b = [row+[row[u]] for row in a]+[a[u]+[len(a)]]
            log = []
            edits = repair(b, log)
            assert log[0][0] == "merged"
            print("merged", code, "duplicate", u, "edits", edits)
        elif m > 3 or code in ("010", "023", "034"):
            a = extension(m, code)
            repair(a)
            sizes.append(len(a))
    print("extensions", len(sizes), "orders", min(sizes), "to", max(sizes))
    a, _ = example(10)
    log = []
    edits = repair(a, log)
    assert len(log) == 2 and len(edits) == 2
    print("sum", log, "edits", edits)


if __name__ == "__main__":
    test()

"""Finite lemma on m active labels, plus a formal unit m and zero m+1.

For m<=4 use the whole product space. For m>=5 fix the possible supports
by a permutation, then test each partial assignment against the prescribed
equalities. No dependency on lab.py.
"""
from collections import Counter
from itertools import combinations, permutations, product
from pathlib import Path
from tables import cells, read, failures, profile, kind, changed


def expand(m, code):
    t = read(m, "0"*len(cells(m)))
    zero = m+1
    for (i, j), v in zip(cells(m), code):
        t[i][j] = t[j][i] = int(v)
    for i in range(m):
        t[i].extend([i, zero])
    t.append(list(range(m+2)))
    t.append([zero]*(m+2))
    return t


def raw(m):
    for v in product(range(m+2), repeat=len(cells(m))):
        t = expand(m, v)
        r, b = profile(t)
        h = len(r) + sum(len(set(p)) for p in b.values())
        if h <= 4 and {x for f in list(b) + r for x in f} == set(range(m)):
            yield t


def prescribed(m, double, bad):
    """double = pairs failing absorption both ways, bad = distinct triples of type T.
    All other repeated or distinct triples must be good. Unknown absorbs lookups.
    """
    unk = m+2
    t = expand(m, [unk]*len(cells(m)))
    for row in t:
        row.append(unk)
    t.append([unk]*(m+3))
    # Start with positions inside either prescribed triple.
    order = list(double)
    for f in bad:
        order.extend(p for p in combinations(f, 2) if p not in order)
    order.extend(p for p in cells(m) if p not in order)
    triples = list(combinations(range(m), 3))
    good = [p for p in triples if p not in bad]
    def compatible(depth):
        for k in range(depth):
            i, j = order[k]
            v = t[i][j]
            vi, vj = t[v][i], t[v][j]
            if (i, j) in double:
                if vi == v or vj == v:
                    return False
            elif (vi != unk and vi != v) or (vj != unk and vj != v):
                return False
        for i, j, k in good:
            a = t[t[i][j]][k]
            b = t[t[i][k]][j]
            c = t[t[j][k]][i]
            if a != unk:
                if (b != unk and a != b) or (c != unk and a != c):
                    return False
            elif b != unk and c != unk and b != c:
                return False
        for i, j, k in bad:
            a = t[t[i][j]][k]
            b = t[t[i][k]][j]
            c = t[t[j][k]][i]
            if unk not in (a, b, c) and len({a, b, c}) != 2:
                return False
        return True
    def visit(depth):
        if depth == len(order):
            yield [row[:-1] for row in t[:-1]]
            return
        i, j = order[depth]
        for v in range(m+2):
            t[i][j] = t[j][i] = v
            if compatible(depth+1):
                yield from visit(depth+1)
        t[i][j] = t[j][i] = unk
    yield from visit(0)


def datasets():
    for m in (2, 3, 4):
        yield m, "all", raw(m)
    yield 5, "R2T", prescribed(5, [(0, 1)], [(2, 3, 4)])
    yield 5, "TT1", prescribed(5, [], [(0, 1, 2), (0, 3, 4)])
    yield 6, "TT0", prescribed(6, [], [(0, 1, 2), (3, 4, 5)])


def canonical(t):
    m = len(t)-2
    # p maps new labels to old, q is its inverse
    def codes():
        for p in permutations(range(m)):
            q = [p.index(i) for i in range(m)] + [m, m+1]
            yield tuple(q[t[p[i]][p[j]]] for i, j in cells(m))
    return "".join(map(str, min(codes())))


def options(t):
    """Possible replacement values certified using 0/1 meet characters."""
    m = len(t)-2
    zero = m+1
    sig = [0]*(m+1)
    for k, bits in enumerate(product((0, 1), repeat=m)):
        b = bits + (1,)
        if all(t[i][j] == zero or b[t[i][j]] == b[i]*b[j] for i, j in cells(m)):
            for i, u in enumerate(b):
                sig[i] |= u << k
    lower = [(i, j) for i, j in cells(m) if t[i][j] == zero]
    opts = {}
    for i, j in cells(m):
        want = sig[i] & sig[j]
        # The unit may be formal. Never introduce it as a replacement.
        vals = {v: None for v in range(m) if sig[v] == want and v != t[i][j]}
        if t[i][j] != zero:
            for a, b in lower:
                if want & sig[a] & sig[b] == want:
                    vals[zero] = (a, b)
                    break
        opts[i, j] = vals
    return opts


def repairs(t, limit):
    opts = options(t)
    for k in range(1, limit+1):
        for ps in combinations(opts, k):
            for vs in product(*(opts[p] for p in ps)):
                e = [(i, j, v) for (i, j), v in zip(ps, vs)]
                if next(failures(changed(t, e)), None) is None:
                    yield e, [opts[i, j][v] for i, j, v in e]


def main():
    rows = ["m\tcode\tD\tR,T,U\tedits\tlower_witness"]
    for m, shape, tables in datasets():
        counts = Counter(canonical(t) for t in tables)
        print("m", m, shape, "labelled in search", sum(counts.values()), "classes", len(counts))
        summary = Counter()
        for code in sorted(counts):
            t = expand(m, code)
            d = len(list(failures(t)))
            result = next(repairs(t, d//4), None)
            if result is None:
                print("UNRESOLVED", m, code, profile(t), options(t))
                continue
            edits, witness = result
            summary[d, kind(t), len(edits)] += 1
            rows.append("\t".join(map(str, (m, code, d, kind(t), edits, witness))))
        print("(D,(R,T,U),certified edits) classes", dict(sorted(summary.items())))
        assert sum(summary.values()) == len(counts)
    print("certificates:", len(rows)-1)
    Path(__file__).with_name("certificates.tsv").write_text("\n".join(rows)+"\n", encoding="ascii")


if __name__ == "__main__":
    main()

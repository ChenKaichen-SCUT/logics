"""Classify exactly D=10, all m labels active, plus unit m and zero m+1.

Use direct enumeration through m=4, then prescribed supports. No work/ imports.
"""
from collections import Counter
from itertools import combinations, permutations, product
from pathlib import Path

if not __debug__:
    raise RuntimeError("Enable assertions")

OUT = Path(__file__).with_name("certificates10.tsv")


def table(m, data):
    # Last row and column propagate unknown terms during the recursion.
    unit, zero, undef = m, m+1, m+2
    a = [[undef]*(m+3) for _ in range(m+3)]
    for i in range(m+2):
        a[i][i] = i
        a[i][unit] = a[unit][i] = i
        a[i][zero] = a[zero][i] = zero
    for (i, j), v in zip(combinations(range(m), 2), data):
        a[i][j] = a[j][i] = int(v)
    return a


def results(a, i, j, k):
    return a[a[i][j]][k], a[a[i][k]][j], a[a[j][k]][i]


def profile(a):
    labels = range(len(a)-3)
    rep = [(i, j) for i, j in permutations(labels, 2) if a[i][a[i][j]] != a[i][j]]
    dif = [[], []]
    for f in combinations(labels, 3):
        n = len(set(results(a, *f)))
        if n > 1:
            dif[n-2].append(f)
    return tuple(map(len, [rep]+dif)), {i for f in rep+dif[0]+dif[1] for i in f}


def direct(m):
    for vals in product(range(m+2), repeat=m*(m-1)//2):
        a = table(m, vals)
        (r, t, u), active = profile(a)
        if r+2*t+3*u == 5 and len(active) == m:
            yield a


def patterns(m):
    # (name, directed failures, [(triple, number of values)], support multiplier)
    left = (0, 1, 2)
    if m == 5:
        double = [(3, 4), (4, 3)]
        yield "RT+RR", double+[(0, 1)], [(left, 2)], 10*6
        yield "U+RR", double, [(left, 3)], 10
    right = (0, 3, 4) if m == 5 else (3, 4, 5)
    ways = 15 if m == 5 else 10
    yield "TU", [], [(left, 2), (right, 3)], ways*2
    # For m=5 the common point may be source, target or absent in the R arrow.
    for i, j in ([(0, 1), (1, 0), (1, 2)] if m == 5 else [(0, 1)]):
        yield f"RTT-{i}{j}", [(i, j)], [(left, 2), (right, 2)], ways*(4 if m == 5 else 12)


def prescribed(m, rep, triples):
    a = table(m, [])
    unk = m+2
    bad = dict(triples)
    good = [f for f in combinations(range(m), 3) if f not in bad]
    order = list(dict.fromkeys([tuple(sorted(p)) for p in rep] +
                               [p for f in bad for p in combinations(f, 2)] +
                               list(combinations(range(m), 2))))
    tests = [(i, j, (i, j) in rep, (j, i) in rep) for i, j in order]

    def valid(depth):
        for i, j, ri, rj in tests[:depth]:
            v = a[i][j]
            x, y = a[i][v], a[j][v]
            if (x != unk and (x != v) != ri) or (y != unk and (y != v) != rj):
                return False
        for i, j, k in good:
            x, y, z = a[a[i][j]][k], a[a[i][k]][j], a[a[j][k]][i]
            if x != unk:
                if y != unk and y != x or z != unk and z != x:
                    return False
            elif y != unk and z != unk and y != z:
                return False
        for f, needed in triples:
            values = results(a, *f)
            if unk not in values and len(set(values)) != needed:
                return False
        return True

    def visit(depth):
        if depth == len(order):
            yield [row[:] for row in a]
            return
        i, j = order[depth]
        for v in range(m+2):
            a[i][j] = a[j][i] = v
            if valid(depth+1):
                yield from visit(depth+1)
        a[i][j] = a[j][i] = unk
    yield from visit(0)


def canonical(a):
    m = len(a)-3
    def names():
        for p in permutations(range(m)):
            back = [p.index(i) for i in range(m)] + [m, m+1]
            yield tuple(back[a[i][j]] for i, j in combinations(p, 2))
    return "".join(map(str, min(names())))


def repairs(a):
    m = len(a)-3
    pairs = list(combinations(range(m), 2))
    zeros = [(i, j) for i, j in pairs if a[i][j] == m+1]
    bits = [bs+(1,) for bs in product((0, 1), repeat=m) if all(
        a[i][j] == m+1 or (bs+(1,))[a[i][j]] == bs[i]*bs[j] for i, j in pairs)]
    choices = {}
    for i, j in pairs:
        vals = [(v, None) for v in range(m) if v != a[i][j] and
                all(b[i]*b[j] == b[v] for b in bits)]
        if a[i][j] != m+1:
            for r, s in zeros:
                if all(b[i]*b[j] <= b[r]*b[s] for b in bits):
                    vals.append((m+1, (r, s)))
                    break
        if vals:
            choices[i, j] = vals
    for cost in (1, 2):
        for ps in combinations(choices, cost):
            for vs in product(*(choices[p] for p in ps)):
                b = [row[:] for row in a]
                for (i, j), (v, _) in zip(ps, vs):
                    b[i][j] = b[j][i] = v
                if not profile(b)[1]:
                    return [(i, j, v, w) for (i, j), (v, w) in zip(ps, vs)]
    return None


def main():
    rows = ["m\tcode\tR,T,U\tedits_with_witness"]
    missing = []
    for m in range(2, 7):
        datasets = [("direct", 1, direct(m))] if m <= 4 else [
            (name, mult, prescribed(m, rep, bad)) for name, rep, bad, mult in patterns(m)]
        seen, total = set(), 0
        for name, mult, tables in datasets:
            counts = Counter(canonical(a) for a in tables)
            assert not seen.intersection(counts)
            seen.update(counts)
            n = sum(counts.values())
            print(m, name, "found", n, "multiplier", mult, "classes", len(counts), flush=True)
            total += n*mult
        summary = Counter()
        for s in sorted(seen):
            a = table(m, s)
            spec, active = profile(a)
            assert len(active) == m and sum(v*w for v, w in zip(spec, (1, 2, 3))) == 5
            e = repairs(a)
            if not e:
                missing.append((m, s, spec))
                continue
            summary[spec, len(e)] += 1
            rows.append(f"{m}\t{s}\t{spec}\t{e}")
        print(m, "labelled", total, "classes", len(seen), "costs", dict(sorted(summary.items())))
    if missing:
        raise AssertionError(("certificate gaps", missing))
    OUT.write_text("\n".join(rows)+"\n", encoding="ascii")
    print("D=10 certified classes", len(rows)-1)


if __name__ == "__main__":
    main()

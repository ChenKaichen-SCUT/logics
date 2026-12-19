"""Try to falsify the structural claims and the real-table repair procedure."""
from collections import Counter
from itertools import combinations, product
from pathlib import Path
from tables import cells, read, write, changed, fixes, kind, footprint
from construct import repair, certificates

HERE = Path(__file__).resolve().parent


def bad(t):
    return [(i, j, k) for i, j, k in product(range(len(t)), repeat=3)
            if t[k][t[j][i]] != t[t[k][j]][i]]


def probe(t):
    fs = bad(t)
    r, s, u = kind(t)
    assert len(fs) == 2*r + 4*s + 6*u and len(fs) != 2
    a = set(range(len(t)))
    active = {x for f in fs for x in f}
    centre = a-active
    assert len(active) <= 3*(s+u) + 2*(r//2) <= 6
    lifts = []
    for c in sorted(centre):
        p = t[c]
        assert all(p[z] in centre for z in centre)
        assert all(p[t[i][j]] == t[p[i]][p[j]] == t[p[i]][j] for i, j in product(a, a))
        for x in sorted(active):
            if p[x] in active and p[x] != x:
                sub = [f for f in fs if all(v in p for v in f)]
                assert (r, s, u) == (0, 2, 0) and len(sub) == 4
                assert sorted((p[i], p[j], p[k]) for i, j, k in fs) == sorted(sub*2)
                lifts.append((c, x, p[x]))
    if not lifts:
        upper = {x: {e for e in centre if t[e][x] == x} for x in active}
        assert all(upper[x] == upper[y] == upper[z] for x, y, z in fs)
    trace = []
    edits = repair(t, trace)
    assert len(edits) <= len(fs)//4
    fixed = changed(t, edits)
    assert not bad(fixed) and all(i in active and j in active for i, j, v in edits)
    assert sum(t[i][j] != fixed[i][j] for i, j in cells(len(t))) == len(edits)
    return lifts, trace, edits


def save_example(title, n, code):
    t = read(n, code)
    fs = bad(t)
    lifts, trace, edits = probe(t)
    out = [title, f"n={n} code={code} D={len(fs)} (R,T,U)={kind(t)}"]
    out += [" ".join(map(str, row)) for row in t]
    for x, y, z in fs:
        f = x, y, z
        out.append(f"{f}  {t[t[x][y]][z]} != {t[x][t[y][z]]}  {sorted(footprint(t, f))}")
    disjoint = next(((a, b) for a, b in combinations(fs, 2)
                     if footprint(t, a).isdisjoint(footprint(t, b))), None)
    out.extend([f"disjoint example = {disjoint}", f"all one-edit fixes = {list(fixes(t,1))}",
                f"nontrivial fibres (c,x,cx) = {lifts}", f"proof trace = {trace}",
                f"certified edits = {edits} -> {write(changed(t, edits))}, D=0"])
    return "\n".join(out)


def census_stress():
    first = {}
    for n in range(2, 7):
        rows = (HERE/f"classes{n}.tsv").read_text(encoding="ascii").splitlines()[1:]
        count, weighted, branches = Counter(), Counter(), Counter()
        for row in rows:
            d, code, size, _, _, minimum, *_ = row.split("\t")
            t = read(n, code)
            d = int(d)
            assert len(bad(t)) == d
            try:
                lifts, trace, edits = probe(t)
            except Exception:
                print("FAILED", n, code, bad(t))
                raise
            dist = 0 if not d else 1 if next(fixes(t, 1), None) else 2
            assert dist == int(minimum) <= len(edits)
            count[d, dist] += 1
            weighted[d, dist] += int(size)
            if lifts:
                branches["projection"] += 1
                first.setdefault("nontrivial projection onto an active point", (n, code))
            elif len(trace) > 1:
                branches["multiple layers"] += 1
            if d == 8 and dist == 2:
                first.setdefault("D=8, one edit is insufficient", (n, code))
                if kind(t)[0] == 0:
                    first.setdefault("D=8, R=0, one edit is insufficient", (n, code))
                if kind(t)[0] == 4:
                    first.setdefault("D=8, all failures have a repeated input", (n, code))
        print("order", n, "classes", len(rows), "branches", dict(branches))
        print("  (D,distance) classes", dict(sorted(count.items())))
        print("  (D,distance) labelled", dict(sorted(weighted.items())))
    examples = [save_example(title, n, code) for title, (n, code) in first.items()]
    (HERE/"counterexamples.txt").write_text("\n\n".join(examples)+"\n", encoding="ascii")
    print("smallest examples by order:", first)


def extension(m, code):
    """Realize every allowed character at once, as a singleton central subset.

    Lower central elements are distinct bit sets with meet = intersection.
    Active i acts on them by intersection with the support of its character bit.
    This tests lifts where different products collapsed to zero have unequal values.
    """
    mult = dict(zip(cells(m), map(int, code)))
    chars = [v+(1,) for v in product((0, 1), repeat=m)]
    chars = [v for v in chars if all(k == m+1 or v[k] == v[i]*v[j]
                                     for (i, j), k in mult.items())]
    sig = [sum(v[i] << b for b, v in enumerate(chars)) for i in range(m+1)]
    ideals = {0, *(1 << b for b in range(len(chars)))}
    for i in range(m):
        ideals |= {w & sig[i] for w in ideals | {sig[m]}}
    ids = {w: i for i, w in enumerate(sorted(ideals), start=m+1)}
    sig.extend(sorted(ideals))
    t = [[i]*len(sig) for i in range(len(sig))]
    for i, j in cells(len(sig)):
        if j == m:
            v = i
        elif j < m and mult[i, j] != m+1:
            v = mult[i, j]
        else:
            v = ids[sig[i] & sig[j]]
        t[i][j] = t[j][i] = v
    return t


def stress_extensions():
    sizes, copies = [], Counter()
    for (m, code), (d, _, _) in certificates().items():
        t = extension(m, code)
        assert len(bad(t)) == d
        probe(t)
        sizes.append(len(t))
        if d == 4 and m == 3:
            for u in range(m):
                # Adjoin x outside the old unit's image, with x*y = u*y for old y.
                ext = [row+[row[u]] for row in t] + [t[u]+[len(t)]]
                assert len(bad(ext)) == 8
                lifts, trace, edits = probe(ext)
                assert lifts and trace[0][0] == "projection"
                copies[len(edits)] += 1
    print("character extensions checked", len(sizes), "orders", min(sizes), "..", max(sizes))
    print("duplicated-point extensions by constructed cost", dict(copies))


if __name__ == "__main__":
    census_stress()
    stress_extensions()

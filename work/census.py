"""Direct enumeration in batches. Run from any directory, Python 3.9+ and NumPy."""
from collections import Counter, defaultdict
from itertools import product, combinations
from pathlib import Path
from math import factorial
from tables import (cells, read, classes, failures, kind, profile, footprint, fixes,
                    first_fix, changed, write)

HERE = Path(__file__).resolve().parent


def scalar(n):
    out = {}
    for values in product(range(n), repeat=len(cells(n))):
        code = "".join(map(str, values))
        out[code] = len(list(failures(read(n, code))))
    return out


def batch(n):
    """Each column is a table. Compute D on *every* table, with no cutoff."""
    import numpy as np
    m = len(cells(n))
    step = 50000
    hist = Counter()
    small = {}
    for lo in range(0, n**m, step):
        size = min(step, n**m - lo)
        idx = np.arange(size)
        q = lo + idx
        a = np.empty((n, n, size), dtype=np.uint8)
        for i in range(n):
            a[i, i] = i
        for i, j in reversed(cells(n)):
            q, v = np.divmod(q, n)
            a[i, j] = a[j, i] = v
        half = np.zeros(size, dtype=np.int32)
        for i, j in cells(n):
            v = a[i, j]
            half += a[i, v, idx] != v
            half += a[j, v, idx] != v
        for i, j, k in combinations(range(n), 3):
            x = a[k, a[i, j], idx]
            y = a[j, a[i, k], idx]
            z = a[i, a[j, k], idx]
            half += x != y
            half += x != z
            half += y != z
        hist.update({2*d: int(c) for d, c in enumerate(np.bincount(half)) if c})
        for j in np.flatnonzero(half <= 4):
            code = write(a[:, :, j])
            small[code] = int(half[j]) * 2
    return hist, small


def classify_file():
    stored = (HERE.parent / "tables5.txt").read_text(encoding="utf-8").splitlines()
    assert len(stored) == len(set(stored)) == 120
    print("tables5.txt (rep size aut):", list(classes(5, stored)))
    # The four leaves may be permuted arbitrarily, the zero is fixed.
    star = {"".join(str(z) for _ in cells(5)) for z in range(5)}
    test = list(classes(5, star))
    assert test == [("0000000000", 5, factorial(4))]
    print("symmetry control:", test)
    t = read(5, "0000001234")
    for f in failures(t):
        print(f, sorted(footprint(t, f)))
    assert footprint(t, (1, 3, 4)).isdisjoint(footprint(t, (2, 2, 4)))
    assert not list(fixes(t, 1))
    print("two edits:", [(e, write(changed(t, e))) for e in fixes(t, 2)])
    return stored


def census(n, stored):
    direct = scalar(n) if n <= 4 else None
    hist, small = batch(n)
    assert sum(hist.values()) == n**len(cells(n))
    if direct is not None:
        assert hist == Counter(direct.values())
        assert small == {s: d for s, d in direct.items() if d <= 8}
        print("scalar comparison OK", n, len(direct))
    print("n", n, "all", sum(hist.values()), "D<=8", len(small))
    print("D histogram (labelled)", dict(sorted(hist.items())))
    by_d = defaultdict(list)
    for code, d in small.items():
        assert len(list(failures(read(n, code)))) == d
        by_d[d].append(code)
    costs = Counter()
    profiles = Counter()
    hard = []
    rows = ["D\tcode\tsize\taut\tR,T,U\tminimum\tfirst_repair\tR_pairs\tbad_distinct"]
    print("D labelled classes dist0 dist1 dist2")
    for d in range(0, 9, 2):
        reps = list(classes(n, by_d[d]))
        for code, size, aut in reps:
            t = read(n, code)
            fix = first_fix(t)
            assert fix is not None, code
            r, b = profile(t)
            costs[d, len(fix)] += size
            profiles[d, kind(t), len(fix)] += size
            rows.append("\t".join(map(str, (d, code, size, aut, kind(t), len(fix), fix, r, b))))
        assert sum(costs[d, i] for i in range(3)) == len(by_d[d])
        print(d, len(by_d[d]), len(reps), *(costs[d, i] for i in range(3)))
        if d > 0:
            # Cross-check all labelled tables by looking up neighbours in the D=0 set.
            zero = set(by_d[0])
            far = [s for s in by_d[d] if not any(
                s[:j] + str(v) + s[j+1:] in zero
                for j in range(len(s)) for v in range(n))]
            assert len(far) == costs[d, 2]
            if d == 8:
                hard = sorted(far)
    print("(D,(R,T,U),dist) labelled", dict(sorted(profiles.items())))
    if n == 5:
        assert hard == stored
        print("tables5.txt exact match:", len(hard))
    (HERE / f"classes{n}.tsv").write_text("\n".join(rows) + "\n", encoding="utf-8")
    (HERE / f"small{n}.txt").write_text("".join(f"{s} {d}\n" for s, d in sorted(small.items())),
                                       encoding="ascii")


if __name__ == "__main__":
    data = classify_file()
    for order in range(2, 6):
        census(order, data)

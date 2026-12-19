"""Stress the descent with an independent check of the final identities and rows."""
from collections import Counter
from itertools import product
from descent import repair, meet_completion
from obstructions import factors, marks, close, weight, materialize, block

if not __debug__:
    raise RuntimeError("Enable assertions")


def check(a):
    dom = range(len(a))
    core = {c for c in dom if all(a[c][a[i][j]] == a[a[c][i]][j] for i, j in product(dom, repeat=2))}
    log = []
    b = repair(a, log)
    assert all(list(a[c]) == b[c] for c in core)
    assert all(b[i][i] == i and b[i][j] == b[j][i] for i, j in product(dom, repeat=2))
    assert all(b[b[i][k]][j] == b[b[j][k]][i] for i, j, k in product(dom, repeat=3))
    return log


def products():
    by_d = Counter()
    for m, h in [(3, 2), (4, 2)]:
        for a, bad, code in factors(m, h):
            for tags in marks(h):
                fibres = close(a, range(h), tags)
                d = weight(bad, list(map(len, fibres)))
                if d >= 24:
                    continue
                log = check(materialize(a, fibres))
                assert log[0][0] == d
                by_d[d] += 1
    print("marked records D<24", sorted(by_d.items()), flush=True)


def abstract_layers():
    # A three-atom lower layer and light points at every nonempty signature.
    n = 15
    lower, F, H = set(range(4)), set(range(4, 14)), {4, 5}
    h = 14
    tested = 0
    for sets in product(range(1, 8), repeat=3):
        sig = [0, 1, 2, 4]+list(sets)+list(range(1, 8))+[7]
        names = {i: i+6 for i in range(1, 8)}
        names[0] = 0
        for v in sorted(F | lower):
            if sig[v] != sig[4] & sig[5]:
                continue
            a = [[i if i == j else names[sig[i] & sig[j]] for i in range(n)] for j in range(n)]
            for i in range(n):
                a[i][h] = a[h][i] = i
            for c in lower:
                for i in range(h):
                    a[c][i] = a[i][c] = c if sig[c] & sig[i] else 0
            a[4][5] = a[5][4] = v
            star = meet_completion(a, h, lower, F, H)
            assert all(star[star[i, j], k] == star[i, star[j, k]]
                       for i, j, k in product(range(n), repeat=3))
            tested += 1
    print("synthetic local completions", tested)


if __name__ == "__main__":
    products()
    abstract_layers()
    # Deliberately combine several defects so more than one layer must be fixed.
    a = block(3, "010")
    n = len(a)
    b = [[a[i % n][j % n]+n*(i//n) if i//n == j//n else min(i, j)
          for i in range(2*n)] for j in range(2*n)]
    print("sum steps (D, layer size, heavy, remaining D)", check(b))

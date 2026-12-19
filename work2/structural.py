"""Unbounded-budget repair of a block with a unit and a zero by Boolean signatures."""
from itertools import combinations, product
from pathlib import Path
from random import Random

if not __debug__:
    raise RuntimeError("Enable assertions")


def structural(m, code):
    pairs = list(combinations(range(m), 2))
    cell = dict(zip(pairs, map(int, code)))
    zeros = [p for p in pairs if cell[p] == m+1]
    chars = []
    for bits in product((0, 1), repeat=m):
        b = bits+(1,)
        if all(v == m+1 or b[i]*b[j] == b[v] for (i, j), v in cell.items()):
            chars.append(b)
    sig = [{k for k, b in enumerate(chars) if b[i]} for i in range(m)]
    edits = []
    for i, j in pairs:
        h = sig[i] & sig[j]
        witness = next(((r, s) for r, s in zeros if h <= sig[r] & sig[s]), None)
        value = m+1 if witness is not None else sig.index(h)
        if cell[i, j] != value:
            edits.append((i, j, value, witness))
    return edits


def test(m, code):
    # Independent closure/ordered-triple implementation from the D=10 verifier.
    from verify10 import decode, closure, failures
    a = decode(m, code)
    b = a.copy()
    edits = structural(m, code)
    for i, j, v, w in edits:
        forced = closure(a, m, i, j)
        assert b[i, j] == a[i, j] != v
        if w is None:
            assert 0 <= v < m and v in forced and {i, j} <= closure(a, m, v)
        else:
            assert a[w] == v == m+1 and set(w) <= forced
        b[i, j] = b[j, i] = v
    assert not failures(m, b), (m, code, edits)
    return len(edits)


if __name__ == "__main__":
    rows = Path(__file__).with_name("certificates10.tsv").read_text(encoding="ascii").splitlines()
    costs = []
    for row in rows[1:]:
        m, code, *_ = row.split("\t")
        costs.append((test(int(m), code), int(m), code))
    print("D=10 witnesses checked", len(costs), "maximum structural cost and example", max(costs))
    rng = Random(178)
    for m in range(3, 9):
        for _ in range(100):
            test(m, [rng.randrange(m+2) for _ in range(m*(m-1)//2)])
    print("additional reproducible block samples checked", 600)

"""Independent, SAT-free checks of the D=12 and D=24 tables on disk."""
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
if not __debug__:
    raise RuntimeError("Enable assertions")


def read(n):
    rows = (HERE/f"table{n}.tsv").read_text(encoding="ascii").splitlines()
    keys = rows[0].split()[1:]
    assert len(set(keys)) == n and [r.split()[0] for r in rows[1:]] == keys
    a = {(r.split()[0], j): v for r in rows[1:] for j, v in zip(keys, r.split()[1:])}
    assert all(a[i, i] == i and a[i, j] == a[j, i] in keys for i, j in product(keys, repeat=2))
    triples = list(product(keys, repeat=3))
    failures = [(x, y, z, a[a[x, y], z], a[x, a[y, z]]) for x, y, z in triples
                if a[a[x, y], z] != a[x, a[y, z]]]
    saved = (HERE/f"failures{n}.tsv").read_text(encoding="ascii").splitlines()
    assert failures == [tuple(r.split()) for r in saved[1:]]
    assert len(failures) == (24 if n >= 17 else 12)
    core = set(keys)-{i for row in failures for i in row[:3]}
    return a, keys, core, triples


def exclude(a, keys, triples, budget, locked):
    # Any final target must hit a query of the current failure. Once chosen
    # at a vertex of the search tree, a new value is final on that branch.
    stack = [(a, frozenset())]
    visited = 0
    while stack:
        b, fixed = stack.pop()
        visited += 1
        for x, y, z in triples:
            u, v = b[x, y], b[y, z]
            if b[u, z] != b[x, v]:
                break
        else:
            raise AssertionError(("cheaper repair", fixed, b))
        if len(fixed) == budget:
            continue
        pairs = {tuple(sorted(p)) for p in ((x, y), (u, z), (y, z), (x, v))}
        for i, j in sorted(pairs-fixed):
            if i == j or i in locked or j in locked:
                continue
            for w in keys:
                if w != b[i, j]:
                    stack.append((b | {(i, j): w, (j, i): w}, fixed | {(i, j)}))
    return visited


def test(n):
    a, keys, core, triples = read(n)
    if n >= 17:
        # In any preserving repair every kernel threshold is a meet character.
        def candidates(x, y):
            return [v for v in keys if all((a[c, v] == c) == (a[c, x] == a[c, y] == c)
                                          for c in core)]
        for x, y, w in ("UXU", "UYU", "xfx", "ygy", "fgt"):
            assert candidates(x, y) == [w]
        assert "z" in core and [a["z", i] for i in "UXY"] == list("uxy")
        assert a["t", "u"] == "0"
        print(n, "forced meets and projection contradiction OK")
    edits = [("f", "g", "u"), ("f", "t", "0")]
    if n == 13:
        edits.extend([("f", "v", "0"), ("f", "w", "0")])
    tasks = [(set(), edits)]
    if n <= 13:
        tasks.append((core, [(x, y, "0") for x, y in ("xg", "fy", "xy", "uy", "ug")]))
    for locked, changes in tasks:
        b = a.copy()
        for x, y, v in changes:
            assert v in keys and x != y and b[x, y] == a[x, y] != v
            assert not {x, y} & locked
            b[x, y] = b[y, x] = v
        assert all(b[b[x, y], z] == b[x, b[y, z]] for x, y, z in triples)
        visited = exclude(a, keys, triples, len(changes)-1, locked)
        print(n, "kernel" if locked else "ordinary", len(changes), "nodes", visited, flush=True)


if __name__ == "__main__":
    for size in (12, 13, 17, 19):
        test(size)

"""Exclude smaller orders using distances to independently checked semilattices.

Never re-create the old low-D datasets. A subset of valid targets suffices.
Evaluate failure counts only where this distance upper bound exceeds three.
"""
from itertools import combinations, product
from pathlib import Path
import numpy as np

if not __debug__:
    raise RuntimeError("Enable assertions")


def run(n):
    pairs = list(combinations(range(n), 2))
    m = len(pairs)
    size = n**m
    path = Path(__file__).resolve().parents[1]/"work"/f"small{n}.txt"
    targets = [s for s, d in (row.split() for row in path.read_text().splitlines()) if d == "0"]
    dist = np.full((n,)*m, m+1, dtype=np.uint8)
    for code in targets:
        assert len(code) == m
        a = [[i for _ in range(n)] for i in range(n)]
        for (i, j), v in zip(pairs, map(int, code)):
            a[i][j] = a[j][i] = int(v)
        assert all(a[a[i][j]][k] == a[i][a[j][k]] for i, j, k in product(range(n), repeat=3))
        dist[tuple(map(int, code))] = 0
    for axis in range(m):
        np.minimum(dist, dist.min(axis=axis, keepdims=True)+1, out=dist)
    dist = dist.reshape(-1)
    if n <= 4:
        # Compare the distance transform with direct Hamming distances.
        for idx, row in enumerate(product(range(n), repeat=m)):
            assert dist[idx] == min(sum(v != int(s) for v, s in zip(row, t)) for t in targets)
    tested = 0
    best = {}
    for start in range(0, size, 60000):
        indices = np.flatnonzero(dist[start:start+60000] > 3) + start
        if not len(indices):
            continue
        bound = dist[indices]
        tested += len(indices)
        a = np.empty((n, n, len(indices)), dtype=np.uint8)
        for i in range(n):
            a[i, i] = i
        digits = indices
        for i, j in reversed(pairs):
            digits, v = np.divmod(digits, n)
            a[i, j] = a[j, i] = v
        d = np.zeros(len(indices), dtype=np.int16)
        at = np.arange(len(indices))
        for x, z in pairs:
            for y in range(n):
                d += 2*(a[a[x, y], z, at] != a[x, a[y, z], at])
        if np.any(d < 4*bound):
            j = np.flatnonzero(d < 4*bound)[0]
            raise AssertionError(("gap in upper bound", n, int(indices[j]), d[j], bound[j]))
        for v in np.unique(bound):
            best[int(v)] = min(best.get(int(v), n**3), int(d[bound == v].min()))
    print("n", n, "target count", len(targets), "labelled", size, "above 3", tested,
          "min D by distance upper bound", best)


if __name__ == "__main__":
    for order in range(2, 6):
        run(order)

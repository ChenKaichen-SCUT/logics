"""Direct checks of the two factors and ordered sums. Only Python's stdlib."""
from itertools import combinations, product
from math import comb

if not __debug__:
    raise RuntimeError("Enable assertions")


def example(k):
    q, r = divmod(k, 4)
    assert q >= 1 and r in (0, 2)
    codes = ["012"]*q
    if r:
        codes[-1] = "021"
    n = 3*q
    pairs = list(combinations(range(3), 2))
    a = [[min(i, j) for j in range(n)] for i in range(n)]
    edits = []
    for h, code in enumerate(codes):
        start = 3*h
        for (i, j), value in zip(pairs, code):
            x, y = i+start, j+start
            a[x][y] = a[y][x] = start+int(value)
        edits.append((start, start+2, start) if code == "012" else (start, start+1, start+1))
    return a, edits


def errors(a):
    return ((x, y, z) for x, y, z in product(range(len(a)), repeat=3)
            if a[a[x][y]][z] != a[x][a[y][z]])


def apply(a, edits):
    b = [row[:] for row in a]
    for i, j, value in edits:
        assert i < j and value != a[i][j]
        b[i][j] = b[j][i] = value
    return b


def test(k):
    a, changes = example(k)
    n = len(a)
    bad = list(errors(a))
    assert len(bad) == k and all(x//3 == y//3 == z//3 for x, y, z in bad)
    assert len(changes) == k//4 and next(errors(apply(a, changes)), None) is None
    if k <= 6:
        print(k, bad, changes)
    if k in (10, 14):
        # Includes all cross-block locations and all outside values.
        count = 0
        for pairs in combinations(combinations(range(n), 2), k//4-1):
            options = [[v for v in range(n) if v != a[i][j]] for i, j in pairs]
            for values in product(*options):
                edits = [(i, j, v) for (i, j), v in zip(pairs, values)]
                assert next(errors(apply(a, edits)), None) is not None, edits
                count += 1
        assert count == comb(comb(n, 2), k//4-1)*(n-1)**(k//4-1)
        print(k, "excluded edits of size", k//4-1, ":", count)


if __name__ == "__main__":
    for k in range(4, 43, 2):
        test(k)
    print("D and repair checked for 20 sums, k=4,6,...,42")

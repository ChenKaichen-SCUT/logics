"""Refute the counting formula if possible using all 64 bits on actual input cells."""
from itertools import combinations, product
from pathlib import Path

if not __debug__:
    raise RuntimeError("Enable assertions")


def check(size):
    rows = (Path(__file__).parent / f"example{size}.tsv").read_text().splitlines()
    names = rows[0].split()[1:]
    old = {}
    for row in rows[1:]:
        x, *vals = row.split()
        old.update({(x, y): v for y, v in zip(names, vals)})
    minima = {}
    for bits in product((0, 1), repeat=6):
        high = {"a"} | {x for x, bit in zip("lmbBcC", bits) if bit}
        s, v, w = [len(high.intersection(g)) for g in ("alm", "bB", "cC")]
        def lost(i, j):
            return ((i in high) and (j in high)) != (old[i, j] in high)
        active = "almbBcC"
        n = sum(lost(x, y) for x, y in combinations(active, 2))
        formula = 12+s-s*(s-1)//2-s*(v+w)+v*w
        formula += int("b" in high and "B" not in high) + int("c" in high and "C" not in high)
        assert n == formula, (bits, n, formula)
        if s == 3:
            if not {"B", "C"} <= high:
                continue
            high.add("t1")
            assert sum(lost(x, "t1") for x in active) == s+v+w
            n += s+v+w
        assert n >= 9
        minima[s] = min(minima.get(s, n), n)
    print("n", size, "64 active assignments checked, lower counts by s", dict(sorted(minima.items())))


if __name__ == "__main__":
    check(37)
    check(42)

"""Stand-alone data and direct checks for the marked examples, including all failures.

No SAT and no import from the product search. Labels 0,1,2 = a,b,c. 3 is
the base unit, 4 the base zero. The second coordinate is a set of markers.
"""
from itertools import product
from pathlib import Path

if not __debug__:
    raise RuntimeError("Enable assertions")

ROOT = Path(__file__).resolve().parent


def check(name, a1, b, c, a2, common):
    empty = frozenset()
    pts = [(i, empty) for i in range(5)]
    pts += [(0, a1), (1, b), (2, c), (0, a2)]
    pts += [(4, frozenset({j})) for j in sorted(b | c)]
    if len(common) > 1:
        pts.append((4, common))
    assert len(pts) == len(set(pts))

    def mul(x, y):
        i, j = sorted((x[0], y[0]))
        if j == 4 or i == j:
            k = j
        elif j == 3:
            k = i
        else:
            k = 4 if i == 1 else 0
        return pts.index((k, x[1] & y[1]))
    table = [[mul(x, y) for y in pts] for x in pts]
    dom = range(len(pts))
    bad = [(i, j, k) for i, j, k in product(dom, repeat=3)
           if table[table[i][j]][k] != table[i][table[j][k]]]
    assert len(bad) == 48 and {i for f in bad for i in f} == {0, 1, 2, 5, 6, 7, 8}
    lo, hi = (5, 8) if a1 <= c else (8, 5)
    for u, v in [(lo, 7), (hi, 6), (6, 7)]:
        candidate, = [i for i in dom if pts[i][1] == (pts[u][1] & pts[v][1])]
        assert table[u][v] == candidate
        assert table[3][candidate] == (4 if u == 6 else 0)
    with (ROOT / "marked_examples.txt").open("a", encoding="ascii", newline="\n") as out:
        if out.tell():
            print(file=out)
        print(name, "n", len(pts), "D", len(bad), file=out)
        print("labels", [(x, sorted(y)) for x, y in pts], file=out)
        for row in table:
            print(*row, file=out)
        print("failures", bad, file=out)


def main():
    (ROOT / "marked_examples.txt").write_text("", encoding="ascii")
    p, q, t = map(frozenset, ([0, 1], [2, 3], [4]))
    check("note14", q, p | t, q | t, p, t)
    # Bit 0 of support indicates a1, bit 1 b, bit 2 c, bit 3 a2.
    for triple in ({5, 6, 10}, {3, 6, 12}):
        for i, j in product((0, 1), repeat=2):
            supports = triple | ({2} if i else set()) | ({4} if j else set())
            tags = [frozenset(v for s in supports if s & (1 << h)
                              for v in (2*s-2, 2*s-1)) for h in range(4)]
            check(str(sorted(supports)), *tags, tags[1] & tags[2])
    print("14-point example and 8 marked records: closure, all failures and forced products OK")


if __name__ == "__main__":
    main()

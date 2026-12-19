"""D=24 via an active layer with three points having nontrivial fibres."""
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent


def base(i, j):
    if i == j:
        return i
    if "0" in (i, j):
        return "0"
    if "z" in (i, j):
        return i if j == "z" else j
    for atoms, points in (("pq", "xf"), ("rs", "yg"), ("t", "fg")):
        if i in atoms and j in points:
            return i
        if j in atoms and i in points:
            return j
    if i in "pqrst" or j in "pqrst":
        return "0"
    return {"fg": "t", "fx": "x", "gy": "y"}.get("".join(sorted((i, j))), "u")


def build(extra=False):
    points = {i: (i, 0) for i in "0zpqrstuxyfg"}
    points.update(U=("u", 3), X=("x", 7 if extra else 3), Y=("y", 11 if extra else 3),
                  i=("0", 1), j=("0", 2))
    if extra:
        points.update(k=("0", 4), l=("0", 8))
    ids = {v: i for i, v in enumerate(points.values())}
    a = [[ids[base(x, y), s & t] for y, t in points.values()] for x, s in points.values()]
    return list(points), a


def small(copies=False):
    # Base with its unit, or the unit-free table with two additional copies of t.
    names = list("0pqrstuxyfgvw" if copies else "0zpqrstuxyfg")
    def value(x, y):
        if x == y:
            return x
        return base("t" if x in "vw" else x, "t" if y in "vw" else y)
    return names, [[names.index(value(x, y)) for y in names] for x in names]


def save(names, a):
    def write(file, rows):
        with (HERE / file).open("w", encoding="ascii", newline="\n") as out:
            for row in rows:
                print(*row, sep="\t", file=out)
    n = len(a)
    write(f"table{n}.tsv", [["*"]+names]+[[names[i]]+[names[v] for v in row]
                                          for i, row in enumerate(a)])
    rows = []
    for x, y, z in product(range(n), repeat=3):
        p, q = a[a[x][y]][z], a[x][a[y][z]]
        if p != q:
            rows.append([names[k] for k in (x, y, z, p, q)])
    assert len(rows) == (12 if n in (12, 13) else 24)
    write(f"failures{n}.tsv", [["x", "y", "z", "(xy)z", "x(yz)"]]+rows)


if __name__ == "__main__":
    from obstructions import unrestricted, errors
    if not __debug__:
        raise RuntimeError("Enable assertions")
    for extra in (False, True):
        names, a = build(extra)
        save(names, a)
        assert unrestricted(a) is None
        print("n", len(names), "D", len(errors(a)), "kernel-preserving SAT: UNSAT")
    for copies in (False, True):
        names, a = small(copies)
        save(names, a)
        assert unrestricted(a) is not None
        print("n", len(names), "D", len(errors(a)), "kernel-preserving SAT: SAT")

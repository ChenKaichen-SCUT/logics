"""Generate A_r, D=48, delta=r+4 (r>=7), and the smaller 37-point example."""
from itertools import combinations, product
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def make_table(p_count, q_count, t_count, z_count):
    assert min(p_count, q_count, t_count, z_count) >= 1
    X, Y, W = list("alm"), list("bB"), list("cC")
    P, Q, T, Z = [[f"{s}{j}" for j in range(n)]
                  for s, n in zip("pqtz", (p_count, q_count, t_count, z_count))]
    names = ["0"] + X + Y + W + P + Q + T + Z
    a = {(i, j): i if i == j else "0" for i, j in product(names, repeat=2)}

    def set_pair(i, j, k):
        a[i, j] = a[j, i] = k

    for x, y in combinations(X+Y+W, 2):
        if x in X:
            set_pair(x, y, "a")
        elif x in Y and y in Y:
            set_pair(x, y, "b")
        elif x in W:
            set_pair(x, y, "c")
    set_pair("l", "B", "l")
    set_pair("m", "C", "m")
    set_pair("B", "C", T[0])
    for p in P:
        for y in "lB":
            set_pair(p, y, p)
    for q in Q:
        for y in "mC":
            set_pair(q, y, q)
    for group in (T, Z):
        for i, j in combinations(group, 2):
            set_pair(i, j, group[0])
    for t in T:
        for y in "BC":
            set_pair(t, y, T[0])
    for z in Z:
        for group in (X, Y, W):
            for y in group:
                set_pair(z, y, group[0])
    edits = [(i, j, "a") for i in Y for j in W] + [("B", t, "0") for t in T]
    return names, a, edits


def build(r):
    if r < 7:
        raise ValueError("This family uses r >= 7")
    return make_table(r-1, r-1, r, r)


def failures(names, a):
    for i, j, k in product(names, repeat=3):
        x, y = a[a[i, j], k], a[i, a[j, k]]
        if x != y:
            yield i, j, k, x, y


def save(path, rows):
    (ROOT / path).write_text("".join("\t".join(row)+"\n" for row in rows), encoding="ascii")


def test(r, small=False):
    names, a, edits = make_table(8, 8, 9, 4) if small else build(r)
    bad = list(failures(names, a))
    if r == 9:
        file = "example37.tsv" if small else "example42.tsv"
        save(file, [["*"]+names] + [[i]+[a[i, j] for j in names] for i in names])
        save("failures48.tsv", [("x", "y", "z", "(xy)z", "x(yz)")] + bad)
        save("repair48.tsv", [("x", "y", "new")] + edits)
    b = a.copy()
    for i, j, v in edits:
        assert i != j and b[i, j] != v
        b[i, j] = b[j, i] = v
    remaining = list(failures(names, b))
    assert len(bad) == 48 and not remaining and len(edits) == r+4
    print("r", r, "n", len(names), "D", len(bad), "edits", len(edits), "new D", len(remaining))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    for size in (7, 8, 9, 10, 20):
        test(size)
    test(9, small=True)

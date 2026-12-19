"""Adversarial tests at D=26. The checks of the first edit use no descent code."""
from collections import Counter
from itertools import combinations, product
from descent import repair
from obstructions import marks, materialize, close

if not __debug__:
    raise RuntimeError("Enable assertions")


def supports(t):
    # Compare the three possible first pairs. Keep multiplicities of failures.
    domain = range(len(t))
    out = Counter()
    for i, j in combinations(domain, 2):
        v = t[i][j]
        for x, y in ((i, j), (j, i)):
            if t[x][v] != v:
                out[x, x, y] = 2
        for k in range(j+1, len(t)):
            values = {t[v][k], t[t[i][k]][j], t[t[j][k]][i]}
            if len(values) > 1:
                out[i, j, k] = 2*len(values)
    return out


def base(w, meet):
    # v0,v1,v2,a,b,h,0. The three failed sets share a,b.
    t = [[6]*7 for _ in range(7)]
    for i in range(7):
        t[i][i] = i
        t[i][5] = t[5][i] = i
    for i, j, v in [(0, 1, 1), (0, 2, 2), (1, 2, meet), (3, 4, 0), (3, 0, w),
                    (0, 4, 0), (1, 4, 1), (2, 4, 2)]:
        t[i][j] = t[j][i] = v
    return t


def check(t, one_cell=True):
    defects = supports(t)
    assert sum(defects.values()) == 26
    core = set(range(len(t))) - {i for triple in defects for i in triple}
    if one_cell:
        (x, _, y), = [triple for triple in defects if defects[triple] == 2]
        v = t[x][y]
        changed = [row[:] for row in t]
        changed[x][y] = changed[y][x] = t[x][v]
        new = supports(changed)
        assert new < defects and all(v not in f for f in new)
    log = []
    r = repair(t, log)
    assert not supports(r)
    assert all(r[c] == t[c] for c in core)
    assert all(r[i][j] == r[j][i] and r[i][i] == i for i, j in product(range(len(t)), repeat=2))
    return log


def main():
    stats = Counter()
    for w, meet in product((3, 6), (1, 2, 6)):
        t = base(w, meet)
        for tags in marks(3):
            fibres = close(t, (0, 1, 2), tags)
            if any(len(fibres[i]) != 2 for i in range(3)):
                continue
            a = materialize(t, fibres)
            log = check(a)
            assert log[0][2] == 3
            stats[w == 3, log[0][-1]] += 1
    print("D=26, (w=a, remaining D) and marked counts", sorted(stats.items()))
    # Three separate blocks. Two of the failed sets now avoid both a and b.
    for w in (3, 6):
        t = base(w, 6)
        ids = [0, 3, 4, 6]
        pieces = [[[t[i][j] for j in ids] for i in ids]]
        pieces[0] = [[ids.index(z) for z in row] for row in pieces[0]]
        pieces += [[[0, 0, 0, 3], [0, 1, 3, 3], [0, 3, 2, 3], [3, 3, 3, 3]]]*2
        for index in range(3):
            # Order the blocks and put a common identity over them.
            ordered = pieces[index:]+pieces[:index]
            table = [[4*(i//4)+ordered[i//4][i%4][j%4] if i//4 == j//4 < 3
                      else min(i, j) for j in range(13)] for i in range(13)]
            f = close(table, (0, 4, 8), (1, 2, 4))
            log = check(materialize(table, f))
            assert log[0][2] == 1
            print("separate layers", w == 3, index, log)
            # With a common zero and no intermediate nucleus point all three
            # heavy labels now belong to the same lowest layer.
            table = [[9]*11 for _ in range(11)]
            for i in range(11):
                table[i][10] = table[10][i] = i
            for k, piece in enumerate(ordered):
                for i, j in product(range(3), repeat=2):
                    val = piece[i][j]
                    table[3*k+i][3*k+j] = 9 if val == 3 else 3*k+val
            f = close(table, (0, 3, 6), (1, 2, 4))
            log = check(materialize(table, f))
            assert log[0][2:] == (3, 16)
            print("common layer", w == 3, index, log)
    # No heavy fibre. A direct replacement at D=26 must work as well.
    print("no heavy fibre", check(ordinal_example(), False)[0])


def ordinal_example():
    # D=26 from five four-defect and one six-defect three-element blocks.
    blocks = [[[0, 0, 1], [0, 1, 2], [1, 2, 2]]]*5 + [[[0, 0, 2], [0, 1, 1], [2, 1, 2]]]
    return [[3*(i//3)+blocks[i//3][i%3][j%3] if i//3 == j//3 else min(i, j)
             for j in range(18)] for i in range(18)]


if __name__ == "__main__":
    main()

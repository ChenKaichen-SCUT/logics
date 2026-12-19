"""Check the 4 parameter cutoffs. Test the proposed upper repairs on selected instances."""
from itertools import product
from family import make_table, failures

if not __debug__:
    raise RuntimeError("Enable assertions")


def alternatives(sizes):
    p, q, _, z = sizes
    _, _, edits_t = make_table(*sizes)
    edits_p = [(x, y, "p0" if (x, y) == ("l", "B") else "0")
               for x in "alm" for y in "bB"] + [("B", f"p{i}", "0") for i in range(1, p)]
    edits_q = [(x, y, "q0" if (x, y) == ("m", "C") else "0")
               for x in "alm" for y in "cC"] + [("C", f"q{i}", "0") for i in range(1, q)]
    edits_z = [(x, y, "0") for x, y in ("am", "ac", "aC", "lm", "lc", "lC", "mb", "mB", "mc")]
    edits_z.extend(("m", f"z{i}", "0") for i in range(z))
    return edits_p, edits_q, edits_t, edits_z


def test(sizes):
    names, a, _ = make_table(*sizes)
    assert len(list(failures(names, a))) == 48
    costs = []
    for edits in alternatives(sizes):
        b = a.copy()
        for i, j, v in edits:
            assert v in names and i != j and a[i, j] == b[i, j] != v
            b[i, j] = b[j, i] = v
        assert not list(failures(names, b)), (sizes, edits, next(failures(names, b)))
        costs.append(len(edits))
    assert costs == [s+d for s, d in zip(sizes, (5, 5, 4, 9))]
    return costs


if __name__ == "__main__":
    for sizes in product(range(1, 4), repeat=4):
        test(sizes)
    print("81 small parameter choices, each with 4 explicit repairs OK")
    for sizes in ((7, 8, 9, 4), (8, 7, 9, 4), (8, 8, 8, 4), (8, 8, 9, 3), (8, 8, 9, 4)):
        print(sizes, test(sizes))

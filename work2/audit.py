"""Read-only audit of the submitted witnesses and the 30 handwritten rows."""
from ast import literal_eval
from collections import Counter
from itertools import combinations, product, permutations
from pathlib import Path

if not __debug__:
    raise RuntimeError("Checks require assertions")

ROOT = Path(__file__).resolve().parents[1]
PAPER = {
    0: "000 001 042 044 444",
    -1: "003 012",
    10: "010 023 034",
    12: "013 030",
    14: "033 214 234 334",
    18: "210 213 233 333",
}
BITS = {
    "004": "000 001 010 011 111", "024": "000 010 110 111",
    "011": "000 001 111", "021": "000 111", "040": "000 001 010 111",
    "014": "000 001 111", "032": "111", "043": "011 111",
    "244": "000 010 100 111", "344": "110 111",
}


def op(m, code):
    pairs = list(combinations(range(m), 2))
    assert len(code) == len(pairs) and all(0 <= int(x) <= m+1 for x in code)
    a = dict(zip(pairs, map(int, code)))

    def mul(x, y):
        i, j = sorted((x, y))
        if j == m+1:
            return j
        return i if j == m or i == j else a[i, j]
    return mul


def scan(m, mul):
    bad = Counter(tuple(sorted((i, j, k))) for i, j, k in product(range(m+2), repeat=3)
                  if mul(mul(i, j), k) != mul(i, mul(j, k)))
    return sum(bad.values()), {i for f in bad for i in f}, tuple(
        list(bad.values()).count(n) for n in (2, 4, 6))


def check_three():
    reps = set(BITS)
    for d, codes in PAPER.items():
        for code in codes.split():
            actual, active, _ = scan(3, op(3, code))
            assert (len(active) == 2 if d == -1 else actual == d), code
            reps.add(code)
    assert len(reps) == (125 + 3*15 + 2*5)//6
    for code in reps:
        a = op(3, code)
        for p in permutations(range(3)):
            inv = [p.index(i) for i in range(3)] + [3, 4]
            assert code <= "".join(str(inv[a(i, j)]) for i, j in combinations(p, 2))
    print("m=3 Burnside representatives and exclusions OK", len(reps))


def check_rows():
    rows = (ROOT / "work/certificates.tsv").read_text(encoding="ascii").splitlines()
    costs, used = Counter(), set()
    for row in rows[1:]:
        size, s, d, spec, changes, witnesses = row.split("\t")
        m, d = int(size), int(d)
        assert (m, s) not in used
        used.add((m, s))
        old = op(m, s)
        assert scan(m, old) == (d, set(range(m)), literal_eval(spec))
        edits, ws = map(literal_eval, (changes, witnesses))
        pairs = list(combinations(range(m), 2))
        assert 1 <= len(edits) == len(ws) <= d//4 <= 2 and d <= 8
        assert len({(i, j) for i, j, _ in edits}) == len(edits)
        new = list(s)
        for (i, j, v), w in zip(edits, ws):
            assert old(i, j) != v and (i, j) in pairs
            assert (w is None and 0 <= v < m or
                    v == m+1 and w in pairs and old(*w) == v)
            new[pairs.index((i, j))] = str(v)
        assert scan(m, op(m, new))[0] == 0
        assignments = []
        for bits in product((0, 1), repeat=m):
            b = bits + (1,)
            if any(old(i, j) <= m and b[old(i, j)] != b[i]*b[j] for i, j in pairs):
                continue
            assignments.append("".join(map(str, bits)))
            for (i, j, v), w in zip(edits, ws):
                actual = b[v] if w is None else b[i]*b[j]*b[w[0]]*b[w[1]]
                assert b[i]*b[j] == actual, (s, bits, w)
        if m == 3:
            assert assignments == BITS[s].split(), s
        costs[d, len(edits)] += 1
    assert {s for m, s in used if m == 3} == set(BITS)
    print("old certificates OK", len(used), "(D, edits)", dict(sorted(costs.items())))


if __name__ == "__main__":
    check_three()
    check_rows()

"""Construct repairs by the proof, with no search over possible real edits.

repair(t) accepts an arbitrary finite table of integers 0,...,n-1.
The CLI uses single decimal labels, as in the project.
"""
from ast import literal_eval
from functools import lru_cache
from itertools import combinations, permutations, islice
from pathlib import Path
from tables import read, changed, failures, write


@lru_cache(None)
def certificates():
    lines = Path(__file__).with_name("certificates.tsv").read_text(encoding="ascii").splitlines()
    out = {}
    for line in lines[1:]:
        m, code, d, _, e, w = line.split("\t")
        out[int(m), code] = (int(d), literal_eval(e), literal_eval(w))
    return out


def plan(t, domain, trace):
    bad = list(islice(failures_on(t, domain), 9))
    if not bad:
        return []
    if len(bad) > 8:
        raise ValueError("D > 8")
    active = {x for f in bad for x in f}
    centre = set(domain) - active
    # A nontrivial fibre over an active point forces the single T-type case.
    for c in sorted(centre):
        p = t[c]
        if any(p[x] in active and x != p[x] for x in active):
            image = sorted({p[x] for x in domain})
            trace.append(("projection", c, image))
            sub = plan(t, image, trace)
            assert len(sub) == 1
            a, b, v = sub[0]
            lifted = [(i, j, v) for i, j in combinations(domain, 2)
                      if {p[i], p[j]} == {a, b}]
            assert 1 <= len(lifted) <= 2
            return lifted
    layers = {}
    for x in sorted(active):
        upper = [c for c in centre if t[c][x] == x]
        c, = [d for d in upper if all(t[d][u] == d for u in upper)]
        layers.setdefault(c, []).append(x)
    out = []
    total = 0
    for c, xs in layers.items():
        m = len(xs)
        for order in permutations(xs):
            ids = {x: i for i, x in enumerate(order)}
            ids[c] = m
            code = "".join(str(ids.get(t[i][j], m+1)) for i, j in combinations(order, 2))
            if (m, code) in certificates():
                break
        else:
            raise AssertionError(("missing certificate", xs))
        d, edits, ws = certificates()[m, code]
        total += d
        trace.append(("block", c, order, code, d))
        for (a, b, v), w in zip(edits, ws):
            i, j = sorted((order[a], order[b]))
            if w is None:
                value = order[v]
            else:
                r, s = (order[h] for h in w)
                value = t[t[i][j]][t[r][s]]  # both factors use the original operation
            assert all(t[e][value] == t[e][t[i][j]] for e in centre
                       if e != c and t[e][c] == e)
            out.append((i, j, value))
    assert total == len(bad)
    return out


def failures_on(t, domain):
    for x in domain:
        for y in domain:
            for z in domain:
                if t[t[x][y]][z] != t[x][t[y][z]]:
                    yield x, y, z


def repair(t, trace=None):
    n = len(t)
    if not all(len(row) == n for row in t) or not all(
            0 <= v < n and v == t[j][i] and (i != j or i == v)
            for i, row in enumerate(t) for j, v in enumerate(row)):
        raise ValueError("Expected a symmetric idempotent table on range(n)")
    a = [list(row)+[i] for i, row in enumerate(t)] + [list(range(n+1))]
    edits = plan(a, list(range(n+1)), trace if trace is not None else [])
    assert all(i < j < n and v < n for i, j, v in edits)
    assert len(edits) <= len(list(failures(t)))//4
    assert next(failures(changed(t, edits)), None) is None
    return edits


if __name__ == "__main__":
    import sys
    n, code = sys.argv[1:]
    table = read(int(n), code)
    log = []
    edits = repair(table, log)
    print("D", len(list(failures(table))), "formal unit", n)
    for step in log:
        print(*step)
    print("edits", edits)
    print("result", write(changed(table, edits)), "D=0")

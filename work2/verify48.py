"""Independent verifier for the explicit D=48 example. Does not import family.py."""
from itertools import combinations, product
from pathlib import Path
import sys

if not __debug__:
    raise RuntimeError("Enable assertions")

HERE = Path(__file__).resolve().parent


def read(name):
    return [line.split("\t") for line in (HERE / name).read_text(encoding="ascii").splitlines()]


def load(size):
    rows = read(f"example{size}.tsv")
    names = rows[0][1:]
    assert len(names) == len(set(names)) == size
    assert [row[0] for row in rows[1:]] == names
    assert all(len(row) == len(names)+1 for row in rows)
    a = [[names.index(v) for v in row[1:]] for row in rows[1:]]
    return names, a


def validate(names, a):
    n = len(names)
    def failures(t):
        for i in range(n):
            assert t[i][i] == i
            for j in range(n):
                assert t[i][j] == t[j][i]
                for k in range(n):
                    l, r = t[t[i][j]][k], t[i][t[j][k]]
                    if l != r:
                        yield [names[v] for v in (i, j, k, l, r)]
    bad = list(failures(a))
    assert len(bad) == 48 and bad == read("failures48.tsv")[1:]
    expected = {order for x, y, z in product("alm", "bB", "cC")
                for order in ((x, y, z), (x, z, y), (z, y, x), (y, z, x))}
    assert {tuple(row[:3]) for row in bad} == expected
    b = [row[:] for row in a]
    edits = read("repair48.tsv")[1:]
    for row in edits:
        i, j, v = map(names.index, row)
        assert i != j and b[i][j] == a[i][j] != v
        b[i][j] = b[j][i] = v
    assert len(edits) == 13 and not list(failures(b))
    print("table", n, "D", len(bad), "edits", len(edits), "new D 0")
    used = set()
    for x, y, z in ("cba", "CBa", "mCb", "lBc"):
        i, j, k = map(names.index, (x, y, z))
        assert a[a[i][j]][k] != a[i][a[j][k]]
        positions = {frozenset((names[u], names[v])) for u, v in
                     ((i, j), (a[i][j], k), (j, k), (i, a[j][k])) if u != v}
        assert not used.intersection(positions)
        assert all(not v.startswith("z") for p in positions for v in p)
        used.update(positions)
    print("four disjoint query sets OK")


def lower_sat(a):
    """No shape assumptions. Every retained cell must be the meet in a partial order.

    Add existence of a meet at other cells lazily. Even UNSAT of a relaxation
    suffices. At cost 13 give an independent positive control using the saved repair.
    """
    from pysat.card import CardEnc
    from pysat.formula import IDPool
    from pysat.solvers import Solver
    pool = IDPool()
    n = len(a)
    dom = range(n)
    pairs = list(combinations(dom, 2))
    le = [[pool.id(("order", i, j)) for j in dom] for i in dom]
    diff = {p: pool.id(("edit", p)) for p in pairs}
    clauses = [[le[i][i]] for i in dom]
    clauses.extend([-le[i][j], -le[j][i]] for i, j in pairs)
    clauses.extend([-le[i][j], -le[j][k], le[i][k]] for i, j, k in product(dom, repeat=3)
                   if i != j and j != k and k != i)

    def require_meet(i, j, v, guard, emit):
        emit([guard, le[v][i]])
        emit([guard, le[v][j]])
        for w in dom:
            if w != v:
                emit([guard, -le[w][i], -le[w][j], le[w][v]])

    for i, j in pairs:
        require_meet(i, j, a[i][j], diff[i, j], clauses.append)
    with Solver(name="cadical195", bootstrap_with=clauses) as solver:
        # Check satisfiability with a concrete meet order as a positive control.
        names, b = load(n)
        edited = set()
        for row in read("repair48.tsv")[1:]:
            i, j, v = map(names.index, row)
            b[i][j] = b[j][i] = v
            edited.add(tuple(sorted((i, j))))
        ctrl = [le[i][j] if b[i][j] == i else -le[i][j] for i, j in product(dom, repeat=2)]
        ctrl.extend(d if p in edited else -d for p, d in diff.items())
        solver.append_formula(CardEnc.atmost(list(diff.values()), bound=13, vpool=pool).clauses)
        assert solver.solve(assumptions=ctrl)
        print("SAT positive control at 13", flush=True)
        solver.append_formula(CardEnc.atmost(list(diff.values()), bound=12, vpool=pool).clauses)
        required = set()
        while solver.solve():
            model = set(solver.get_model())
            add = []
            for i, j in pairs:
                if diff[i, j] not in model:
                    continue
                bounds = [v for v in dom if le[v][i] in model and le[v][j] in model]
                if not any(all(le[w][v] in model for w in bounds) for v in bounds):
                    add.append((i, j))
            if not add:
                raise AssertionError(("repair of cost <=12", model))
            for i, j in add:
                assert (i, j) not in required
                required.add((i, j))
                vs = [pool.id(("meet", i, j, v)) for v in dom]
                solver.add_clause(vs)
                for v, var in enumerate(vs):
                    require_meet(i, j, v, -var, solver.add_clause)
        print("UNSAT at <=12, added meet requirements", len(required))


if __name__ == "__main__":
    for size in (37, 42):
        names, table = load(size)
        validate(names, table)
        if "--sat" in sys.argv:
            lower_sat(table)

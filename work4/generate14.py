"""Generate one block certificate per orbit at D=14. No input data."""
from collections import Counter
from itertools import product
from audit import (ROOT, Solver, DIGITS, allowed, block_formula, certificate,
                   pattern_orbits, support, table, translate)


def find_edits(m,code,locked=()):
    a = table(m,code)
    options = {}
    for e,vals in allowed(m,a).items():
        i,j = e
        choices = {}
        for v in sorted(vals):
            if a[i][j] != v[0]:
                choices.setdefault(v[0],v)
        if choices and e not in locked:
            options[e] = tuple(choices.values())
    def visit(rem):
        found = None
        for i,j,k in product(range(m),repeat=3):
            if i >= k:
                continue
            u,v = a[i][j],a[j][k]
            if a[u][k] == a[i][v]:
                continue
            if rem == 0:
                return None
            hit = {tuple(sorted(e)) for e in ((i,j),(u,k),(j,k),(i,v))}.intersection(options)
            if not hit:
                return None
            if found is None or len(hit)<len(found):
                found = hit
        if found is None:
            return []
        for i,j in sorted(found):
            old = a[i][j]
            vals = options.pop((i,j))
            for new in vals:
                a[i][j] = a[j][i] = new[0]
                ans = visit(rem-1)
                a[i][j] = a[j][i] = old
                if ans is not None:
                    return [(i,j,*new)] + ans
            options[i,j] = vals
    for cost in range(1,len(options)+1):
        edits = visit(cost)
        if edits is not None:
            certificate(m,code,edits)
            return edits
    raise ValueError((m,code))


def digits(v):
    return ''.join(DIGITS[i] for i in v)


def generate():
    rows = []
    for m in range(2,10):
        counts = Counter()
        n = 0
        total = 0
        for t,maps,group in pattern_orbits(m,14):
            n += 1
            f = block_formula(m,t)
            with Solver(name='cadical195',bootstrap_with=f.cl) as s:
                while s.solve():
                    raw = f.read(s,m)
                    assert support(m,table(m,raw),14)==t
                    orbit = {translate(m,raw,p) for p in group}
                    for v in sorted(orbit):
                        s.add_clause(f.ban(m,v))
                    total += len(maps)*len(orbit)
                    rep = min(orbit)
                    edits = find_edits(m,rep)
                    counts[len(edits)] += 1
                    row = str(m)+'\t'+digits(rep)+'\t'+' '.join(map(digits,edits))+'\n'
                    rows.append(row)
                    if len(edits)>=4:
                        print('long',len(edits),row.strip(),flush=True)
        print('m',m,'patterns',n,'labelled blocks',total,'lengths',sorted(counts.items()),flush=True)
    (ROOT/'cert14.tsv').write_text(''.join(sorted(rows)),encoding='ascii',newline='\n')
    print('orbits',len(rows))


if __name__=='__main__':
    generate()

"""Find certificates fixing required heavy pairs in saturated D=24 projections."""
from audit import (ROOT, table, failures, Solver, DIGITS, allowed, meet_formula)
from generate14 import find_edits, digits
from itertools import combinations
from collections import Counter


def main():
    rows = []
    totals = Counter()
    for d,path in [(8,ROOT.parent/'work/certificates.tsv'), (12,ROOT/'cert12.tsv')]:
        for row in path.read_text().splitlines():
            if row.startswith('m'):
                continue
            l,s,fld,*_ = row.split()
            if d==8 and fld!='8':
                continue
            m = int(l)
            code = bytes(map(DIGITS.index,s))
            a = table(m,code)
            bad = failures(a)
            assert len(bad)==d
            for H in combinations(range(m),3):
                if sum(2**sum(x in H for x in e[:3]) for e in bad)!=24:
                    continue
                totals[m,d]+=1
                locked = {(i,j) for i,j in combinations(H,2) if a[i][j] in H or a[i][j]>=m}
                if (s,H)==('0000001206',(0,1,2)):
                    dom = {e:{v[0] for v in vals} for e,vals in allowed(m,a).items()}
                    for i,j in locked:
                        dom[i,j] = {a[i][j]}
                    with Solver(name='cadical195',bootstrap_with=meet_formula(a,None,[m,m+1],dom).cl) as solver:
                        assert not solver.solve()
                    print('exception',m,s,H,'locked certificate UNSAT')
                    edits = 'exception'
                else:
                    ans = find_edits(m,code,locked)
                    assert all(e[:2] not in locked for e in ans)
                    edits = ' '.join(map(digits,ans))
                rows.append(f'{d}\t{m}\t{s}\t{digits(H)}\t{edits}\n')
    print('m d marked_representatives')
    for e in sorted(totals):
        print(*e,totals[e])
    print('total',len(rows))
    (ROOT/'heavy.tsv').write_text(''.join(rows),encoding='ascii',newline='\n')


if __name__=='__main__':
    main()

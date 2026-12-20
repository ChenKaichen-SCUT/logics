"""New weighted question only. Read old representatives, never run old searches."""
from audit import ROOT, table, failures, allowed, certificate, DIGITS
from collections import Counter
from itertools import combinations,product


def weighted(m,code,h):
    a = table(m,code)
    opts = {e:sorted(v for v in vs if v[0]!=a[e[0]][e[1]]) for e,vs in allowed(m,a).items()}
    for length in (1,2,3):
        for cells in combinations(opts,length):
            if length+sum(h in e for e in cells)>3:
                continue
            for outputs in product(*(opts[e] for e in cells)):
                b = [row.copy() for row in a]
                edits = []
                for (i,j),v in zip(cells,outputs):
                    edits.append((i,j,*v))
                    b[i][j] = b[j][i] = v[0]
                if not failures(b):
                    certificate(m,code,edits)
                    return edits


def main():
    counts = Counter()
    data = []
    for d,path in [(8,'work/certificates.tsv'),(10,'work2/certificates10.tsv')]:
        for line in (ROOT.parent/path).read_text().splitlines()[1:]:
            size,s,fld,*_ = line.split('\t')
            if d==8 and fld!='8':
                continue
            m = int(size)
            code = bytes(map(int,s))
            a = table(m,code)
            errors = failures(a)
            assert len(errors)==d
            for h in range(m):
                lifts = sum(2**row[:3].count(h) for row in errors)
                if lifts>14:
                    continue
                ans = weighted(m,code,h)
                assert ans is not None, (d,m,s,h,lifts)
                cost = sum(1+(h in (i,j)) for i,j,*_ in ans)
                counts[d,lifts,cost] += 1
                data.append(f'{d}\t{m}\t{s}\t{h}\t{lifts}\t'+' '.join(''.join(DIGITS[v] for v in e) for e in ans)+'\n')
    print('d lifts cost marked_representatives')
    for e in sorted(counts):
        print(*e, counts[e])
    print('records',len(data))
    (ROOT/'weighted.tsv').write_text(''.join(data),encoding='ascii',newline='\n')


if __name__=='__main__':
    main()

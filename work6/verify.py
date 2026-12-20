"""Independent checks, Python >=3.9. No dependency on the supplied programs."""
from itertools import product, combinations
from collections import Counter
from pathlib import Path
import sys
import hashlib

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / 'source'
HEX = '0123456789ABCDEF'
WORDS = {5: '2112040432', 6: '315324504431220',
         8: '2146116053374013507270213262',
         10: '918713523785686579339463605958180704227941254',
         14: 'DC98314136D14DD70DC26290079C944A1DA890C126D77A05'
             '5A80C8389AB87A38C348971326343442B6118C2BA43'}


def require(ok, why):
    if not ok:
        raise ValueError(why)


def M(n):
    return n*n*(n-1)


def table(n, word):
    require(len(word) == n*(n-1)//2, (n, word))
    a = [[i]*n for i in range(n)]
    for (i, j), ch in zip(combinations(range(n), 2), word):
        v = HEX.index(ch)
        require(v < n, (n, word, ch))
        a[i][j] = a[j][i] = v
    return a


def defect(a):
    n = len(a)
    return sum(a[a[x][y]][z] != a[x][a[y][z]]
               for x, y, z in product(range(n), repeat=3))


def small():
    counts = []
    noncons = {}
    for n in range(1, 5):
        count = Counter()
        edges = list(combinations(range(n), 2))
        for w in product(HEX[:n], repeat=len(edges)):
            a = table(n, w)
            d = defect(a)
            count[d] += 1
            if n == 4 and all(a[x][y] not in (x, y) for x, y in edges):
                out = [3 - sum(row.count(i) for row in a)//2 for i in range(n)]
                key = ''.join(map(str, sorted(out)))
                noncons.setdefault(key, Counter())[M(n)-d] += 1
        counts.append(set(count))
        print(f'n={n} labelled={sum(count.values())}  D:count {dict(sorted(count.items()))}')
        require(sum(count.values()) == n**len(edges), n)
    require(counts == [{0}, {0}, {0, 4, 6, 10, 18}, {0, *range(4, 43, 2)}], counts)
    print('No conservative pairs, score -> R:count', dict(sorted(noncons.items())))
    for w, r in zip('332321 212001 332301 332001'.split(), (10, 6, 6, 6)):
        a = table(4, w)
        require(M(4)-defect(a) == r, w)
        print(w, sorted(3-sum(row.count(i) for row in a)//2 for i in range(4)), r)
    good = ('120012 110212 133033 123102 112123 100310 021111 320332 102131 203210 '
            '223121 220310 301210 220303 012031 331323 212100 301201 210321 232021')
    require([defect(table(4, w)) for w in good.split()] == list(range(4, 43, 2)), good)
    print('n=3', [(w, defect(table(3,w))) for w in '210 010 201 202 221 222 001 021'.split()])
    for n, w in WORDS.items():
        a = table(n, w)
        # For fixed unordered outer pair, record all successful middle inputs.
        extra = [(x,y,z) for x,z in combinations(range(n),2) for y in range(n)
                 if a[a[x][y]][z] == a[a[z][y]][x]]
        d = defect(a)
        require(M(n)-d == 2*len(extra) == (2 if n == 5 else 0), (n,w))
        print(f'seed n={n} D={d} R={M(n)-d} successes x<z {extra}')


def split(n):
    s = (n+3)//4
    s += 1-s%2
    t = n-2*s
    require(s >= 5 and s <= t <= 2*s, n)
    return s, t, 2*M(s)+M(t), 2*s*t*(t-1)


def archive():
    # The proposed certificate starts afresh at n=5. Above that carry the
    # already established interval. Use only the continuous high interval
    # from the two gluings, not the additional isolated attainable point.
    need = set()
    for n in range(5, 19):
        first = 4 if n == 5 else M(n-1)+2
        stop = M(n)+2
        if n >= 15:
            s, t, S, J = split(n)
            stop = M(n)-S-J+4
            print(f'{n} padded <= {first-2}, I {M(n)-S+4}..{M(n)} + {M(n)-S}, '
                  f'II {stop}..{M(n)-J} + {stop-4}')
            require(M(n)-S+4 <= M(n)-J, n)
        keys = [(n,d) for d in range(first,stop,2)]
        if keys:
            print(f'n={n} targets {first}..{stop-2}: {len(keys)}')
        need.update(keys)
    path = SOURCE / 'spectrum.tsv'
    print('Derived', len(need), 'SHA256', hashlib.sha256(path.read_bytes()).hexdigest())
    require(len(need) == 1331, len(need))
    total = 0
    for i, line in enumerate(path.read_text(encoding='ascii').splitlines(), 1):
        n, d, w = line.split('\t')
        key = int(n), int(d)
        require(key in need, ('duplicate or unexpected', i, key))
        need.remove(key)
        got = defect(table(int(n), w))
        require(got == int(d), (i, got, line))
        total += int(n)**3
    require(not need, sorted(need))
    print(f'Verified {i} distinct targets, {total} ordered triples.')


if __name__ == '__main__':
    if sys.argv[1:] == ['archive']:
        archive()
    elif not sys.argv[1:]:
        small()
    else:
        raise SystemExit('Usage: python verify.py [archive]')

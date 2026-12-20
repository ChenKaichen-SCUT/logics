#!/usr/bin/env python3
"""Check explicit witnesses, or build one commutative idempotent operation.
No third-party modules, search, SAT solver, or previous project checkout needed.
"""
import argparse
from pathlib import Path
import sys

DIGITS = '0123456789ABCDEF'
SMALL = {3: dict(zip((4, 6, 10, 18), '012 021 010 210'.split())),
         4: dict(zip(range(4, 43, 2), (
             '120012 110212 133033 123102 112123 100310 021111 320332 102131 203210 '
             '223121 220310 301210 220303 012031 331323 212100 301201 210321 232021').split()))}
MAX_SEEDS = {
    6: '315324504431220',
    8: '2146116053374013507270213262',
    10: '918713523785686579339463605958180704227941254',
    14: 'DC98314136D14DD70DC26290079C944A1DA890C126D77A055A80C8389AB87A38C348971326343442B6118C2BA43',
}


def require(value, message):
    if not value:
        raise ValueError(message)


def M(n):
    return n * n * (n - 1)


def decode(n, word):
    require(len(word) == n * (n - 1) // 2, ('bad length', n, word))
    it = iter(word)
    table = [[i] * n for i in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            x = DIGITS.index(next(it))
            require(x < n, ('output outside carrier', n, word))
            table[i][j] = table[j][i] = x
    return table


def defect(T):
    """Definition, with no symmetry reduction. Every ordered triple is tested."""
    n = len(T)
    require(all(len(row) == n for row in T), 'not square')
    for x in range(n):
        require(T[x][x] == x, ('diagonal', x))
        for y in range(n):
            require(0 <= T[x][y] < n and T[x][y] == T[y][x], ('entry', x, y))
    return sum(T[T[x][y]][z] != T[x][T[y][z]]
               for x in range(n) for y in range(n) for z in range(n))


def verify(T, n, k):
    d = defect(T)
    require((len(T), d) == (n, k), ('expected', (n, k), 'observed', (len(T), d)))


def check_seeds():
    verify(decode(5, '2112040432'), 5, 98)
    for n, word in MAX_SEEDS.items():
        verify(decode(n, word), n, M(n))


def read_archive():
    data = {}
    for line in Path(__file__).with_name('spectrum.tsv').read_text('ascii').splitlines():
        n, k, word = line.split('\t')
        key = (int(n), int(k))
        require(key not in data, ('duplicate', key))
        data[key] = word
    expected = {(n, k) for n in range(5, 17)
                for k in range(4 if n == 5 else M(n - 1) + 2,
                               {15: 2652, 16: 3162}.get(n, M(n)) + 1, 2)}
    require(set(data) == expected and len(data) == 1331, ('coverage', set(data) ^ expected))
    return data


def split(n):
    s = (n + 3) // 4
    s += 1 - s % 2
    t = n - 2 * s
    require(s >= 5 and s <= t <= 2 * s, ('split', n, s, t))
    return s, t, 2 * M(s) + M(t), 2 * s * t * (t - 1)


def glue(A, B, C, version):
    s, t = len(A), len(C)
    n = 2 * s + t
    require(len(B) == s and s % 2 and s >= 3 and s <= t <= 2 * s, 'gluing sizes')
    require(version in (1, 2), 'unknown gluing')
    T = [[-1] * n for _ in range(n)]

    def put(i, j, v):
        T[i][j] = T[j][i] = v

    for block, offset in ((A, 0), (B, s), (C, 2 * s)):
        for i, row in enumerate(block):
            for j, v in enumerate(row):
                T[i + offset][j + offset] = v + offset
    for a in range(s):
        for b in range(s):
            put(a, s + b, 2 * s + a)
    for c in range(t):
        for x in range(s):
            if version == 2:
                p = q = x
            elif c < s:
                p = q = (c - x) % s
            else:
                q = (x + (c - s)) % s
                p = (x + 1 - (c - s)) % s
            put(x, 2 * s + c, s + q)
            put(s + x, 2 * s + c, p)
    return T


def chain(n):
    return [[min(i, j) for j in range(n)] for i in range(n)]


def distribute(total, caps):
    """Write a requested defect as a sum, avoiding 2 in every component."""
    require(0 <= total <= sum(caps) and total != 2 and total % 2 == 0, ('sum', total, caps))
    parts = []
    for cap in caps:
        part = min(total, cap)
        if total - part == 2:
            part -= 2
        require(part != 2 and 0 <= part <= cap, ('part', part))
        parts.append(part)
        total -= part
    require(total == 0, 'unallocated defect')
    return parts


def construct(n, k, data):
    require(n >= 1 and k >= 0, ('size or defect', n, k))
    if k == 0:
        return chain(n)
    if n <= 4:
        require(k in SMALL.get(n, {}), ('unrealizable', n, k))
        return decode(n, SMALL[n][k])
    require(k % 2 == 0 and 4 <= k <= M(n), ('unrealizable', n, k))
    m = n
    while m > 5 and k <= M(m - 1):
        m -= 1
    if m < n:
        # Adjoin n-m successive absorbing elements. Newer elements win on cross pairs.
        U = construct(m, k, data)
        return [[U[i][j] if max(i, j) < m else max(i, j) for j in range(n)] for i in range(n)]
    if (n, k) in data:
        return decode(n, data[n, k])
    s, t, S, J = split(n)
    gap = M(n) - k
    second = gap > S - 4 and gap != S
    local_d = S - gap + (J if second else 0)
    sizes = (s, s, t)
    parts = distribute(local_d, tuple(M(i) for i in sizes))
    A, B, C = [construct(i, j, data) for i, j in zip(sizes, parts)]
    return glue(A, B, C, 2 if second else 1)


def test_gluings(data):
    totals = 0
    for s in range(3, 16, 2):
        for t in range(s, 2 * s + 1):
            A = construct(s, 6, data)
            B = construct(s, M(s), data)
            C = construct(t, 4, data)
            n = 2 * s + t
            base = M(n) - (M(s) - 6) - (M(t) - 4)
            for v in (1, 2):
                T = glue(A, B, C, v)
                verify(T, n, base - (v - 1) * 2 * s * t * (t - 1))
                edits = set()
                for a in range(s):
                    for b in range(s):
                        x, y = a, s + b
                        w = T[x][y]
                        require(T[y][w] != w, ('absorption', a, b))
                        edits.update(((x, y), (y, w)))
                require(len(edits) == 2 * s * s, 'overlap')
                totals += 1
    return totals


def example17():
    def midpoint(m):
        inv2 = (m + 1) // 2
        return [[(x + y) * inv2 % m for y in range(m)] for x in range(m)]
    return glue(decode(5, '2112040432'), midpoint(5), midpoint(7), 1)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    modes = ap.add_mutually_exclusive_group()
    modes.add_argument('--make', nargs=2, metavar=('N', 'K'), type=int)
    modes.add_argument('--seeds', action='store_true', help='check the five short explicit tables only')
    args = ap.parse_args()
    if args.seeds:
        check_seeds()
        print('OK: 5 explicit tables')
        return
    data = read_archive()
    if args.make:
        n, k = args.make
        T = construct(n, k, data)
        verify(T, n, k)
        print('verified n={}, D={}'.format(n, k), file=sys.stderr)
        for row in T:
            print(*row, sep='\t')
        return
    check_seeds()
    print('OK: 5 explicit tables')
    example = [list(map(int, line.split())) for line in
               Path(__file__).with_name('example17.tsv').read_text('ascii').splitlines()]
    require(example == example17(), '17-point example differs from the recipe')
    verify(example, 17, 4622)
    print('OK: example17.tsv with D=4622')
    for (n, k), word in data.items():
        verify(decode(n, word), n, k)
    print('OK: 1331 positive witnesses with exact coverage, orders 5 through 16')
    for n, words in SMALL.items():
        for k, word in words.items():
            verify(decode(n, word), n, k)
    for word, gap in zip(('332321', '212001', '332301', '332001'), (10, 6, 6, 6)):
        verify(decode(4, word), 4, M(4) - gap)
    print('OK: small positive witnesses and four tournament representatives')
    print('OK: {} gluing examples with pair disjointness'.format(test_gluings(data)))
    count = 0
    for n in (15, 16, 17, 18, 19, 20, 21, 23, 24, 25, 28, 40, 56, 96):
        s, t, S, J = split(n)
        for k in (0, 4, 26, M(n - 1), M(n - 1) + 2, M(n) - S - J + 4,
                  M(n) - S, M(n) - S + 2, M(n) - 2, M(n)):
            verify(construct(n, k, data), n, k)
            count += 1
    print('OK: {} recursive construction examples'.format(count))


if __name__ == '__main__':
    main()

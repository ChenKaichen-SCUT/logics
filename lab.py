"""有限运算表小实验，Python 3.9+，无第三方依赖。运行 python3 lab.py 查看例子。"""
from argparse import ArgumentParser
from collections import Counter
from itertools import combinations, product
from pathlib import Path


def pairs(n):
    """用字典序列出上三角位置，不含对角线。"""
    return list(combinations(range(n), 2))


def encode(table):
    return "".join(str(table[x][y]) for x, y in pairs(len(table)))


def decode(code, n):
    if not (1 <= n <= 9 and len(code) == n * (n - 1) // 2):
        raise ValueError("元素数或编码长度错误")
    table = [[i if i == j else None for j in range(n)] for i in range(n)]
    for (i, j), ch in zip(pairs(n), code):
        if ch not in '012345678' or int(ch) >= n:
            raise ValueError("编码里出现了范围外的元素")
        table[i][j] = table[j][i] = int(ch)
    return table


def failures(t):
    """逐个检查全部有序三元组，包含重复输入。"""
    return [(x, y, z) for x, y, z in product(range(len(t)), repeat=3)
            if t[t[x][y]][z] != t[x][t[y][z]]]


def edit(t, i, j, v):
    if i == j or not all(0 <= x < len(t) for x in (i, j, v)):
        raise ValueError("只能改一对不同元素的结果，取值必须在表内")
    s = [row[:] for row in t]
    s[i][j] = s[j][i] = v
    return s


def repairs(t):
    """返回所有改一对就能修好的方案 (i, j, 新值)。"""
    n = len(t)
    return [(i, j, v) for i, j in pairs(n) for v in range(n)
            if v != t[i][j] and not failures(edit(t, i, j, v))]


def partial_error(t, n, cap):
    # 尚未填的格子记为 n。额外一行和一列保证涉及未知值的运算仍返回 n。
    # 固定两个相异外侧变量 x<z。两种顺序的失败情况相同，所以每次计 2。
    count = 0
    for x in range(n):
        for z in range(x + 1, n):
            for y in range(n):
                a = t[t[x][y]][z]
                b = t[x][t[y][z]]
                if a != n and b != n and a != b:
                    count += 2
                    if count > cap:
                        return count
    return count


def small_tables(n, cap=8):
    """生成失败数至多 cap 的所有带标号表。剪枝只用已定且不可消除的失败。"""
    if not 2 <= n <= 9 or cap < 0:
        raise ValueError("要求 2≤n≤9 且 cap 非负")
    t = [[n] * (n+1) for _ in range(n+1)]
    for i in range(n):
        t[i][i] = i
    order = [(i,j) for j in range(1,n) for i in range(j)]

    def visit(k):
        d = partial_error(t, n, cap)
        if d > cap:
            return
        if k == len(order):
            yield d, [row[:n] for row in t[:n]]
            return
        i, j = order[k]
        for value in range(n):
            t[i][j] = t[j][i] = value
            yield from visit(k+1)
        t[i][j] = t[j][i] = n
    yield from visit(0)


def scan(n):
    count = Counter()
    interesting = []
    for d,t in small_tables(n):
        if d == 0:
            count[0, True] += 1
        elif repairs(t):
            count[d,True] += 1
        else:
            count[d,False] += 1
            if d == 8:
                interesting.append(encode(t))
    print(f"{n} 元带标号表，候选总数 {n**len(pairs(n)):,}，只统计失败数不超过 8 的表。")
    print("失败次数   表的总数    至多改一对仍修不好的表数")
    for d in range(0,9,2):
        print(f"{d:4d}  {count[d,True]+count[d,False]:10d}  {count[d,False]:8d}")
    return sorted(interesting)


def explain(t):
    print("运算表，行号和列号从 0 开始")
    for row in t:
        print("  ", *row)
    bad = failures(t)
    print(f"共 {len(t)**3} 个有序三元组，{len(bad)} 个失败。")
    for x,y,z in bad:
        print(f"  ({x}*{y})*{z} = {t[t[x][y]][z]}，{x}*({y}*{z}) = {t[x][t[y][z]]}")
    if not bad:
        print("已满足结合律，无需修改。")
        return
    options = repairs(t)
    print(f"逐一尝试 {len(pairs(len(t)))*(len(t)-1)} 种改法，可行方案有 {len(options)} 个。")
    for i,j,v in options:
        print(f"  把 {i}*{j} 和 {j}*{i} 同时改为 {v}")


def require(ok, message):
    if not ok:
        raise AssertionError(message)


def check():
    require(len(failures(decode('012',3))) == 4, "三元示例失败数不符")
    require(repairs(decode('012',3)) == [(0,2,0),(0,2,2)], "三元修复方案不符")
    for n in (2,3,4):
        # 直接枚举每个上三角格子的所有赋值，不使用剪枝。
        direct = {}
        for values in product(range(n), repeat=len(pairs(n))):
            code = "".join(map(str, values))
            d = len(failures(decode(code,n)))
            if d <= 8:
                direct[code] = d
        pruned = [(encode(t), d) for d,t in small_tables(n)]
        require(sorted(pruned) == sorted(direct.items()), "直接枚举与剪枝不同")
    stored = Path(__file__).with_name("tables5.txt").read_text(encoding="utf-8").splitlines()
    require(len(stored) == len(set(stored)) == 120, "数据行数或去重不符")
    for code in stored:
        t = decode(code,5)
        require(len(failures(t)) == 8 and not repairs(t), "输入数据中有不符合筛选条件的表")
    require(scan(5) == stored, "五元枚举结果与数据文件不符")
    print("自检通过。2 至 4 元直接枚举与剪枝一致，5 元数据已逐项复核并重新生成。")


def main():
    ap = ArgumentParser(description=__doc__)
    ap.add_argument('mode', choices=['demo','scan','show','check'], nargs='?', default='demo')
    ap.add_argument('n', type=int, nargs='?', default=3)
    ap.add_argument('code', nargs='?')
    args = ap.parse_args()
    if args.mode == 'demo':
        explain(decode('012',3))
    elif args.mode == 'show':
        if args.code is None:
            ap.error("请填写元素数和上三角编码，例如 show 3 012")
        explain(decode(args.code,args.n))
    elif args.mode == 'scan':
        if not 2 <= args.n <= 5:
            ap.error("这个入门命令支持 2 至 5 元。较大的枚举请看 reference 文件夹。")
        scan(args.n)
    else:
        check()


if __name__ == "__main__":
    main()

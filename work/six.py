"""Supplementary six-element test input via the project's pruned lab.py.

The proof and the independent census of orders 2..5 never use this file.
"""
import sys
from collections import Counter
from pathlib import Path
from tables import classes, write, read, failures, kind, profile, first_fix

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from lab import small_tables


def main():
    for n in range(2, 6):
        expected = (HERE / f"small{n}.txt").read_text(encoding="ascii").splitlines()
        actual = sorted(f"{write(t)} {d}" for d, t in small_tables(n, 8))
        assert expected == actual
        print("direct comparison OK", n, len(actual))
    codes = {}
    for d, t in small_tables(6, 8):
        code = write(t)
        assert code not in codes and len(list(failures(t))) == d
        codes[code] = d
    labelled, reps = Counter(), Counter()
    rows = ["D\tcode\tsize\taut\tR,T,U\tminimum\tfirst_repair\tR_pairs\tbad_distinct"]
    for code, size, aut in classes(6, codes):
        d = codes[code]
        labelled[d] += size
        reps[d] += 1
        t = read(6, code)
        fix = first_fix(t)
        assert fix is not None, (code, list(failures(t)))
        r, b = profile(t)
        rows.append("\t".join(map(str, (d, code, size, aut, kind(t), len(fix), fix, r, b))))
    assert labelled == Counter(codes.values())
    print("n=6 D<=8 labelled", len(codes), "classes", len(rows)-1)
    print("D labelled classes")
    for d in range(0, 9, 2):
        print(d, labelled[d], reps[d])
    (HERE / "classes6.tsv").write_text("\n".join(rows)+"\n", encoding="ascii")


if __name__ == "__main__":
    main()

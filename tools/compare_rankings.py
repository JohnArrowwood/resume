#!/usr/bin/env python3
"""Compare ranked term lists, one term per line, most important first.

Prints how many lists include each term, its rank in each list, and a
consensus order by Borda count. Then prints how much each pair of lists
overlaps, and how closely they agree on the order of the terms they share.

Usage: tools/compare_rankings.py rankings/*.txt
"""

import signal
import sys
from itertools import combinations
from pathlib import Path


def load(path: Path) -> list[str]:
    return [line.strip() for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def spearman(a: list[str], b: list[str]) -> float | None:
    shared = [t for t in a if t in b]
    n = len(shared)
    if n < 3:
        return None
    ra = {t: i for i, t in enumerate(sorted(shared, key=a.index))}
    rb = {t: i for i, t in enumerate(sorted(shared, key=b.index))}
    d2 = sum((ra[t] - rb[t]) ** 2 for t in shared)
    return 1 - 6 * d2 / (n * (n * n - 1))


def main() -> None:
    signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    paths = [Path(p) for p in sys.argv[1:]]
    if len(paths) < 2:
        sys.exit(__doc__.strip().splitlines()[-1])
    lists = {p.stem: load(p) for p in paths}
    names = list(lists)
    depth = max(len(v) for v in lists.values())

    terms = {t for v in lists.values() for t in v}
    borda = {t: sum(depth - v.index(t) for v in lists.values() if t in v) for t in terms}
    order = sorted(terms, key=lambda t: (-borda[t], t))

    width = max(len(t) for t in terms)
    short = [n[:6] for n in names]
    print(f"Consensus by Borda count ({len(names)} lists, top {depth} each).")
    print("In = number of lists that include the term. Columns are its rank in each list; - means absent.\n")
    print(f"{'#':>3}  {'Term':<{width}}  {'In':>2}  {'Borda':>5}  " + "  ".join(f"{s:>6}" for s in short))
    for i, t in enumerate(order, 1):
        ranks = [str(lists[n].index(t) + 1) if t in lists[n] else "-" for n in names]
        count = sum(r != "-" for r in ranks)
        print(f"{i:>3}  {t:<{width}}  {count:>2}  {borda[t]:>5}  " + "  ".join(f"{r:>6}" for r in ranks))

    print("\nPairwise agreement.")
    print("Shared = terms both lists include. Spearman = agreement on the order of those shared terms (1 = same order).\n")
    for a, b in combinations(names, 2):
        shared = len(set(lists[a]) & set(lists[b]))
        rho = spearman(lists[a], lists[b])
        rho_text = f"{rho:+.2f}" if rho is not None else "n/a"
        print(f"{a:>16} vs {b:<16}  shared {shared:>2}  Spearman {rho_text}")


if __name__ == "__main__":
    main()

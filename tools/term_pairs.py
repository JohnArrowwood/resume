#!/usr/bin/env python3
"""Print every pair of terms from a file, one pair per line, as "A ? B".

The terms are read one per line, sorted alphabetically, and each pair is
printed with the alphabetically earlier term on the left.

Usage: tools/term_pairs.py by-role/ai-evals/qualification-terms.txt
"""

import signal
import sys
from itertools import combinations
from pathlib import Path


def terms(path: Path) -> list[str]:
    lines = path.read_text(encoding="utf-8").splitlines()
    return sorted({line.strip() for line in lines if line.strip()}, key=str.casefold)


def main() -> None:
    signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    if len(sys.argv) != 2:
        sys.exit(__doc__.strip().splitlines()[-1])
    for left, right in combinations(terms(Path(sys.argv[1])), 2):
        print(f"{left} ? {right}")


if __name__ == "__main__":
    main()

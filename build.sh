#!/usr/bin/env bash
# Build the resume: ./build.sh [version ...]
# With no arguments, builds every version in versions/. Each version's
# `formats` list says which of pdf, word, and markdown it gets.
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")"
mkdir -p out

if [ $# -eq 0 ]; then
  set -- $(ls versions | sed 's/\.toml$//')
fi

for version in "$@"; do
  src="out/$version.pandoc.md"
  python3 tools/build_markdown.py "$version" > "$src"
  formats=$(python3 -c '
import sys
try:
    import tomllib
except ModuleNotFoundError:
    import tomli as tomllib
print(" ".join(tomllib.load(open(sys.argv[1], "rb")).get("formats", ["pdf"])))' "versions/$version.toml")

  for format in $formats; do
    case "$format" in
      pdf)
        pandoc "$src" -o "out/$version.pdf" \
          --lua-filter tools/row-rules.lua \
          --pdf-engine=xelatex \
          -V "mainfont=DejaVu Sans" \
          -V colorlinks=true -V linkcolor=blue -V urlcolor=blue \
          -V geometry:margin=0.75in -V fontsize=10pt
        echo "out/$version.pdf" ;;
      word)
        # The reference document carries the page setup and the footer.
        python3 tools/word_reference.py out/reference.docx
        pandoc "$src" -o "out/$version.docx" --lua-filter tools/plain.lua --reference-doc out/reference.docx
        echo "out/$version.docx" ;;
      markdown)
        pandoc "$src" -t gfm -o "out/$version.md" --lua-filter tools/plain.lua --wrap=none
        echo "out/$version.md" ;;
      *) echo "unknown format '$format' in versions/$version.toml" >&2; exit 1 ;;
    esac
  done
done

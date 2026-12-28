#!/usr/bin/env bash
# Build the resume: ./build.sh [role | build file ...]
# A role builds every build file in its folder, by-role/<role>/resume*.toml.
# With no arguments, builds every role. Each build file's `formats` list says
# which of pdf, word, and markdown it gets, and its `output` names the files.
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")"
mkdir -p out

if [ $# -eq 0 ]; then
  set -- $(ls -d by-role/*/ | xargs -n1 basename | grep -vx common)
fi

files=()
for arg in "$@"; do
  if [ -f "$arg" ]; then
    files+=("$arg")
  elif [ -d "by-role/$arg" ]; then
    files+=(by-role/"$arg"/resume*.toml)
  else
    echo "no role or build file named '$arg'" >&2; exit 1
  fi
done

for file in "${files[@]}"; do
  read -r output formats < <(python3 tools/build_markdown.py --describe "$file")
  src="out/$output.pandoc.md"
  python3 tools/build_markdown.py "$file" > "$src"

  for format in $formats; do
    case "$format" in
      pdf)
        pandoc "$src" -o "out/$output.pdf" \
          --lua-filter tools/row-rules.lua \
          --pdf-engine=xelatex \
          -V "mainfont=DejaVu Sans" \
          -V colorlinks=true -V linkcolor=blue -V urlcolor=blue \
          -V geometry:margin=0.75in -V fontsize=10pt
        echo "out/$output.pdf" ;;
      word)
        # The reference document carries the page setup and the footer.
        python3 tools/word_reference.py out/reference.docx
        pandoc "$src" -o "out/$output.docx" --lua-filter tools/plain.lua --reference-doc out/reference.docx
        echo "out/$output.docx" ;;
      markdown)
        pandoc "$src" -t gfm -o "out/$output.md" --lua-filter tools/plain.lua --wrap=none
        echo "out/$output.md" ;;
    esac
  done
done

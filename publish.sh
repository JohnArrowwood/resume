#!/usr/bin/env bash
# Publish the resume: ./publish.sh [role | build file ...]
# Builds each build file (every role by default, as ./build.sh does), then
# copies every built file to the website with scp, under its own name, along
# with the shared timeline picture when a Word or markdown version uses it.
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")"

DEST="arrowwood:/home2/werlmhmy/arrowwood.org/resume/"

./build.sh "$@"

# Each line is a built file to copy.
files=$(python3 - "$@" <<'PY'
import sys
from pathlib import Path
sys.path.insert(0, "tools")
import build_markdown as b

EXT = {"pdf": "pdf", "word": "docx", "markdown": "md"}
builds = []
for arg in sys.argv[1:] or [p.name for p in Path("by-role").iterdir() if p.is_dir() and p.name != "common"]:
    builds += [Path(arg)] if Path(arg).is_file() else sorted(Path("by-role", arg).glob("resume*.toml"))
timeline = False
for build in builds:
    top, _ = b.load_build(build)
    for fmt in top["formats"]:
        print(f"out/{top['output']}.{EXT[fmt]}")
    timeline |= bool({"word", "markdown"} & set(top["formats"]))
if timeline:
    # The markdown versions show it by its web address, next to the resumes.
    print("out/timeline.png")
PY
)

for file in $files; do
  scp "$file" "$DEST"
  echo "$file -> $DEST"
done

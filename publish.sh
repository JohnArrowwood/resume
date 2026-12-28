#!/usr/bin/env bash
# Publish the resume: ./publish.sh [role | build file ...]
# Builds each build file, then copies every format listed in its [publish]
# table to its destination with scp, under the published name (e.g.
# out/john-arrowwood-resume-ai-labs-full.pdf goes to arrowwood:.../resume/resume.pdf).
# With no arguments, publishes every build file that has a [publish] table.
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")"

# Each line is: build file, built file, destination.
targets=$(python3 - "$@" <<'PY'
import sys
from pathlib import Path
sys.path.insert(0, "tools")
import build_markdown as b

# The timeline picture is shared by every resume, so it isn't named after one.
FILE = {"pdf": "{}.pdf", "word": "{}.docx", "markdown": "{}.md", "timeline": "timeline.png"}
files = []
for arg in sys.argv[1:] or [p.name for p in Path("by-role").iterdir() if p.is_dir() and p.name != "common"]:
    files += [Path(arg)] if Path(arg).is_file() else sorted(Path("by-role", arg).glob("resume*.toml"))
for file in files:
    try:
        top, _ = b.load_build(file)
    except b.BuildError as e:
        sys.exit(f"error: {e}")
    for fmt, dest in top.get("publish", {}).items():
        # The timeline picture is built along with the markdown and Word versions.
        needs = ["markdown", "word"] if fmt == "timeline" else [fmt]
        if not set(needs) & set(top["formats"]):
            sys.exit(f"{file} publishes {fmt}, but doesn't build it")
        print(file, "out/" + FILE[fmt].format(top["output"]), dest)
PY
)
[ -n "$targets" ] || { echo "nothing to publish" >&2; exit 1; }

./build.sh $(echo "$targets" | cut -d' ' -f1 | sort -u)

echo "$targets" | while read -r build file dest; do
  scp "$file" "$dest"
  echo "$file -> $dest"
done

#!/usr/bin/env bash
# Publish the resume: ./publish.sh [version ...]
# Builds each version, then copies every format listed in that version's
# [publish] table to its destination with scp, under the published name
# (e.g. out/ai-labs-full.pdf goes to arrowwood:.../resume/resume.pdf).
# With no arguments, publishes every version that has a [publish] table.
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")"

# Each line is: version, built file, destination.
targets=$(python3 - "$@" <<'PY'
import sys
from pathlib import Path
try:
    import tomllib
except ModuleNotFoundError:
    import tomli as tomllib
FILE = {"pdf": "{}.pdf", "word": "{}.docx", "markdown": "{}.md", "timeline": "{}-timeline.png"}
names = sys.argv[1:] or sorted(p.stem for p in Path("versions").glob("*.toml"))
for name in names:
    version = tomllib.loads(Path(f"versions/{name}.toml").read_text())
    for fmt, dest in version.get("publish", {}).items():
        # The timeline picture is built along with the markdown and Word versions.
        needs = ["markdown", "word"] if fmt == "timeline" else [fmt]
        if not set(needs) & set(version.get("formats", [])):
            sys.exit(f"versions/{name}.toml publishes {fmt}, but doesn't build it")
        print(name, "out/" + FILE[fmt].format(name), dest)
PY
)
[ -n "$targets" ] || { echo "nothing to publish" >&2; exit 1; }

./build.sh $(echo "$targets" | cut -d' ' -f1 | sort -u)

echo "$targets" | while read -r version file dest; do
  scp "$file" "$dest"
  echo "$file -> $dest"
done

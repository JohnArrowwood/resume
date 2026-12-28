#!/usr/bin/env python3
"""Sizing files for the employer logos, so their lettering can be matched by eye.

    python3 tools/logo_sizing.py make    # write logo/<logo>-sizing.svg for each logo that lacks one
    python3 tools/logo_sizing.py make logo/disney.png   # ...or just for the logos named
    python3 tools/logo_sizing.py read    # print what each sizing file says

Each sizing file sits next to its logo and links to it, so it always shows the
current picture. It has three guides: a top line, a baseline, and a dashed
center line between them. Open it in Inkscape, resize the logo (aspect ratio
locked) and move it until its main lettering fills the band: the lowercase
letters of a lowercase logo, the capitals of an all-caps one. Save.

`read` reports, for each logo, the share of its height the letters fill and
where the center of the letters sits, measured down from the top as a share
of its height. Both are given for the logo as the timeline draws it, cropped
to its ink. They come from the image's size, position, and any transform
Inkscape stored on it or on the layers around it.
"""
from __future__ import annotations

import math
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_markdown as b  # noqa: E402

WIDTH, HEIGHT = 1600.0, 600.0  # the canvas, in px
TOP, BASE = 275.0, 325.0       # the letter band: top line and baseline
START_H = 100.0                # each logo starts this tall, centered on the band
SVG, XLINK = "http://www.w3.org/2000/svg", "http://www.w3.org/1999/xlink"
INKSCAPE = "http://www.inkscape.org/namespaces/inkscape"
SODIPODI = "http://sodipodi.sourceforge.net/DTD/sodipodi-0.dtd"


TIMELINE_LOGOS = b.ROOT / "by-role" / "common" / "timeline-logos.toml"


def logos() -> list[Path]:
    """Every job's logo, in resume order, then the logos the timelines show
    in their place (by-role/common/timeline-logos.toml)."""
    main = b.load(b.ROOT / "resume.toml")
    found = [b.ROOT / job["logo"] for j in main["jobs"] if (job := b.load(b.ROOT / j)).get("logo")]
    swaps = b.load(TIMELINE_LOGOS) if TIMELINE_LOGOS.exists() else {}
    return found + [b.ROOT / entry["logo"] for entry in swaps.values() if entry.get("logo")]


def sizing_file(logo: Path) -> Path:
    return logo.with_name(f"{logo.stem}-sizing.svg")


def make(chosen: list[Path] | None = None) -> None:
    for logo in chosen or logos():
        if not logo.is_file():
            raise SystemExit(f"{b.shown(logo)}: file not found")
        target = sizing_file(logo)
        if target.exists():
            print(f"{b.shown(target)}: exists, left alone")
            continue
        *_, full_w, full_h = b.ink_box(logo)
        w = START_H * full_w / full_h
        mid = (TOP + BASE) / 2
        line = lambda y, color, dash="": (f'    <line x1="0" y1="{y:.1f}" x2="{WIDTH:.1f}" y2="{y:.1f}" '
                                         f'stroke="{color}" stroke-width="0.75"{dash}/>')
        target.write_text("\n".join([
            f'<svg xmlns="{SVG}" xmlns:xlink="{XLINK}" xmlns:inkscape="{INKSCAPE}" xmlns:sodipodi="{SODIPODI}" '
            f'width="{WIDTH:.0f}" height="{HEIGHT:.0f}" viewBox="0 0 {WIDTH:.0f} {HEIGHT:.0f}">',
            '  <g id="guides" inkscape:label="guides" inkscape:groupmode="layer" sodipodi:insensitive="true">',
            line(TOP, "green"), line(BASE, "red"), line(mid, "blue", ' stroke-dasharray="6,4"'),
            "  </g>",
            '  <g id="logo-layer" inkscape:label="logo" inkscape:groupmode="layer">',
            f'    <image id="logo" x="{(WIDTH - w) / 2:.1f}" y="{mid - START_H / 2:.1f}" '
            f'width="{w:.1f}" height="{START_H:.1f}" preserveAspectRatio="none" xlink:href="{logo.name}"/>',
            "  </g>", "</svg>", ""]))
        print(b.shown(target))


def matrix(transform: str | None) -> tuple[float, ...]:
    """An SVG transform attribute as the matrix (a, b, c, d, e, f)."""
    m = (1.0, 0.0, 0.0, 1.0, 0.0, 0.0)
    for name, args in re.findall(r"(\w+)\s*\(([^)]*)\)", transform or ""):
        v = [float(n) for n in re.split(r"[\s,]+", args.strip()) if n]
        if name == "matrix":
            t = tuple(v)
        elif name == "scale":
            t = (v[0], 0, 0, v[1] if len(v) > 1 else v[0], 0, 0)
        elif name == "translate":
            t = (1, 0, 0, 1, v[0], v[1] if len(v) > 1 else 0)
        elif name == "rotate":
            r = math.radians(v[0])
            t = (math.cos(r), math.sin(r), -math.sin(r), math.cos(r), 0, 0)
        else:
            raise SystemExit(f"unsupported transform '{name}'")
        m = _mul(m, t)
    return m


def _mul(m, t):
    a, b_, c, d, e, f = m
    A, B, C, D, E, F = t
    return (a * A + c * B, b_ * A + d * B, a * C + c * D, b_ * C + d * D,
            a * E + c * F + e, b_ * E + d * F + f)


def measure(logo: Path) -> tuple[float, float] | None:
    """(the share of the cropped logo's height its letters fill, the letters'
    center as a share of that height, down from the top), or None when the
    logo has no sizing file."""
    path = sizing_file(logo)
    if not path.exists():
        return None
    found = []

    def walk(node, m):
        m = _mul(m, matrix(node.get("transform")))
        if node.tag == f"{{{SVG}}}image":
            x, y = float(node.get("x", 0)), float(node.get("y", 0))
            found.append((m[1] * x + m[3] * y + m[5],                         # top edge on the page
                          float(node.get("height")) * math.hypot(m[2], m[3])))  # height on the page
        for child in node:
            walk(child, m)

    walk(ET.parse(path).getroot(), (1.0, 0.0, 0.0, 1.0, 0.0, 0.0))
    if len(found) != 1:
        raise SystemExit(f"{b.shown(path)}: expected one image, found {len(found)}")
    top, height = found[0]
    # Shift from the whole picture to its ink, as the timeline crops it.
    _, ink_y, _, ink_h, _, full_h = b.ink_box(logo)
    px = height / full_h                  # page px per picture pixel
    ink_top, ink_height = top + ink_y * px, ink_h * px
    return (BASE - TOP) / ink_height, ((TOP + BASE) / 2 - ink_top) / ink_height


if __name__ == "__main__":
    if sys.argv[1:2] == ["make"]:
        make([Path(a).resolve() for a in sys.argv[2:]])
    elif sys.argv[1:] == ["read"]:
        print(f"{'logo':28} letters  center")
        for logo in logos():
            m = measure(logo)
            print(f"{logo.name:28} " + (f"{m[0]:7.3f}  {m[1]:6.3f}" if m else "  (no sizing file)"))
    else:
        raise SystemExit(__doc__)

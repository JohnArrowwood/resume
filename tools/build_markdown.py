#!/usr/bin/env python3
"""Render one resume, described by a build file, as markdown for pandoc.

    python3 tools/build_markdown.py by-role/ai-evals/resume.toml > out/x.pandoc.md
    python3 tools/build_markdown.py --describe by-role/ai-evals/resume.toml

The build file says which blocks the resume has, in what order, and how each
is shown (see "Build files" below); resume.toml says where the content is.
--describe prints the build's output name and formats, for build.sh. Warns on
stderr about any skill a skill-groups block shows that no job, project, or
education entry backs.
"""
from __future__ import annotations

import math
import re
import shutil
import subprocess
import textwrap
import sys
import traceback
from pathlib import Path

try:
    import tomllib
except ModuleNotFoundError:  # Python < 3.11
    import tomli as tomllib

MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


class BuildError(Exception):
    """A problem in the resume's data or tools, reported without a traceback."""


def shown(path: Path) -> str:
    """A path as the author knows it: relative to the resume directory."""
    try:
        return str(path.resolve().relative_to(Path(__file__).resolve().parent.parent))
    except ValueError:
        return str(path)


def load(path: Path) -> dict:
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        raise BuildError(f"{shown(path)}: file not found") from None
    try:
        return tomllib.loads(text)
    except tomllib.TOMLDecodeError as e:
        m = re.search(r"\(at line (\d+), column (\d+)\)", str(e))
        reason = re.sub(r"\s*\(at line.*$", "", str(e))
        if not m:
            raise BuildError(f"{shown(path)}: invalid TOML: {reason}") from None
        line, col = int(m.group(1)), int(m.group(2))
        rows = text.splitlines()
        # Show the line the parser stopped on and the two before it: a missing
        # comma or quote is usually on an earlier line than the one reported.
        context = [f"  {n:>4} | {rows[n - 1]}" for n in range(max(1, line - 2), min(line, len(rows)) + 1)]
        raise BuildError(f"{shown(path)}:{line}:{col}: invalid TOML: {reason}\n"
                         + "\n".join(context)
                         + f"\n       | {' ' * (col - 1)}^ the parser stopped here; "
                         "the real mistake may be on an earlier line") from None


def month(value: str) -> str:
    """'2019-07' -> 'Jul 2019'; a bare year or free text is kept as is."""
    m = re.fullmatch(r"(\d{4})-(\d{2})", value or "")
    return f"{MONTHS[int(m.group(2)) - 1]} {m.group(1)}" if m else (value or "")


def span(start: str, end: str | None) -> str:
    return f"{month(start)} – {month(end) if end else 'Present'}"




def projects_of(job: dict) -> list:
    """A job's projects, most recent first, like the jobs themselves."""
    return sorted(job["projects"], key=lambda p: p["start"], reverse=True)


def date_cell(start: str, end: str, anchor: str | None, refs: list, prefix: str) -> list:
    """Two lines, 'start' over '– end'. With an anchor, the dates link to it
    through a numbered reference (appended to refs) to keep the cell narrow."""
    if anchor:
        refs.append("#" + anchor)
        return [f"[{start}\\", f"– {end}][{prefix}{len(refs)}]"]
    return [f"{start}\\", f"– {end}"]


def ref_definitions(refs: list, prefix: str) -> list:
    return [f"[{prefix}{n}]: {target}" for n, target in enumerate(refs, 1)] + ([""] if refs else [])



def tex(text: str) -> str:
    return re.sub(r"([&%$#_{}])", r"\\\1", text)


def when(value: str, end: bool = False) -> float:
    """'2019-07' -> 2019.5; an end date counts through the end of its month."""
    year, mon = (value.split("-") + ["1"])[:2]
    return int(year) + (int(mon) - 1 + (1 if end else 0)) / 12



MONTH_TICKS = False
ROOT = Path(__file__).resolve().parent.parent


def blank_image() -> Path:
    """A one-pixel transparent PNG, made once into out/."""
    target = ROOT / "out" / "blank.png"
    if not target.exists():
        target.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["magick", "-size", "1x1", "xc:none", str(target)], check=True)
    return target


def bar_link(target: str, x0: float, y0: float, x1: float, y1: float) -> str:
    """A link over a timeline bar to the employer's entry. Pandoc marks the
    entries with \\label, so it uses \\hyperref, which finds labels
    (\\hyperlink only finds \\hypertarget). The link holds a transparent
    picture the size of the bar, because xdvipdfmx sizes a link from the text
    and pictures inside it and makes none for a link holding only a rule or
    an empty box."""
    return (f"\\node[anchor=south west,inner sep=0pt] at ({x0:.3f},{y0:.3f}) "
            f"{{\\hyperref[{target}]{{\\includegraphics[width={x1 - x0:.3f}in,height={y1 - y0:.3f}in]{{{blank_image()}}}}}}};")


def timeline_logo(job: dict, logos: dict) -> str | None:
    """The logo a timeline shows for a job: the one the timeline's logos file
    names for it, keyed by the job file's name, or else the job's own."""
    return logos.get(job["id"], {}).get("logo") or job.get("logo")


def timeline_tikz(jobs: list, link: bool, height: float = 9.45, max_w: float = 2.2,
                  logos: dict | None = None) -> str:
    """A TikZ timeline: one bar per employer on a vertical axis, newest at the
    top, with labels alternating left and right, spread apart so they never
    collide, and joined to their bars by thin connectors. With `link`, each
    label and bar links to the employer's entry in the work history."""
    logos = logos or {}
    first = min(when(j["start"]) for j in jobs)
    last = max(when(j["end"], True) if j.get("end") else 2027 for j in jobs)
    top, bottom = int(last) + 1, int(first)
    y = lambda t: (t - bottom) / (top - bottom) * height
    line_h, gap = 0.13, 0.06
    MAX_W = max_w  # the widest a logo may be, in inches
    half = 0.0625  # half the width of the employer bars, in inches
    import logo_sizing  # here, since it imports this module
    labels = []
    for i, job in enumerate(sorted(jobs, key=lambda j: j["start"])):
        start = when(job["start"])
        end = when(job["end"], True) if job.get("end") else last
        l = {"side": -1 if i % 2 else 1, "y0": y(start), "y1": y(end),
             "want": (y(start) + y(end)) / 2, "job": job}
        logo = timeline_logo(job, logos)
        if logo:
            l["file"], l["aspect"] = logo_trimmed(ROOT / logo)
            measured = logo_sizing.measure((ROOT / logo).resolve())
            if measured is None:
                print(f"warning: {logo} has no sizing file; guessing its letters fill half its height",
                      file=sys.stderr)
                measured = (0.5, 0.5)
            l["letters"] = measured[0]
        labels.append(l)
    # One letter height for every logo: the largest that keeps each within MAX_W.
    sized = [l for l in labels if "file" in l]
    letter_h = min(MAX_W * l["letters"] / l["aspect"] for l in sized) if sized else 0.1
    for l in labels:
        job = l["job"]
        if "file" in l:
            logo_h = letter_h / l["letters"]
            name = f"\\includegraphics[height={logo_h:.3f}in]{{{l['file']}}}"
        else:  # a job without a logo shows its name
            logo_h = 0.21
            name = f"{{\\fontsize{{14}}{{15}}\\selectfont {tex(job['company'])}}}"
        lines = [name, tex(span(job["start"], job.get("end")))]
        l.update({"h": logo_h + (len(lines) - 1) * line_h, "text": "\\\\".join(lines),
                  "target": slug(job["company"]) if link else None})
    for side in (-1, 1):
        group = sorted((l for l in labels if l["side"] == side), key=lambda l: -l["want"])
        prev = None
        for l in group:
            l["at"] = l["want"] if prev is None else min(
                l["want"], prev["at"] - (prev["h"] + l["h"]) / 2 - gap)
            prev = l
        nxt = None
        for l in reversed(group):
            if nxt is None:
                l["at"] = max(l["at"], l["h"] / 2)
            else:
                l["at"] = max(l["at"], nxt["at"] + (nxt["h"] + l["h"]) / 2 + gap)
            nxt = l
    out = ["\\begin{tikzpicture}[x=1in,y=1in,font=\\scriptsize]",
           f"\\draw[black!30,line width=0.6pt] (0,0) -- (0,{height:.3f});",
           "\\path (-3.4,0) (3.4,0);"]
    for l in labels:
        s_ = l["side"]
        shade = "blue!55" if s_ > 0 else "blue!25"
        out.append(f"\\fill[{shade}] ({-half:.3f},{l['y0']:.3f}) rectangle ({half:.3f},{l['y1']:.3f});")
        if l["target"]:
            out.append(bar_link(l["target"], -half, l["y0"], half, l["y1"]))
        # The right side sits farther out to leave room for the year labels.
        reach = 0.65 if s_ > 0 else 0.45
        bx, lx = (half + 0.025) * s_, reach * s_
        out.append(f"\\draw[black!30] ({bx:.3f},{l['want']:.3f}) -- ({(reach - 0.10) * s_:.3f},{l['at']:.3f}) -- ({lx - 0.02 * s_:.3f},{l['at']:.3f});")
        text = l["text"] if not l["target"] else f"\\hyperref[{l['target']}]{{\\begin{{tabular}}{{@{{}}{'r' if s_ < 0 else 'l'}@{{}}}}{l['text']}\\end{{tabular}}}}"
        if not l["target"]:
            text = f"\\begin{{tabular}}{{@{{}}{'r' if s_ < 0 else 'l'}@{{}}}}{l['text']}\\end{{tabular}}"
        out.append(f"\\node[anchor={'east' if s_ < 0 else 'west'},inner sep=0pt] at ({lx:.3f},{l['at']:.3f}) {{\\hypersetup{{linkcolor=black}}\\renewcommand{{\\arraystretch}}{{0.85}}{text}}};")
    # Ticks across the bar: a wide one at every January 1st, and optionally a
    # narrower one at every month boundary. Years are labeled every five, off the bar.
    for year in range(bottom, top + 1):
        if MONTH_TICKS and year < top:
            for month in range(1, 12):
                ty = y(year + month / 12)
                out.append(f"\\draw[black!25,line width=0.3pt] (-0.10,{ty:.3f}) -- (0.10,{ty:.3f});")
        ty = y(year)
        out.append(f"\\draw[black!55,line width=0.6pt] (-0.125,{ty:.3f}) -- (0.125,{ty:.3f});")
        if year % 5 == 0:
            out.append(f"\\node[black!60,inner sep=1pt,anchor=west,font={{\\fontsize{{10}}{{11}}\\selectfont}}] at (0.14,{ty:.3f}) {{{year}}};")
    out.append("\\end{tikzpicture}")
    return "\n".join(out)


def logo_raster(path: Path) -> Path:
    """The logo as a picture ImageMagick can measure: the file itself, or for
    an SVG a 1600-pixel-wide rendering of it, cached in out/logos."""
    path = path.resolve()
    if path.suffix.lower() != ".svg":
        return path
    target = ROOT / "out" / "logos" / f"{path.stem}-raw.png"
    target.parent.mkdir(parents=True, exist_ok=True)
    if not (target.exists() and target.stat().st_mtime >= path.stat().st_mtime):
        subprocess.run(["rsvg-convert", "-w", "1600", "-o", str(target), str(path)], check=True)
    return target


def ink_box(path: Path) -> tuple[int, int, int, int, int, int]:
    """The box around everything in the logo that isn't white or transparent,
    as (x, y, width, height) in pixels, followed by the picture's full width
    and height."""
    raster = logo_raster(path)
    out = subprocess.run(["magick", str(raster), "-background", "white", "-alpha", "remove",
                          "-fuzz", "3%", "-format", "%@ %w %h", "info:"],
                         check=True, capture_output=True, text=True).stdout.split()
    w, h, x, y = map(int, re.fullmatch(r"(\d+)x(\d+)\+(\d+)\+(\d+)", out[0]).groups())
    return x, y, w, h, int(out[1]), int(out[2])


def logo_trimmed(path: Path) -> tuple[Path, float]:
    """The logo cropped to its visible ink, so blank margins in the source file
    don't change how big it looks, and its width-to-height ratio. Cached in
    out/logos and redone only when the source changes."""
    path = path.resolve()
    target = ROOT / "out" / "logos" / f"{path.stem}-trim.png"
    target.parent.mkdir(parents=True, exist_ok=True)
    x, y, w, h, _, _ = ink_box(path)
    if not (target.exists() and target.stat().st_mtime >= path.stat().st_mtime):
        subprocess.run(["magick", str(logo_raster(path)), "-crop", f"{w}x{h}+{x}+{y}", "+repage",
                        str(target)], check=True)
    return target, w / h


def logo_glow(path: Path, radius: float, shown_height: float) -> tuple[Path, float]:
    """A soft white halo in the shape of the logo's ink, to sit behind the
    logo so it stands out from whatever it overlaps. `radius` is how far the
    glow spreads, in inches, with the logo shown_height inches tall. Returns
    the halo picture and the height it must be shown at: it is the cropped
    logo plus a margin to hold the spread."""
    trimmed, _ = logo_trimmed(path)
    _, h = map(int, subprocess.run(["magick", "identify", "-format", "%w %h", str(trimmed)],
                                   check=True, capture_output=True, text=True).stdout.split())
    pad = max(1, round(radius * h / shown_height))   # the spread, in picture pixels
    target = ROOT / "out" / "logos" / f"{Path(path).stem}-glow.png"
    subprocess.run(["magick", str(trimmed), "-bordercolor", "none", "-border", str(pad * 2),
                    "-alpha", "extract", "-blur", f"0x{pad * 0.6:.2f}", "-evaluate", "multiply", "4",
                    "-background", "white", "-alpha", "shape", str(target)], check=True)
    return target, shown_height * (h + 4 * pad) / h


def timeline_tikz_narrow(jobs: list, height: float = 8.33, label_w: float = 1.5, link: bool = False,
                        mirror: bool = False, logos: dict | None = None, shift: dict | None = None,
                        glow: dict | None = None) -> str:
    """A compact timeline no more than 2 inches wide: the bar on the right,
    every employer's logo on its left (or, mirrored, the bar on the left and
    the logos left-aligned after it, the years on the bar's left), newest at the top, each aimed at the
    middle of its stretch of the bar. `logos` (from a timeline logos file)
    picks a different logo for a job, keyed by the job file's name.

    The logos are sized so their lettering comes out the same height, from the
    measurements in each logo's sizing file (tools/logo_sizing.py). That one
    letter height is the largest that keeps every logo within LABEL_W. Labels
    are not spread apart, so they may overlap. `shift` moves a job's logo by
    hand, `{job: {x, y}}` in inches, right and up, and its connector follows.
    `glow` puts a white halo behind a job's logo, `{job: spread}` in inches.
    Both are keyed by the job file's name."""
    import logo_sizing  # here, since it imports this module
    logos, shift, glow = logos or {}, shift or {}, glow or {}
    LABEL_W = label_w  # the widest a logo may be, in inches
    first = min(when(j["start"]) for j in jobs)
    last = max(when(j["end"], True) if j.get("end") else 2027 for j in jobs)
    top, bottom = int(last) + 1, int(first)
    y = lambda t: (t - bottom) / (top - bottom) * height
    d = 1 if mirror else -1  # which way from the bar the logos run
    half, edge = 0.05, d * 0.12  # bar half-width, and the logos' edge nearest the bar (inches)
    labels = []
    for job in sorted(jobs, key=lambda j: j["start"]):
        start = when(job["start"])
        end = when(job["end"], True) if job.get("end") else last
        l = {"want": (y(start) + y(end)) / 2, "y0": y(start), "y1": y(end), "job": job}
        logo = timeline_logo(job, logos)
        if logo:
            l["file"], l["aspect"] = logo_trimmed(ROOT / logo)
            measured = logo_sizing.measure((ROOT / logo).resolve())
            if measured is None:
                print(f"warning: {logo} has no sizing file; guessing its letters fill half its height",
                      file=sys.stderr)
                measured = (0.5, 0.5)
            l["letters"], l["center"] = measured
        labels.append(l)
    # Logo height per inch of letter height is 1 / letters; its width is that times aspect.
    sized = [l for l in labels if "file" in l]
    letter_h = min(LABEL_W * l["letters"] / l["aspect"] for l in sized) if sized else 0.1
    out = ["\\begin{tikzpicture}[x=1in,y=1in,font=\\scriptsize]",
           f"\\draw[black!30,line width=0.6pt] (0,0) -- (0,{height:.3f});"]
    # The bar and its ticks first, so the logos are drawn over them.
    for i, l in enumerate(labels):
        out.append(f"\\fill[{'blue!55' if i % 2 else 'blue!25'}] ({-half:.3f},{l['y0']:.3f}) rectangle ({half:.3f},{l['y1']:.3f});")
        if link:
            out.append(bar_link(slug(l["job"]["company"]), -half, l["y0"], half, l["y1"]))
    for year in range(bottom, top + 1):
        ty = y(year)
        out.append(f"\\draw[black!55,line width=0.5pt] (-0.08,{ty:.3f}) -- (0.08,{ty:.3f});")
        if year % 5 == 0:
            out.append(f"\\node[black!60,inner sep=0pt,anchor={'east' if mirror else 'west'},font={{\\fontsize{{7}}{{8}}\\selectfont}}] at ({-d * 0.1:.3f},{ty:.3f}) {{{year}}};")
    for l in labels:
        moved = shift.get(l["job"]["id"], {})
        dx, dy = moved.get("x", 0), moved.get("y", 0)
        x, at = edge + dx, l["want"] + dy
        bend = f" -- ({edge - d * 0.03:.3f},{at:.3f})" if dy else ""
        if d * x - 0.03 > half:  # a logo shifted onto the bar needs no connector
            out.append(f"\\draw[black!30] ({d * (half + 0.01):.3f},{l['want']:.3f}) -- ({edge - d * 0.03:.3f},{l['want']:.3f})"
                       f"{bend} -- ({x - d * 0.03:.3f},{at:.3f});")
        if "file" in l:
            h = letter_h / l["letters"]
            if d * (x + d * h * l["aspect"]) > d * edge + LABEL_W + 0.005:
                print(f"warning: {l['job']['company']}'s timeline shift pushes it past the 2-inch width",
                      file=sys.stderr)
            # Place the logo so the center of its letters is level with the connector.
            picture = f"\\includegraphics[height={h:.3f}in]{{{l['file']}}}"
            if link:
                picture = f"\\hyperref[{slug(l['job']['company'])}]{{{picture}}}"
            spread = glow.get(l["job"]["id"])
            if spread:
                # The halo goes down first, centered on where the logo will sit.
                halo, halo_h = logo_glow(ROOT / timeline_logo(l["job"], logos), spread, h)
                out.append(f"\\node[inner sep=0pt] at ({x + d * h * l['aspect'] / 2:.3f},{at + l['center'] * h - h / 2:.3f}) "
                           f"{{\\includegraphics[height={halo_h:.3f}in]{{{halo}}}}};")
            out.append(f"\\node[anchor=north {'west' if mirror else 'east'},inner sep=0pt] at ({x:.3f},{at + l['center'] * h:.3f}) {{{picture}}};")
        else:
            out.append(f"\\node[anchor={'west' if mirror else 'east'},inner sep=0pt,font={{\\fontsize{{8}}{{9}}\\selectfont}}] "
                       f"at ({x:.3f},{at:.3f}) {{{tex(l['job']['company'])}}};")
    out.append("\\end{tikzpicture}")
    return "\n".join(out)


def timeline(jobs: list, link: bool, logos: dict) -> list[str]:
    """The timeline for the PDF, drawn up under the section heading so the
    axis runs margin to margin."""
    return ["```{=latex}", "\\vspace*{-0.30in}\\par\\noindent\\makebox[\\linewidth]{",
            timeline_tikz(jobs, link, logos=logos), "}", "```", ""]


def timeline_image(jobs: list, name: str, logos: dict, narrow: bool = False) -> Path:
    """The timeline as a picture, for the Word and markdown versions, named
    after what it shows (`name`, the timeline block's name), not after the
    resume it goes in: every resume with the same timeline shares one
    picture. Drawn on its own page with LaTeX, then saved as a PNG, and as an
    SVG too when pdftocairo is installed. Redrawn only when the drawing
    changes."""
    out = ROOT / "out"
    out.mkdir(exist_ok=True)
    if narrow:
        name += "-narrow"
    tex_file, pdf, png, svg = (out / f"{name}.{ext}" for ext in ("tex", "pdf", "png", "svg"))
    source = "\n".join([
        f"\\documentclass[border={1 if narrow else 6}pt]{{standalone}}",
        "\\usepackage{fontspec}\\setmainfont{DejaVu Sans}",
        "\\usepackage{graphicx}\\usepackage{tikz}\\usepackage[hidelinks]{hyperref}",
        "\\begin{document}", timeline_tikz_narrow(jobs, logos=logos) if narrow else timeline_tikz(jobs, False, logos=logos),
        "\\end{document}", ""])
    want_svg = bool(shutil.which("pdftocairo"))
    picture = svg if want_svg else png
    if tex_file.exists() and tex_file.read_text() == source and png.exists() and picture.exists():
        return picture
    tex_file.write_text(source)
    subprocess.run(["xelatex", "-interaction=batchmode", tex_file.name], cwd=out, check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if shutil.which("pdftoppm"):
        cmd = ["pdftoppm", "-png", "-r", "300", "-singlefile", str(pdf), str(png.with_suffix(""))]
    elif shutil.which("sips"):  # built into macOS
        cmd = ["sips", "-s", "format", "png", "-s", "dpiWidth", "300", "-s", "dpiHeight", "300",
               str(pdf), "--out", str(png)]
    else:
        raise SystemExit("the Word timeline needs pdftoppm or sips")
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    # Pandoc embeds an SVG in Word with a PNG backup of its own (made with
    # rsvg-convert), so the SVG is used wherever one can be made.
    if want_svg:
        subprocess.run(["pdftocairo", "-svg", str(pdf), str(svg)], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return picture


def logo_file(path: Path) -> Path:
    """LaTeX places PDF, PNG and JPG images. Anything else is converted once,
    into out/logos, and redone only when the source changes: an SVG to PDF, so
    it stays sharp, and any other image (GIF, WebP, BMP, TIFF) to PNG."""
    path = path.resolve()
    if path.suffix.lower() in (".pdf", ".png", ".jpg", ".jpeg"):
        return path
    vector = path.suffix.lower() == ".svg"
    target = ROOT / "out" / "logos" / f"{path.stem}.{'pdf' if vector else 'png'}"
    if target.exists() and target.stat().st_mtime >= path.stat().st_mtime:
        return target
    target.parent.mkdir(parents=True, exist_ok=True)
    if vector:
        inkscape = shutil.which("inkscape") or next(
            (a for a in ["/Applications/Inkscape.app/Contents/MacOS/inkscape"] if Path(a).exists()), None)
        if shutil.which("rsvg-convert"):
            cmd = ["rsvg-convert", "-f", "pdf", "-o", str(target), str(path)]
        elif inkscape:
            cmd = [inkscape, str(path), "--export-type=pdf", f"--export-filename={target}"]
        else:
            raise SystemExit(f"{path.name}: converting an SVG logo needs rsvg-convert or Inkscape")
    elif shutil.which("sips"):  # built into macOS
        cmd = ["sips", "-s", "format", "png", str(path), "--out", str(target)]
    elif shutil.which("magick") or shutil.which("convert"):
        cmd = [shutil.which("magick") or shutil.which("convert"), str(path), str(target)]
    else:
        raise SystemExit(f"{path.name}: converting this logo to PNG needs sips or ImageMagick")
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return target


def thumbnail(path: Path, pixels: int = 400) -> Path:
    """A small copy of a large image, made once into out/thumbs and redone only
    when the image changes, so the PDF doesn't carry megabytes per picture."""
    path = path.resolve()
    target = ROOT / "out" / "thumbs" / f"{path.parent.parent.name}-{path.stem}.png"
    if target.exists() and target.stat().st_mtime >= path.stat().st_mtime:
        return target
    target.parent.mkdir(parents=True, exist_ok=True)
    if shutil.which("sips"):  # built into macOS
        cmd = ["sips", "-Z", str(pixels), "-s", "format", "png", str(path), "--out", str(target)]
    elif shutil.which("magick") or shutil.which("convert"):
        cmd = [shutil.which("magick") or shutil.which("convert"), str(path), "-resize", f"{pixels}x{pixels}", str(target)]
    else:
        raise SystemExit(f"{path.name}: making a thumbnail needs sips or ImageMagick")
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return target


def word_projects(rows: list) -> list[str]:
    """The personal projects for Word: a borderless two-column table with each
    project's picture on the left and its name and tagline on the right. The
    pictures are reference images so the table's columns stay narrow."""
    text_width = 64
    left, right = "-" * 12, "-" * (text_width + 2)
    rule = f"+{left}+{right}+"
    out = ["::: {.word-only}", "", rule]
    refs = []
    for i, (thumb, name, tagline) in enumerate(rows, 1):
        picture = f"![][p{i}]" if thumb else ""
        if thumb:
            refs.append(f"[p{i}]: {thumb} {{width=0.9in}}")
        # Links become reference links too, so a long address can't overflow a cell.
        def to_ref(m, i=i):
            refs.append(f"[u{i}]: {m.group(2)}")
            return f"[{m.group(1)}][u{i}]"
        tagline = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", to_ref, tagline)
        lines = [f"**{name}**", ""] + textwrap.wrap(tagline, text_width, break_long_words=False,
                                                    break_on_hyphens=False)
        for j, line in enumerate(lines):
            cell = picture if j == 0 else ""
            out.append(f"| {cell:<10} | {line:<{text_width}} |")
        out.append(rule)
    return out + [""] + refs + ["", ":::", ""]


def employer_tab(job: dict) -> list[str]:
    """The employer as a gray card: when, then who and where, what they do,
    and how I worked there."""
    name = job.get("full_name", job["company"])
    where = f" [in {job['office']}]{{.small}}" if job.get("office") else ""
    logo = f' logo="{logo_file(ROOT / job["logo"])}"' if job.get("logo") else ""
    dates = span(job["start"], job.get("end"))
    terms = ""
    if job.get("engagement"):
        terms = job["engagement"] + (f" ({job['work_style']})" if job.get("work_style") else "")
    # When and how I worked there share one quiet line above the name.
    top = ["::: {.tab-dates}", f"{dates} · {terms}" if terms else dates, ":::", ""]
    out = [f"::: {{.employer-tab{logo}}}"] + top + [f"[]{{#{slug(job['company'])}}}**{name}**{where}", ""]
    if job.get("company_summary"):
        out += ["::: {.tab-summary}", job["company_summary"], ":::", ""]
    return out + [":::", ""]


def role(job: dict) -> str:
    """Where I started and where I ended, or the one title I held."""
    titles = job.get("titles", [])
    if not titles:
        return ""
    return titles[0] if len(titles) == 1 else f"{titles[0]} → {titles[-1]}"


def work_entry(job: dict, show_responsibilities: bool) -> list[str]:
    """Everything I did at one employer: for each project, oldest first (with
    dates when there is more than one), my role and the product, what the team
    did and what I did; then what I accomplished and the technologies I used."""
    projects = list(reversed(projects_of(job)))
    gap = ["```{=latex}", "\\vspace{4pt}", "```", ""]
    out = ["::: {.project-entry}"]
    for i, project in enumerate(projects):
        out += gap if i else []
        dates = f" [{span(project['start'], project.get('end'))}]{{.dates}}" if len(projects) > 1 else ""
        # "{role} for {product}": the project's own role, else the job's.
        title = project.get("role") or role(job)
        lead = f"[{title}]{{.role}} [for]{{.for}} " if title else ""
        out += [f"[]{{#{slug(job['company'], project['name'])}}}{lead}**{project['name']}**{dates}", ""]
        if project.get("summary"):
            out += [project["summary"], ""]
        if project.get("responsibilities_distilled"):
            out += [f"*{project['responsibilities_distilled']}*", ""]
        # The full list shows only while the job files are being filled in; the
        # work-history block turns it off with show_responsibilities = false.
        if project.get("responsibilities") and show_responsibilities:
            out += ["*Responsibilities:*", ""] + [f"- {r}" for r in project["responsibilities"]] + [""]
    if job.get("accomplishments"):
        out += [f"- {a}" for a in job["accomplishments"]] + [""]
    if job.get("technologies"):
        out += ["::: {.detail-tech}", ", ".join(job["technologies"]), ":::", ""]
    return out + [":::", ""]


def grid_table(header: list, rows: list, widths: list) -> list:
    """A pandoc grid table; a cell is a string (wrapped) or a list of lines."""
    def lines(cell, w):
        return cell if isinstance(cell, list) else (textwrap.wrap(cell, w, break_long_words=False, break_on_hyphens=False) or [""])

    def row(cells):
        cols = [lines(c, w) for c, w in zip(cells, widths)]
        height = max(len(c) for c in cols)
        return ["| " + " | ".join((c[i] if i < len(c) else "").ljust(w)
                                  for c, w in zip(cols, widths)) + " |"
                for i in range(height)]

    rule = lambda ch: "+" + "+".join(ch * (w + 2) for w in widths) + "+"
    out = [rule("-")] + row(header) + [rule("=")]
    for r in rows:
        out += row(r) + [rule("-")]
    return out

def sequence(values: list) -> str:
    """Distinct values in order, joined as a progression: 'A → B'."""
    out: list = []
    for v in values:
        if v and (not out or out[-1] != v):
            out.append(v)
    return " → ".join(out)


def unique(values: list) -> list:
    out: list = []
    for v in values:
        if v and v not in out:
            out.append(v)
    return out


def slug(*parts: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", " ".join(parts).lower()).strip("-")


def skill_blocks(parts: list) -> list[str]:
    """The markdown for some of the sections in skills.toml."""
    out: list[str] = []
    # Each section is a set of boxes; the PDF lays them out in 1 to 4 columns.
    for part in parts:
        style = f" .{part['style']}" if part.get("style") else ""
        level = part.get("level", 2)
        if level not in (2, 3, 4):
            raise SystemExit(f"level must be 2 to 4 in section '{part['title']}'")
        pitched = " {.pitched}" if part.get("pitch") else ""
        out += [f"{'#' * level} {part['title']}{pitched}", ""]
        if part.get("pitch"):
            out += [" ".join(part["pitch"].split()), ""]
        if not part.get("groups"):
            continue
        if part.get("items") == "inline":
            # A plain list: one line per group, label then its items.
            for group in part["groups"]:
                items = group.get("current", []) + [f"*{s}*" for s in group.get("earlier", [])]
                out += [f"- **{group['label']}**: " + ", ".join(items)]
            out += [""]
            continue
        columns = part.get("columns", 3)
        if columns not in (1, 2, 3, 4):
            raise SystemExit(f"columns must be 1 to 4 in section '{part['title']}'")
        after = " .after-pitch" if part.get("pitch") else ""
        out += [f"::: {{.skill-groups{style}{after} columns={columns}}}", ""]
        for group in part["groups"]:
            out += [f"::: {{.skill-group{style}}}", f"**{group['label']}**", ""]
            items = group.get("current", []) + [f"*{s}*" for s in group.get("earlier", [])]
            if part.get("style") == "ai":
                for s in items:
                    out += [s, ""]
            else:
                out += [f"- {s}" for s in items]
            out += ["", ":::", ""]
        out += [":::", ""]
    return out


# --- Build files -------------------------------------------------------------
#
# A build file says what goes into one resume. Its keys:
#   output   the name the built files get, without an extension
#   formats  which of pdf, word and markdown to build
#   include  build files whose contents come first, in order (optional)
# and any number of blocks, each a table: [name] with a `type`, which picks
# the renderer, and that renderer's options. Every block also takes
# `display` (true unless set false) and `new_page`.
#
# Includes are plain transclusion: each included file is read, with its own
# includes first, then the including file's own content. A block takes its
# place in the resume where it is first defined; a later table of the same
# name only changes its options, replacing each option it sets. So a variant
# of a resume includes it and changes what it must: a short version, for
# instance, sets `display = false` on the blocks it leaves out.
#
# `output` and `formats` come only from the file being built; an included
# file's are ignored, so one build can never take over another's files. All
# paths are relative to the resume directory.

TOP_KEYS = {"output", "formats", "include"}
FORMATS = {"pdf", "word", "markdown"}


def load_build(path: Path) -> tuple[dict, dict]:
    """A build file with its includes resolved: its top-level settings, and
    its blocks by name, in the order they were first defined."""
    top: dict = {}
    blocks: dict = {}

    def visit(file: Path, stack: list):
        file = file.resolve()
        if file in stack:
            raise BuildError("include cycle: " + " -> ".join(shown(f) for f in stack + [file]))
        data = load(file)
        includes = data.get("include", [])
        if not isinstance(includes, list):
            raise BuildError(f"{shown(file)}: include must be a list of files")
        for inc in includes:
            if not (ROOT / inc).is_file():
                raise BuildError(f"{shown(file)}: includes {inc}, which does not exist")
            visit(ROOT / inc, stack + [file])
        for key, value in data.items():
            if key == "include":
                continue
            if key in TOP_KEYS:
                if not stack:  # only the file being built sets these
                    top[key] = value
            elif not isinstance(value, dict):
                raise BuildError(f"{shown(file)}: '{key}' is not a block; a block is a [{key}] table")
            elif key in blocks:
                blocks[key].update(value)
                blocks[key]["_set"].update({option: file for option in value})
            elif "type" not in value:
                raise BuildError(f"{shown(file)}: [{key}] has no type, and no earlier file defines it")
            else:
                blocks[key] = dict(value)
                blocks[key]["_from"], blocks[key]["_name"] = file, key
                # Which file set each option, for error messages.
                blocks[key]["_set"] = {option: file for option in value}

    visit(path, [])
    for key in ("output", "formats"):
        if key not in top:
            raise BuildError(f"{shown(path)}: no {key}")
    unknown = set(top["formats"]) - FORMATS
    if unknown:
        raise BuildError(f"{shown(path)}: unknown format {', '.join(sorted(unknown))}")
    return top, blocks


def prose(path: str) -> str:
    """A markdown file of prose, less any <!-- comments --> at its start."""
    text = (ROOT / path).read_text(encoding="utf-8") if (ROOT / path).exists() else None
    if text is None:
        raise BuildError(f"{path}: file not found")
    while text.lstrip().startswith("<!--"):
        text = text.lstrip()
        text = text[text.index("-->") + 3:].removeprefix("\n")
    return text


def displayed(block: dict) -> bool:
    return block.get("display", True)


class Context:
    """What every renderer may need: the resume's content, the build's
    settings, and facts about the whole document."""

    def __init__(self, top: dict, blocks: dict):
        self.main = load(ROOT / "resume.toml")
        self.jobs = []
        for j in self.main["jobs"]:
            job = load(ROOT / j)
            job["id"] = Path(j).stem
            self.jobs.append(job)
        self.output = top["output"]
        self.formats = top["formats"]
        self.blocks = blocks
        types = {b["type"] for b in blocks.values() if displayed(b)}
        # Dates and logos link to the work history only if the resume has one.
        self.links = "work-history" in types
        self.has_timeline = "timeline" in types

    def content(self, key: str) -> dict:
        return load(ROOT / self.main[key])


def heading(block: dict, default_level: int = 2, pitched: bool = False) -> list[str]:
    if not block.get("heading"):
        return []
    level = block.get("level", default_level)
    return [f"{'#' * level} {block['heading']}{' {.pitched}' if pitched else ''}", ""]


def r_masthead(block: dict, ctx: Context) -> list[str]:
    contact = ctx.content("contact")
    attrs = " ".join(f'{k}="{contact[k]}"' for k in ("name", "phone", "email", "website", "linkedin")
                     if contact.get(k))
    return [f"::: {{.masthead {attrs}}}", f"# {contact['name']}", "",
            " · ".join(contact[k] for k in ("phone", "email", "linkedin", "website") if contact.get(k)),
            ":::", ""]


def r_text(block: dict, ctx: Context) -> list[str]:
    return heading(block) + [prose(block["file"]), ""]


def r_skill_groups(block: dict, ctx: Context) -> list[str]:
    part = {"title": block.get("heading", ""), "level": block.get("level", 2),
            "style": block.get("style"), "items": block.get("items"),
            "columns": block.get("columns", 3)}
    if block.get("pitch"):
        part["pitch"] = prose(block["pitch"])
    if block.get("groups"):
        part["groups"] = ctx.content(block["content"])[block["groups"]]
    return skill_blocks([part])


def r_timeline(block: dict, ctx: Context) -> list[str]:
    logos = load(ROOT / block["logos"]) if block.get("logos") else {}
    out = heading(block) + timeline(ctx.jobs, ctx.links, logos)
    if "word" in ctx.formats or "markdown" in ctx.formats:
        picture = timeline_image(ctx.jobs, block["_name"], logos).relative_to(ROOT)
        timeline_image(ctx.jobs, block["_name"], logos, narrow=True)  # a spare, not placed in the document
        out += ["::: {.word-only}", f"![]({picture}){{width=6.5in}}", ":::", ""]
    if "markdown" in ctx.formats and block.get("published_url"):
        # The markdown version shows the published picture, by its web address.
        out += ["::: {.markdown-only}", f"![{block.get('heading', '')}]({block['published_url']})", ":::", ""]
    return out


def narrow_tikz(block: dict, ctx: Context) -> str:
    """The narrow timeline's drawing, for a column to hold."""
    logos = load(ROOT / block["logos"]) if block.get("logos") else {}
    return timeline_tikz_narrow(ctx.jobs, height=block.get("height", 8.33),
                                label_w=block.get("logo_width", 1.5), link=ctx.links,
                                mirror=block.get("mirror", False), logos=logos,
                                shift=block.get("shift"), glow=block.get("glow"))


def r_job_cards(block: dict, ctx: Context) -> list[str]:
    """One card per job: who, when, my title, and the projects. Where the
    timeline already shows the jobs (the PDF), the cards are left out; where
    the work history carries them in text (Word and markdown), they are too."""
    columns = block.get("columns", 1)
    if columns not in (1, 2, 3, 4):
        raise BuildError("job-cards columns must be 1 to 4")
    hide = " .not-in-pdf" if ctx.has_timeline else ""
    hide += " .not-in-plain" if ctx.links else ""
    out = [f"::: {{.project-cards{hide} columns={columns}}}", ""]
    for job in ctx.jobs:
        projects = projects_of(job)
        target = slug(job["company"])
        dates = span(job["start"], job.get("end"))
        if ctx.links:
            dates = f"[{dates}](#{target})"
        out += ["::: {.project-card .employer}",
                f"**{job['company']}** [{dates}]{{.dates}}", ""]
        if role(job):
            out += [role(job), ""]
        for project in projects:
            line = project["name"]
            if len(projects) > 1:
                pdates = span(project["start"], project.get("end"))
                if ctx.links:
                    pdates = f"[{pdates}](#{slug(job['company'], project['name'])})"
                line += f" [{pdates}]{{.dates}}"
            out += [line, ""]
        out += [":::", ""]
    return out + [":::", ""]


def r_work_history(block: dict, ctx: Context) -> list[str]:
    out = heading(block)
    for job in ctx.jobs:
        out += employer_tab(job) + work_entry(job, block.get("show_responsibilities", True))
    return out


def r_personal_projects(block: dict, ctx: Context) -> list[str]:
    personal = ctx.content("independent_work")
    pitch = " ".join(prose(block["pitch"]).split()) if block.get("pitch") else ""
    out = heading(block, pitched=bool(pitch))
    if pitch:
        out += [pitch, ""]
    columns = block.get("columns", 1)
    if columns not in (1, 2, 3, 4):
        raise BuildError("personal-projects columns must be 1 to 4")
    after = " .after-pitch" if pitch else ""
    out += [f"::: {{.project-cards .not-in-plain{after} columns={columns}}}", ""]
    word_rows, md_rows = [], []
    for project in personal["projects"]:
        # One word of the tagline, marked <link>like this</link>, links to
        # the project's own page on the web.
        tagline = project["tagline"]
        if project.get("page"):
            if "<link>" not in tagline:
                print(f"warning: no <link> word in the tagline of {project['name']!r}", file=sys.stderr)
            tagline = re.sub(r"<link>(.*?)</link>", lambda m: f"[{m.group(1)}]({project['page']})", tagline)
        else:
            tagline = re.sub(r"</?link>", "", tagline)
        thumb = thumbnail(ROOT / project["image"]) if project.get("image") else None
        image = f' image="{thumb}"' if thumb else ""
        out += [f"::: {{.project-card{image}}}",
                f"**{project['name']}**", "",
                tagline, ":::", ""]
        word_rows.append((thumb, project["name"], tagline))
        # The markdown version shows the project page's own picture, by its web address.
        image = Path(project.get("image", ""))
        if project.get("page") and image.parent.name == "img":
            md_rows.append((f"{project['page']}img/{image.name}", project["name"], tagline))
        else:
            md_rows.append((None, project["name"], tagline))
    out += [":::", ""]
    out += word_projects(word_rows)
    out += ["::: {.markdown-only}", ""]
    for url, name, text in md_rows:
        if url:
            # Raw HTML, because markdown has no way to size a picture.
            out += ["```{=html}", f'<img src="{url}" alt="{name}" width="200">', "```", ""]
        out += [f"**{name}**", "", text, ""]
    return out + [":::", ""]


def r_education(block: dict, ctx: Context) -> list[str]:
    out = heading(block)
    for entry in ctx.content("education")["education"]:
        where = f", {entry['location']}" if entry.get("location") else ""
        out.append(f"- **{entry['school']}**{where}: {entry['study']} ({entry['when']})")
        for course in entry.get("courses", []):
            out.append(f"  - {course}")
    return out + [""]


def r_columns(block: dict, ctx: Context) -> list[str]:
    """Two columns, for the PDF: on the left, drawings (the narrow timeline),
    hung from the top; on the right, ordinary blocks. `left_width` must match
    what the left holds; `gutter` is the space between, both in inches."""
    width, gutter = block["left_width"], block.get("gutter", 0.3)
    left = []
    for name in block.get("left", []):
        child = ctx.blocks[name]
        if child["type"] not in DRAWINGS:
            raise BuildError(f"[{name}] is a {child['type']} block; the left column holds only "
                             + ", ".join(sorted(DRAWINGS)))
        if displayed(child):
            left.append(DRAWINGS[child["type"]](child, ctx))
    out = ["```{=latex}", f"\\vspace{{-4pt}}\\noindent\\begin{{minipage}}[t]{{{width}in}}",
           f"\\makebox[{width}in][l]{{\\raisebox{{-\\height}}{{", "\n".join(left), "}}",
           f"\\end{{minipage}}\\hspace{{{gutter}in}}\\begin{{minipage}}[t]{{\\dimexpr\\linewidth-{width + gutter}in\\relax}}\\setlength{{\\parskip}}{{5pt}}",
           "```", ""]
    for name in block.get("right", []):
        if displayed(ctx.blocks[name]):
            out += render_block(name, ctx)
    return out + ["```{=latex}", "\\end{minipage}", "```", ""]


# Each block type: its renderer, and the options it takes besides `type` and
# `new_page`, which every block takes.
RENDERERS = {
    "masthead": (r_masthead, set()),
    "text": (r_text, {"heading", "level", "file"}),
    "skill-groups": (r_skill_groups, {"heading", "level", "pitch", "style", "items", "columns",
                                      "content", "groups", "check_backing"}),
    "timeline": (r_timeline, {"heading", "logos", "published_url"}),
    "timeline-narrow": (None, {"logos", "logo_width", "height", "mirror", "shift", "glow"}),
    "job-cards": (r_job_cards, {"columns"}),
    "work-history": (r_work_history, {"heading", "show_responsibilities"}),
    "personal-projects": (r_personal_projects, {"heading", "pitch", "columns"}),
    "education": (r_education, {"heading"}),
    "columns": (r_columns, {"left", "right", "left_width", "gutter"}),
}
# Block types that draw a picture a column can hold, rather than markdown.
DRAWINGS = {"timeline-narrow": narrow_tikz}
REQUIRED = {"text": {"file"}, "columns": {"left_width"}}


def check_blocks(blocks: dict) -> list[str]:
    """Errors in the blocks' types and options, and the names of the blocks
    that sit in the resume's main flow, in order: every block except those a
    columns block places."""
    placed: dict = {}
    for name, block in blocks.items():
        where = shown(block["_from"])
        if block["type"] not in RENDERERS:
            raise BuildError(f"{where}: [{name}] has unknown type {block['type']!r}")
        allowed = RENDERERS[block["type"]][1] | {"type", "new_page", "display"}
        set_in = lambda option: shown(block["_set"].get(option, block["_from"]))
        for option in block:
            if option not in allowed and not option.startswith("_"):
                raise BuildError(f"{set_in(option)}: [{name}] has unknown option {option!r} for a {block['type']} block")
        for option in ("display", "new_page"):
            if option in block and not isinstance(block[option], bool):
                raise BuildError(f"{set_in(option)}: [{name}] {option} must be true or false")
        for option in REQUIRED.get(block["type"], ()):
            if option not in block:
                raise BuildError(f"{where}: [{name}] needs {option!r}")
        if block.get("groups") and not block.get("content"):
            raise BuildError(f"{where}: [{name}] names groups but no content file to take them from")
        for side in ("left", "right"):
            for child in block.get(side, []) if block["type"] == "columns" else []:
                if child not in blocks:
                    raise BuildError(f"{where}: [{name}] places [{child}], which no file defines")
                if child in placed:
                    raise BuildError(f"{where}: [{child}] is placed by both [{placed[child]}] and [{name}]")
                placed[child] = name
    for name, block in blocks.items():
        if RENDERERS[block["type"]][0] is None and name not in placed:
            raise BuildError(f"{shown(block['_from'])}: [{name}] is a {block['type']} block, "
                             "which only a column can hold")
    return [n for n in blocks if n not in placed and displayed(blocks[n])]


def render_block(name: str, ctx: Context) -> list[str]:
    block = ctx.blocks[name]
    out = ["```{=latex}", "\\clearpage", "```", ""] if block.get("new_page") else []
    return out + RENDERERS[block["type"]][0](block, ctx)


def render(build_file: Path) -> str:
    top, blocks = load_build(build_file)
    flow = check_blocks(blocks)
    ctx = Context(top, blocks)
    for skill in unbacked_skills(ctx):
        print(f"warning: no job or project backs the skill {skill!r}", file=sys.stderr)
    out: list[str] = []
    for name in flow:
        out += render_block(name, ctx)
    return "\n".join(out).rstrip() + "\n"


def unbacked_skills(ctx: Context) -> list[str]:
    """Skills shown by a displayed skill-groups block that checks backing (the default)
    and that appear in no job, project, or education file."""
    sources = [ROOT / p for p in ctx.main["jobs"]]
    sources += [ROOT / ctx.main["independent_work"], ROOT / ctx.main["education"]]
    text = "\n".join(p.read_text() for p in sources).lower()
    missing = []
    for block in ctx.blocks.values():
        if (block["type"] != "skill-groups" or not displayed(block) or not block.get("groups")
                or not block.get("check_backing", True)):
            continue
        for group in ctx.content(block["content"])[block["groups"]]:
            for entry in group.get("current", []) + group.get("earlier", []):
                # A parenthetical explains the entry; only the text before it is checked.
                m = re.fullmatch(r"(.*?) \((.*)\)", entry)
                terms = [m.group(1)] if m else [entry]
                for skill in terms:
                    pattern = r"(?<![a-z])" + re.escape(skill.lower()) + r"(?![a-z])"
                    if not re.search(pattern, text) and entry not in missing:
                        missing.append(entry)
    return missing


def main(argv: list[str]) -> int:
    args = argv[1:]
    describe = args[:1] == ["--describe"]
    if describe:
        args = args[1:]
    if len(args) != 1:
        print(__doc__, file=sys.stderr)
        return 2
    try:
        if describe:
            top, _ = load_build(Path(args[0]))
            print(top["output"], *top["formats"])
        else:
            sys.stdout.write(render(Path(args[0])))
    except BuildError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    except KeyError as e:
        # Almost always a field a data file should have and doesn't.
        where = traceback.extract_tb(e.__traceback__)[-1]
        print(f"error: a data file is missing the field {e.args[0]!r}, needed at "
              f"{shown(Path(where.filename))}:{where.lineno}: {where.line}", file=sys.stderr)
        return 1
    except subprocess.CalledProcessError as e:
        print(f"error: a helper command failed (exit {e.returncode}): {' '.join(map(str, e.cmd))}",
              file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

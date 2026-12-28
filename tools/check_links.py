#!/usr/bin/env python3
"""Check where every internal link in a PDF lands.

    python3 tools/check_links.py out/ai-evals.pdf [page ...]

For each link on the given pages (all pages by default), prints where the link
sits, the page it jumps to, and the first line of text at the spot it jumps to.
Exits 1 if any link points to a destination the PDF does not define. Reads the
PDF with `qpdf --json` and the text with `pdftotext -bbox-layout`.
"""
import html
import json
import re
import subprocess
import sys


def text_lines(path: str) -> dict[int, list[tuple[float, str]]]:
    """Each page's lines of text, as (top, text) measured in points from the
    top of the page."""
    xml = subprocess.run(["pdftotext", "-bbox-layout", path, "-"], check=True,
                         capture_output=True, text=True).stdout
    pages = {}
    for n, page in enumerate(re.findall(r"<page .*?</page>", xml, re.S), 1):
        lines = []
        for top, body in re.findall(r'<line xMin="[\d.]+" yMin="([\d.]+)".*?>(.*?)</line>', page, re.S):
            words = re.findall(r"<word [^>]*>(.*?)</word>", body)
            lines.append((float(top), html.unescape(" ".join(words))))
        pages[n] = sorted(lines)
    return pages


def main(path: str, pages: set[int]) -> int:
    doc = json.loads(subprocess.run(["qpdf", "--json", path], check=True,
                                    capture_output=True, text=True).stdout)
    objs = doc["qpdf"][1]
    obj = lambda ref: objs.get(f"obj:{ref}", {}).get("value")
    page_refs = [p["object"] for p in doc["pages"]]
    page_no = {ref: i + 1 for i, ref in enumerate(page_refs)}

    def media_height(ref):
        """A page's height, from its own MediaBox or the one it inherits."""
        node = obj(ref)
        while "/MediaBox" not in node:
            node = obj(node["/Parent"])
        return node["/MediaBox"][3]

    height = {ref: media_height(ref) for ref in page_refs}

    # Named destinations, from the /Dests name tree under the catalog's /Names:
    # name -> (page, distance from the top of the page in points).
    dests = {}
    catalog = obj(objs["trailer"]["value"]["/Root"])

    def walk(node):
        node = obj(node) if isinstance(node, str) else node
        names = node.get("/Names", [])
        for name, dest in zip(names[::2], names[1::2]):
            dest = obj(dest) if isinstance(dest, str) and dest.endswith(" R") else dest
            if isinstance(dest, dict):
                dest = dest["/D"]
            page = dest[0]
            y = dest[3] if len(dest) > 3 and dest[3] is not None else height[page]
            dests[name.removeprefix("u:")] = (page_no.get(page), height[page] - y)
        for kid in node.get("/Kids", []):
            walk(kid)

    walk(obj(catalog["/Names"])["/Dests"])
    lines = text_lines(path)

    broken = 0
    for ref in page_refs:
        n = page_no[ref]
        if pages and n not in pages:
            continue
        annots = obj(ref).get("/Annots", [])
        annots = obj(annots) if isinstance(annots, str) else annots
        found = []
        for a in annots:
            a = obj(a)
            action = a.get("/A", {})
            action = obj(action) if isinstance(action, str) else action
            if a.get("/Subtype") != "/Link" or action.get("/S") != "/GoTo":
                continue
            x0, y0, x1, y1 = a["/Rect"]
            target = action["/D"].removeprefix("u:")
            if target not in dests:
                broken += 1
                found.append((height[ref] - y1, x0, f"{target}: MISSING"))
                continue
            page, top = dests[target]
            # The first line of text at or just below the destination.
            text = next((t for y, t in lines[page] if y >= top - 2), "")
            found.append((height[ref] - y1, x0, f"page {page}: {text}"))
        for top, x0, where in sorted(found):
            print(f"page {n}, {top:5.0f}pt down, {x0:5.0f}pt across -> {where}")
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], {int(p) for p in sys.argv[2:]}))

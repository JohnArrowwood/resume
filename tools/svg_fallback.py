#!/usr/bin/env python3
"""Give the PNG picture in a Word file an SVG version, the way Word itself does.

    python3 tools/svg_fallback.py out/john-arrowwood-resume-ai-labs-full.docx out/john-arrowwood-resume-ai-labs-full-timeline.svg

Pandoc is handed the PNG, so the picture works everywhere and pandoc never
needs an SVG converter of its own. Word's files keep a PNG as the picture and
the SVG as an extension that SVG-aware programs prefer; this adds the given SVG
to the file's one PNG picture that way.
"""
from __future__ import annotations

import re
import sys
import zipfile
from pathlib import Path

SVG_EXT = ('<a:extLst><a:ext uri="{96DAC541-7B7A-43D3-8B79-37D633B846F1}">'
           '<asvg:svgBlip xmlns:asvg="http://schemas.microsoft.com/office/drawing/2016/SVG/main" '
           'r:embed="%s"/></a:ext></a:extLst>')


def main(docx: Path, svg: Path) -> int:
    with zipfile.ZipFile(docx) as z:
        parts = {name: z.read(name) for name in z.namelist()}
    rels = parts["word/_rels/document.xml.rels"].decode()
    doc = parts["word/document.xml"].decode()
    types = parts["[Content_Types].xml"].decode()
    pngs = re.findall(r'<Relationship [^>]*Id="([^"]+)" Target="(media/[^"]+\.png)"', rels)
    if len(pngs) != 1:
        raise SystemExit(f"{docx}: expected one PNG picture, found {len(pngs)}")
    rid, target = pngs[0]
    svg_rid, svg_target = rid + "svg", target[:-4] + ".svg"
    parts["word/" + svg_target] = svg.read_bytes()
    rels = rels.replace("</Relationships>",
                        f'<Relationship Type="http://schemas.openxmlformats.org/officeDocument/2006/'
                        f'relationships/image" Id="{svg_rid}" Target="{svg_target}" /></Relationships>')
    doc, count = re.subn(rf'<a:blip r:embed="{rid}"\s*/>',
                         f'<a:blip r:embed="{rid}">{SVG_EXT % svg_rid}</a:blip>', doc)
    if count != 1:
        raise SystemExit(f"{docx}: couldn't find the picture that uses {target}")
    if 'Extension="svg"' not in types:
        types = types.replace("<Default ", '<Default Extension="svg" ContentType="image/svg+xml" /><Default ', 1)
    parts["word/_rels/document.xml.rels"] = rels.encode()
    parts["word/document.xml"] = doc.encode()
    parts["[Content_Types].xml"] = types.encode()
    with zipfile.ZipFile(docx, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in parts.items():
            z.writestr(name, data)
    return 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1]), Path(sys.argv[2])))

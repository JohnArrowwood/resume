#!/usr/bin/env python3
"""Make the reference document pandoc styles the Word version with.

    python3 tools/word_reference.py out/reference.docx

It is pandoc's own default reference document, plus a footer like the PDF's:
on every page after the first, the name, phone, and email on the left and
"Page n of N" on the right, in small gray type. Word fills in the page numbers
itself, so they stay right however the document flows.
"""
from __future__ import annotations

import subprocess
import sys
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

try:
    import tomllib
except ModuleNotFoundError:  # Python < 3.11
    import tomli as tomllib

ROOT = Path(__file__).resolve().parent.parent
W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
FOOTER_TYPE = "application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"
GRAY = '<w:rPr><w:color w:val="808080"/><w:sz w:val="16"/></w:rPr>'


def run(text: str) -> str:
    return f'<w:r>{GRAY}<w:t xml:space="preserve">{escape(text)}</w:t></w:r>'


def field(code: str) -> str:
    return (f'<w:r>{GRAY}<w:fldChar w:fldCharType="begin"/></w:r>'
            f'<w:r>{GRAY}<w:instrText xml:space="preserve"> {code} </w:instrText></w:r>'
            f'<w:r>{GRAY}<w:fldChar w:fldCharType="separate"/></w:r>'
            f'<w:r>{GRAY}<w:t>1</w:t></w:r>'
            f'<w:r>{GRAY}<w:fldChar w:fldCharType="end"/></w:r>')


def main(target: Path) -> int:
    main_toml = tomllib.loads((ROOT / "resume.toml").read_text())
    contact = tomllib.loads((ROOT / main_toml["contact"]).read_text())
    left = " · ".join(contact[k] for k in ("name", "phone", "email") if contact.get(k))

    default = subprocess.run(["pandoc", "--print-default-data-file", "reference.docx"],
                             check=True, capture_output=True).stdout
    target.write_bytes(default)
    with zipfile.ZipFile(target) as z:
        parts = {name: z.read(name) for name in z.namelist()}

    # Letter paper, 1-inch margins; the right tab stop sits on the right margin.
    footer = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:ftr {W}>'
              f'<w:p><w:pPr><w:tabs><w:tab w:val="right" w:pos="9360"/></w:tabs></w:pPr>'
              f'{run(left)}<w:r>{GRAY}<w:tab/></w:r>{run("Page ")}{field("PAGE")}'
              f'{run(" of ")}{field("NUMPAGES")}</w:p></w:ftr>')
    empty = f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:ftr {W}><w:p/></w:ftr>'
    parts["word/footer1.xml"] = footer.encode()
    parts["word/footer2.xml"] = empty.encode()

    rels = parts["word/_rels/document.xml.rels"].decode()
    rels = rels.replace("</Relationships>",
                        f'<Relationship Type="{REL}/footer" Id="rIdFooterDefault" Target="footer1.xml"/>'
                        f'<Relationship Type="{REL}/footer" Id="rIdFooterFirst" Target="footer2.xml"/>'
                        "</Relationships>")
    parts["word/_rels/document.xml.rels"] = rels.encode()

    types = parts["[Content_Types].xml"].decode()
    types = types.replace("</Types>",
                          f'<Override PartName="/word/footer1.xml" ContentType="{FOOTER_TYPE}"/>'
                          f'<Override PartName="/word/footer2.xml" ContentType="{FOOTER_TYPE}"/></Types>')
    parts["[Content_Types].xml"] = types.encode()

    doc = parts["word/document.xml"].decode()
    sect = (f'<w:sectPr><w:footerReference w:type="default" r:id="rIdFooterDefault"/>'
            f'<w:footerReference w:type="first" r:id="rIdFooterFirst"/>'
            f'<w:pgSz w:w="12240" w:h="15840"/>'
            f'<w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440" '
            f'w:header="720" w:footer="720" w:gutter="0"/><w:titlePg/></w:sectPr>')
    # The document's own section settings are the last thing in its body.
    # Older pandocs leave them empty, newer ones fill them in; either way,
    # this one replaces them.
    start = doc.rfind("<w:sectPr")
    end = doc.rfind("</w:body>")
    if start < 0 or end < start:
        raise SystemExit("couldn't find the section settings in pandoc's reference document")
    doc = doc[:start] + sect + doc[end:]
    parts["word/document.xml"] = doc.encode()

    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in parts.items():
            z.writestr(name, data)
    return 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1])))

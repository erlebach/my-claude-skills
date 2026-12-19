#!/usr/bin/env python3
"""List the author's comments in an annotated PDF of course notes.

Run:  uv run --no-project --with pymupdf python pdf_comments.py NOTES.pdf [--json]

Prints one item per annotation, in page order (top to bottom), numbered
from 1: page, kind, the text under the mark, and the author's comment.
Kinds: highlight / underline / strikeout / squiggly (text under the mark),
text box (FreeText), sticky note (Text), ink, stamp, and others.
A mark without a comment is listed too: ask the author what it means.
"""
import json
import sys

import fitz  # PyMuPDF

KINDS = {"Highlight": "highlight", "Underline": "underline", "StrikeOut": "strikeout",
         "Squiggly": "squiggly", "FreeText": "text box", "Text": "sticky note",
         "Ink": "ink", "Stamp": "stamp", "Square": "box", "Circle": "circle",
         "Line": "line", "Polygon": "polygon", "PolyLine": "polyline", "Caret": "caret"}
SKIP = {"Popup", "Link", "Widget"}


def marked_text(page, annot):
    """Text under a text-markup annotation, one quad at a time."""
    verts = annot.vertices or []
    parts = []
    for i in range(0, len(verts) - 3, 4):
        quad = fitz.Quad(verts[i:i + 4]).rect
        # Shrink the box slightly so that the lines above and below are not read.
        quad.y0 += 0.25 * quad.height
        quad.y1 -= 0.25 * quad.height
        parts.append(page.get_textbox(quad).strip())
    if not parts:
        parts.append(page.get_textbox(annot.rect).strip())
    return " ".join(p for p in parts if p).replace("\n", " ")


def comments(path):
    items = []
    doc = fitz.open(path)
    for page in doc:
        for annot in page.annots():
            kind = annot.type[1]
            if kind in SKIP:
                continue
            info = annot.info
            text = ""
            if kind in ("Highlight", "Underline", "StrikeOut", "Squiggly"):
                text = marked_text(page, annot)
            items.append({"page": page.number + 1,
                          "y": round(annot.rect.y0, 1),
                          "x": round(annot.rect.x0, 1),
                          "kind": KINDS.get(kind, kind),
                          "marked": text,
                          "comment": (info.get("content") or "").strip(),
                          "author": info.get("title", "")})
    items.sort(key=lambda d: (d["page"], d["y"], d["x"]))
    for n, d in enumerate(items, 1):
        d["n"] = n
    return items


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    items = comments(sys.argv[1])
    if "--json" in sys.argv:
        print(json.dumps(items, ensure_ascii=False, indent=1))
        return
    for d in items:
        print(f"### {d['n']}. page {d['page']}, {d['kind']}")
        if d["marked"]:
            print(f"- Marked: {d['marked']}")
        print(f"- Comment: {d['comment'] or '(none)'}")
        print()
    kinds = {}
    for d in items:
        kinds[d["kind"]] = kinds.get(d["kind"], 0) + 1
    no_comment = sum(1 for d in items if not d["comment"])
    print(f"{len(items)} items: " + ", ".join(f"{v} {k}" for k, v in kinds.items())
          + f"; {no_comment} without a comment")


if __name__ == "__main__":
    main()

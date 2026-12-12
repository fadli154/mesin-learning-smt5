import re
from pathlib import Path
import docx

DOCX_PATH = Path(__file__).resolve().parents[1] / "manuscript" / "Artikel_Ilmiah_UAS_Final.docx"
d = docx.Document(str(DOCX_PATH))
for s in d.sections:
    print("page", round(s.page_width.mm, 1), round(s.page_height.mm, 1),
          "margins", [round(x.mm, 1) for x in (s.top_margin, s.bottom_margin, s.left_margin, s.right_margin)])
    print("header:", repr("".join(p.text for p in s.header.paragraphs)),
          "footer:", repr("".join(p.text for p in s.footer.paragraphs)))
    print("cols:", [dict(c.attrib) for c in s._sectPr.iterchildren() if c.tag.endswith("cols")])
print("tables", len(d.tables), "inline images", len(d.inline_shapes))
vert = 0
for t in d.tables:
    x = t._tbl.xml
    vert += len(re.findall(r'<w:(insideV|left|right|start|end) w:val="(single|double|thick)"', x))
print("vertical borders found:", vert)
p0 = d.paragraphs[0]
print("title:", p0.text[:50], [(r.font.size.pt if r.font.size else None, r.font.bold, r.font.name) for r in p0.runs][:2])
fld = sum(1 for p in d.paragraphs for r in p.runs if "PAGE" in r._r.xml and "fldChar" in r._r.xml)
print("page fields in body:", fld)
for i, w in enumerate(d.inline_shapes):
    print("img", i, round(w.width.mm, 1), "mm")
for t in d.tables:
    tw = sum(c.width.mm for c in t.rows[0].cells if c.width)
    print("table width mm", round(tw, 1))

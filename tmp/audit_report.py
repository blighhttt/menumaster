from docx import Document
from pathlib import Path
from zipfile import ZipFile
import re

p = Path("MenuMaster_Report.docx")
d = Document(p)
print("size", p.stat().st_size)
print("sections", len(d.sections), "paragraphs", len(d.paragraphs), "tables", len(d.tables), "images", len(d.inline_shapes))
print("headings", len([x for x in d.paragraphs if x.style.name.startswith("Heading")]))
print("captions", [x.text for x in d.paragraphs if x.text.startswith("Рисунок")])
tokens = ["[Вуз]", "[Кафедра]", "[Дисциплина]", "[ФИО студента]", "[Группа]", "[ФИО преподавателя]", "[Город]", "[Год]"]
all_text = "\n".join(x.text for x in d.paragraphs) + "\n" + "\n".join(cell.text for t in d.tables for row in t.rows for cell in row.cells)
print("placeholders", [x for x in tokens if x in all_text])
with ZipFile(p) as z:
    print("zip_test", z.testzip())
    print("media", len([n for n in z.namelist() if n.startswith("word/media/")]))
    xml = z.read("word/document.xml")
    print("page_breaks", xml.count(b'w:type="page"'))
    print("sectPr", xml.count(b"<w:sectPr"))
    app = z.read("docProps/app.xml").decode("utf-8")
    print("stored_pages", re.search(r"<Pages>(\d+)</Pages>", app).group(1))
    print("has_page_field", any(b" PAGE " in z.read(n) for n in z.namelist() if n.startswith("word/footer")))
    print("toc_placeholder", b"[[TOC]]" in xml)

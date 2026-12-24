"""Three ways to cut the same text, and three file types read into text."""

import re
import sys
import tempfile
from pathlib import Path

import numpy as np
from bs4 import BeautifulSoup
from docx import Document
from pypdf import PdfReader
from reportlab.pdfgen.canvas import Canvas

from mondaylist.rag import embed

TEXT = (
    "Censored means follow-up stopped early. Censored does not mean cured. "
    "The entry deadline is 11 March 2027. The final deadline is 18 March 2027."
)
sentences = re.split(r"(?<=[.!?]) ", TEXT)


def fixed(size=60, overlap=15):
    return [TEXT[i : i + size] for i in range(0, len(TEXT), size - overlap)]


def by_sentence(n=2):
    return [" ".join(sentences[i : i + n]) for i in range(0, len(sentences), n)]


def semantic(limit=0.2):
    vectors, groups = embed(sentences), [[sentences[0]]]
    for a, b, text in zip(vectors, vectors[1:], sentences[1:], strict=False):
        groups[-1].append(text) if float(np.dot(a, b)) >= limit else groups.append([text])
    return [" ".join(g) for g in groups]


print("fixed:   ", fixed()[1])
print("sentence:", by_sentence()[1])
print("semantic:", semantic())


def read(path: Path) -> str:
    match path.suffix:
        case ".pdf":
            return "\n".join(p.extract_text() for p in PdfReader(path).pages)
        case ".docx":
            return "\n".join(p.text for p in Document(str(path)).paragraphs)
        case ".html":
            return BeautifulSoup(path.read_text(), "html.parser").get_text(" ", strip=True)
        case other:
            sys.exit(f"cannot read {other}")


with tempfile.TemporaryDirectory() as folder:
    pdf, word, page = (Path(folder) / n for n in ("a.pdf", "a.docx", "a.html"))
    canvas = Canvas(str(pdf))
    canvas.drawString(72, 720, "Day 99 is the wall.")
    canvas.save()
    document = Document()
    document.add_paragraph("Day 99 is the wall.")
    document.save(str(word))
    page.write_text("<nav></nav><p>Day 99 is <b>the wall</b>.</p>")
    for file in (pdf, word, page):
        print(f"{file.suffix:6}", read(file).strip())

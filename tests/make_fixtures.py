"""Build the 6 synthetic CVs as ReportLab PDFs (bullets drawn as a separate glyph -> '(cid:127)' on extraction)."""
import os

from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
from reportlab.pdfgen import canvas

from cv_specs import CVS

OUT = os.path.join(os.path.dirname(__file__), "fixtures")


def build(name, spec):
    c = canvas.Canvas(os.path.join(OUT, name + ".pdf"), pagesize=A4)
    y, left, width = 800, 50, 495
    for item in spec:
        kind, text = item[0], item[1]
        links = item[2] if len(item) > 2 else []
        if kind == "name":
            c.setFont("Helvetica-Bold", 16); c.drawString(left, y, text); y -= 22
        elif kind == "contact":
            c.setFont("Helvetica", 9); c.drawString(left, y, text)
            for i, u in enumerate(links):
                c.linkURL(u, (left + 150 + 60 * i, y - 2, left + 200 + 60 * i, y + 9))
            y -= 18
        elif kind == "h":
            y -= 6; c.setFont("Helvetica-Bold", 11); c.drawString(left, y, text)
            c.line(left, y - 3, left + width, y - 3); y -= 16
        elif kind == "t":
            c.setFont("Helvetica-Bold", 10)
            for ln in simpleSplit(text, "Helvetica-Bold", 10, width):
                c.drawString(left, y, ln); y -= 13
        else:
            c.setFont("Helvetica", 10)
            if kind == "b":
                c.drawString(left + 4, y, "\u2022")
            for ln in simpleSplit(text, "Helvetica", 10, width - 16):
                c.drawString(left + 16, y, ln); y -= 13
            y -= 2
    c.save()


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for n, s in CVS.items():
        build(n, s)
    print("built", len(CVS), "PDFs")

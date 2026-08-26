"""tests/fixtures/sample_project/ 에 타입별 샘플 파일을 생성한다.
smoke_test.py 및 Claude Code end-to-end 검증에 사용할 데이터를 준비하기 위한 스크립트.
python-docx, python-pptx, Pillow가 설치되어 있어야 한다 (requirements.txt 참고).
"""

import sys
from pathlib import Path

FIXTURES_DIR = Path(__file__).resolve().parent.parent / "tests" / "fixtures" / "sample_project"

MINIMAL_PDF_TEMPLATE = b"""%%PDF-1.4
1 0 obj
<< /Type /Catalog /Pages 2 0 R >>
endobj
2 0 obj
<< /Type /Pages /Kids [3 0 R] /Count 1 >>
endobj
3 0 obj
<< /Type /Page /Parent 2 0 R /Resources << /Font << /F1 4 0 R >> >> /MediaBox [0 0 612 792] /Contents 5 0 R >>
endobj
4 0 obj
<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>
endobj
5 0 obj
<< /Length %(length)d >>
stream
%(stream)s
endstream
endobj
xref
0 6
0000000000 65535 f
trailer
<< /Size 6 /Root 1 0 R >>
startxref
0
%%%%EOF
"""


def make_sample_pdf(path: Path) -> None:
    text_lines = [
        "File Analysis MCP - Sample PDF",
        "This is a test document used to verify the analyze_file tool.",
        "It contains simple placeholder text across a single page.",
    ]
    stream_ops = ["BT", "/F1 18 Tf", "50 700 Td"]
    for i, line in enumerate(text_lines):
        if i > 0:
            stream_ops.append("0 -24 Td")
        escaped = line.replace("\\", r"\\").replace("(", r"\(").replace(")", r"\)")
        stream_ops.append(f"({escaped}) Tj")
    stream_ops.append("ET")
    stream = "\n".join(stream_ops).encode("latin-1")

    pdf_bytes = MINIMAL_PDF_TEMPLATE % {b"length": len(stream), b"stream": stream}
    path.write_bytes(pdf_bytes)


def make_sample_docx(path: Path) -> None:
    import docx

    document = docx.Document()
    document.add_heading("File Analysis MCP - Sample Report", level=1)
    document.add_paragraph(
        "This document is a fixture used to verify that the DOCX extractor "
        "correctly pulls headings, paragraphs, and tables."
    )
    document.add_heading("Background", level=2)
    document.add_paragraph("Lorem ipsum dolor sit amet, consectetur adipiscing elit.")

    table = document.add_table(rows=2, cols=2)
    table.rows[0].cells[0].text = "Item"
    table.rows[0].cells[1].text = "Status"
    table.rows[1].cells[0].text = "Extractor"
    table.rows[1].cells[1].text = "Working"

    document.save(str(path))


def make_sample_pptx(path: Path) -> None:
    from pptx import Presentation
    from pptx.util import Inches

    presentation = Presentation()

    slide1 = presentation.slides.add_slide(presentation.slide_layouts[0])
    slide1.shapes.title.text = "File Analysis MCP"
    slide1.placeholders[1].text = "Sample deck for testing analyze_file"
    slide1.notes_slide.notes_text_frame.text = "Speaker note: this is slide one."

    slide2 = presentation.slides.add_slide(presentation.slide_layouts[1])
    slide2.shapes.title.text = "Key Points"
    body = slide2.placeholders[1].text_frame
    body.text = "Point A"
    body.add_paragraph().text = "Point B"
    slide2.notes_slide.notes_text_frame.text = "Speaker note: this is slide two."

    presentation.save(str(path))


def make_sample_png(path: Path) -> None:
    from PIL import Image, ImageDraw

    image = Image.new("RGB", (400, 200), color=(255, 255, 255))
    draw = ImageDraw.Draw(image)
    draw.rectangle([10, 10, 390, 190], outline=(0, 0, 0), width=3)
    draw.text((30, 80), "Hello File Analysis MCP", fill=(0, 0, 0))
    image.save(str(path))


def make_sample_svg(path: Path) -> None:
    svg_content = """<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 150" width="300" height="150">
  <rect x="10" y="10" width="280" height="130" fill="none" stroke="black" stroke-width="2"/>
  <circle cx="60" cy="75" r="30" fill="steelblue"/>
  <text x="110" y="60" font-size="16">Sample SVG diagram</text>
  <text x="110" y="90" font-size="12">for File Analysis MCP</text>
</svg>
"""
    path.write_text(svg_content, encoding="utf-8")


def make_unsupported_txt(path: Path) -> None:
    path.write_text(
        "This is a plain .txt file. It is intentionally NOT a supported "
        "extension, to verify analyze_file's unsupported-type error path.",
        encoding="utf-8",
    )


def main() -> None:
    docs_dir = FIXTURES_DIR / "docs"
    images_dir = FIXTURES_DIR / "images"
    misc_dir = FIXTURES_DIR / "misc"
    for d in (docs_dir, images_dir, misc_dir):
        d.mkdir(parents=True, exist_ok=True)

    make_sample_pdf(docs_dir / "report.pdf")
    make_sample_docx(docs_dir / "report.docx")
    make_sample_pptx(docs_dir / "deck.pptx")
    make_sample_png(images_dir / "photo.png")
    make_sample_svg(images_dir / "diagram.svg")
    make_unsupported_txt(misc_dir / "notes.txt")

    print(f"Fixtures generated under: {FIXTURES_DIR}")


if __name__ == "__main__":
    sys.exit(main())

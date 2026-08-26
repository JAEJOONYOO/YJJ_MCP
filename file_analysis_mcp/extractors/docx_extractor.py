from pathlib import Path

from ..config import MAX_CHARS
from .common import ExtractedContent, error_content, truncate_text

HEADING_PREFIX = "Heading"


def extract_docx(path: Path, max_chars: int = MAX_CHARS) -> ExtractedContent:
    try:
        import docx
    except ImportError:
        return error_content(
            "dependency_missing",
            "python-docx가 설치되어 있지 않습니다. `pip install python-docx`로 설치하세요.",
        )

    try:
        document = docx.Document(str(path))

        lines = []
        heading_count = 0
        for paragraph in document.paragraphs:
            if not paragraph.text.strip():
                continue
            style_name = paragraph.style.name if paragraph.style else ""
            if style_name.startswith(HEADING_PREFIX):
                heading_count += 1
                lines.append(f"\n## {paragraph.text}")
            else:
                lines.append(paragraph.text)

        table_count = len(document.tables)
        for t_idx, table in enumerate(document.tables, start=1):
            lines.append(f"\n[Table {t_idx}]")
            for row in table.rows:
                row_text = " | ".join(cell.text.strip() for cell in row.cells)
                lines.append(row_text)

        full_text = "\n".join(lines)
    except Exception as exc:  # noqa: BLE001
        return error_content("docx_parse_error", f"DOCX를 읽는 중 오류가 발생했습니다: {exc}")

    text, char_truncated = truncate_text(full_text, max_chars)

    return ExtractedContent(
        text=text,
        truncated=char_truncated,
        truncation_note=f"텍스트가 {max_chars}자에서 잘림" if char_truncated else None,
        metadata={"heading_count": heading_count, "table_count": table_count},
    )

from pathlib import Path

from ..config import MAX_CHARS, MAX_PDF_PAGES
from .common import ExtractedContent, error_content, truncate_text


def extract_pdf(
    path: Path,
    max_pages: int = MAX_PDF_PAGES,
    max_chars: int = MAX_CHARS,
) -> ExtractedContent:
    try:
        import pdfplumber
    except ImportError:
        return error_content(
            "dependency_missing",
            "pdfplumber가 설치되어 있지 않습니다. `pip install pdfplumber`로 설치하세요.",
        )

    try:
        with pdfplumber.open(path) as pdf:
            total_pages = len(pdf.pages)
            pages_to_read = pdf.pages[:max_pages]
            page_texts = []
            for i, page in enumerate(pages_to_read, start=1):
                page_text = page.extract_text() or ""
                page_texts.append(f"--- Page {i} ---\n{page_text}")
            full_text = "\n\n".join(page_texts)
    except Exception as exc:  # noqa: BLE001 - 손상된 PDF 등 어떤 예외든 방어
        return error_content("pdf_parse_error", f"PDF를 읽는 중 오류가 발생했습니다: {exc}")

    text, char_truncated = truncate_text(full_text, max_chars)
    page_truncated = total_pages > max_pages

    notes = []
    if page_truncated:
        notes.append(f"{total_pages}페이지 중 {max_pages}페이지만 읽음")
    if char_truncated:
        notes.append(f"텍스트가 {max_chars}자에서 잘림")

    return ExtractedContent(
        text=text,
        truncated=page_truncated or char_truncated,
        truncation_note="; ".join(notes) if notes else None,
        metadata={"total_pages": total_pages, "pages_read": len(pages_to_read)},
    )

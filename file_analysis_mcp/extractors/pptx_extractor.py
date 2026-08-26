from pathlib import Path

from ..config import MAX_CHARS, MAX_PPTX_SLIDES
from .common import ExtractedContent, error_content, truncate_text


def extract_pptx(
    path: Path,
    max_slides: int = MAX_PPTX_SLIDES,
    max_chars: int = MAX_CHARS,
) -> ExtractedContent:
    try:
        from pptx import Presentation
    except ImportError:
        return error_content(
            "dependency_missing",
            "python-pptx가 설치되어 있지 않습니다. `pip install python-pptx`로 설치하세요.",
        )

    try:
        presentation = Presentation(str(path))
        total_slides = len(presentation.slides)

        slide_blocks = []
        for i, slide in enumerate(presentation.slides, start=1):
            if i > max_slides:
                break
            block = [f"--- Slide {i} ---"]
            for shape in slide.shapes:
                if shape.has_text_frame and shape.text_frame.text.strip():
                    block.append(shape.text_frame.text)
                if shape.has_table:
                    for row in shape.table.rows:
                        row_text = " | ".join(cell.text.strip() for cell in row.cells)
                        block.append(row_text)

            notes_slide = slide.notes_slide if slide.has_notes_slide else None
            if notes_slide is not None:
                notes_text = notes_slide.notes_text_frame.text.strip()
                if notes_text:
                    block.append(f"[Speaker notes] {notes_text}")

            slide_blocks.append("\n".join(block))

        full_text = "\n\n".join(slide_blocks)
    except Exception as exc:  # noqa: BLE001
        return error_content("pptx_parse_error", f"PPTX를 읽는 중 오류가 발생했습니다: {exc}")

    text, char_truncated = truncate_text(full_text, max_chars)
    slide_truncated = total_slides > max_slides

    notes = []
    if slide_truncated:
        notes.append(f"{total_slides}슬라이드 중 {max_slides}슬라이드만 읽음")
    if char_truncated:
        notes.append(f"텍스트가 {max_chars}자에서 잘림")

    return ExtractedContent(
        text=text,
        truncated=slide_truncated or char_truncated,
        truncation_note="; ".join(notes) if notes else None,
        metadata={"total_slides": total_slides},
    )

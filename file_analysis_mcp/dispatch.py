from pathlib import Path
from typing import Callable

from .extractors.common import ExtractedContent
from .extractors.docx_extractor import extract_docx
from .extractors.pdf_extractor import extract_pdf
from .extractors.png_extractor import extract_png
from .extractors.pptx_extractor import extract_pptx
from .extractors.svg_extractor import extract_svg

EXTRACTOR_MAP: dict[str, Callable[[Path], ExtractedContent]] = {
    ".pdf": extract_pdf,
    ".docx": extract_docx,
    ".pptx": extract_pptx,
    ".svg": extract_svg,
    ".png": extract_png,
    ".jpg": extract_png,
    ".jpeg": extract_png,
}


def get_extractor(suffix: str) -> Callable[[Path], ExtractedContent] | None:
    return EXTRACTOR_MAP.get(suffix.lower())

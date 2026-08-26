import io
from pathlib import Path

from ..config import MAX_IMAGE_DIMENSION, MAX_OCR_CHARS, TESSERACT_CMD
from .common import ExtractedContent, error_content, truncate_text


def _run_ocr(image, max_chars: int) -> tuple[str, bool]:
    """OCR을 시도한다. Tesseract 바이너리가 없어도 절대 raise하지 않는다."""
    try:
        import pytesseract

        if TESSERACT_CMD:
            pytesseract.pytesseract.tesseract_cmd = TESSERACT_CMD

        raw_text = pytesseract.image_to_string(image)
    except ImportError:
        return (
            "[OCR unavailable: pytesseract가 설치되어 있지 않습니다. "
            "`pip install pytesseract`로 설치하세요.]",
            False,
        )
    except Exception as exc:  # pytesseract.TesseractNotFoundError 포함, 모든 실패를 방어
        return (
            f"[OCR unavailable: Tesseract 바이너리를 찾을 수 없습니다 ({exc}). "
            "https://github.com/UB-Mannheim/tesseract/wiki 에서 설치한 뒤 "
            "TESSERACT_CMD 환경변수 또는 PATH를 설정하세요. "
            "이미지 자체는 정상적으로 반환되므로 시각적 분석은 계속 가능합니다.]",
            False,
        )

    text, _ = truncate_text(raw_text, max_chars)
    return text, True


def extract_png(
    path: Path,
    max_ocr_chars: int = MAX_OCR_CHARS,
    max_dimension: int = MAX_IMAGE_DIMENSION,
) -> ExtractedContent:
    try:
        from PIL import Image
    except ImportError:
        return error_content(
            "dependency_missing",
            "Pillow가 설치되어 있지 않습니다. `pip install Pillow`로 설치하세요.",
        )

    try:
        image = Image.open(path)
        image.load()
    except Exception as exc:  # noqa: BLE001 - PIL.UnidentifiedImageError 등 방어
        return error_content("image_read_error", f"이미지를 읽는 중 오류가 발생했습니다: {exc}")

    original_size = image.size
    resized = False
    if max(image.size) > max_dimension:
        ratio = max_dimension / max(image.size)
        new_size = (max(1, int(image.width * ratio)), max(1, int(image.height * ratio)))
        image = image.resize(new_size)
        resized = True

    ocr_text, ocr_available = _run_ocr(image, max_ocr_chars)

    buffer = io.BytesIO()
    rgb_image = image.convert("RGB") if image.mode not in ("RGB", "L") else image
    rgb_image.save(buffer, format="PNG")
    image_bytes = buffer.getvalue()

    summary_lines = [
        f"original size: {original_size[0]}x{original_size[1]}"
        + (f" (리사이즈됨 -> {image.size[0]}x{image.size[1]})" if resized else ""),
        f"OCR available: {ocr_available}",
        "OCR text:",
        ocr_text if ocr_text.strip() else "(추출된 텍스트 없음)",
    ]

    return ExtractedContent(
        text="\n".join(summary_lines),
        truncated=False,
        metadata={
            "original_size": original_size,
            "resized": resized,
            "ocr_available": ocr_available,
        },
        image_bytes=image_bytes,
        image_mime_type="image/png",
    )

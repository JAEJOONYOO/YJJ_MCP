import os

SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".pptx", ".svg", ".png", ".jpg", ".jpeg"}

DEFAULT_SCAN_MAX_DEPTH = 3
DEFAULT_SCAN_MAX_FILES = 200

MAX_PDF_PAGES = 50
MAX_PPTX_SLIDES = 100
MAX_SVG_TEXT_NODES = 500
MAX_CHARS = 50_000
MAX_OCR_CHARS = 20_000
MAX_IMAGE_DIMENSION = 1568

# 개인 로컬 툴에서 LLM이 실수로 가리킬 법한, 스캔해서는 안 되는 경로들.
BLOCKED_SCAN_ROOTS = {
    "c:\\windows",
    "c:\\program files",
    "c:\\program files (x86)",
}

TESSERACT_CMD = os.environ.get("TESSERACT_CMD")

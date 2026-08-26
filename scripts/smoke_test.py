"""MCP transport 없이 extractor/scanner 함수를 직접 호출해서 검증하는 스모크 테스트.
사용법: .venv\\Scripts\\python.exe scripts\\smoke_test.py
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from file_analysis_mcp.dispatch import get_extractor  # noqa: E402
from file_analysis_mcp.scanner import scan_folder  # noqa: E402

FIXTURES_DIR = ROOT / "tests" / "fixtures" / "sample_project"

FAILURES = []


def check(label: str, condition: bool, detail: str = "") -> None:
    status = "OK" if condition else "FAIL"
    print(f"[{status}] {label}" + (f" - {detail}" if detail and not condition else ""))
    if not condition:
        FAILURES.append(label)


def test_scan_folder() -> None:
    print("\n=== scan_folder ===")
    result = scan_folder(str(FIXTURES_DIR))
    check("scan_folder returns no error", "error" not in result, str(result))
    check("scan_folder finds files", result.get("file_count", 0) > 0)
    check(
        "scan_folder flags unsupported .txt",
        ".txt" in result.get("unsupported_extensions_found", []),
    )
    print(result.get("tree", ""))

    limited = scan_folder(str(FIXTURES_DIR), max_files=1)
    check("scan_folder respects max_files truncation", limited.get("truncated") is True)

    missing = scan_folder(str(ROOT / "does_not_exist_folder"))
    check("scan_folder handles missing path gracefully", "error" in missing)


def test_analyze_each_type() -> None:
    print("\n=== analyze_file (per type) ===")
    targets = {
        ".pdf": FIXTURES_DIR / "docs" / "report.pdf",
        ".docx": FIXTURES_DIR / "docs" / "report.docx",
        ".pptx": FIXTURES_DIR / "docs" / "deck.pptx",
        ".svg": FIXTURES_DIR / "images" / "diagram.svg",
        ".png": FIXTURES_DIR / "images" / "photo.png",
    }

    for ext, path in targets.items():
        if not path.exists():
            check(f"{ext} fixture exists", False, f"missing: {path} (run generate_fixtures.py first)")
            continue

        extractor = get_extractor(ext)
        extracted = extractor(path)
        check(f"{ext} extraction produced text", bool(extracted.text.strip()), extracted.text[:200])

        if ext == ".png":
            check(f"{ext} extraction returned image bytes", extracted.image_bytes is not None)


def test_ocr_missing_fallback() -> None:
    print("\n=== OCR graceful fallback ===")
    import file_analysis_mcp.extractors.png_extractor as png_extractor

    original = png_extractor.TESSERACT_CMD
    png_extractor.TESSERACT_CMD = r"C:\definitely\not\a\real\tesseract.exe"
    try:
        path = FIXTURES_DIR / "images" / "photo.png"
        if path.exists():
            extracted = png_extractor.extract_png(path)
            check(
                "OCR failure still returns image bytes",
                extracted.image_bytes is not None,
            )
            check(
                "OCR failure message present in text",
                "OCR" in extracted.text,
            )
        else:
            check("photo.png fixture exists", False, "run generate_fixtures.py first")
    finally:
        png_extractor.TESSERACT_CMD = original


def main() -> int:
    if not FIXTURES_DIR.exists():
        print(f"Fixtures not found at {FIXTURES_DIR}. Run scripts/generate_fixtures.py first.")
        return 1

    test_scan_folder()
    test_analyze_each_type()
    test_ocr_missing_fallback()

    print("\n=== Summary ===")
    if FAILURES:
        print(f"{len(FAILURES)} check(s) failed:")
        for f in FAILURES:
            print(f"  - {f}")
        return 1

    print("All checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

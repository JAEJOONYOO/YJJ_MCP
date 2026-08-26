from dataclasses import dataclass, field


@dataclass
class ExtractedContent:
    """모든 extractor의 공통 반환 타입."""

    text: str
    truncated: bool = False
    truncation_note: str | None = None
    metadata: dict = field(default_factory=dict)
    image_bytes: bytes | None = None
    image_mime_type: str | None = None


def truncate_text(text: str, max_chars: int) -> tuple[str, bool]:
    """max_chars를 넘으면 잘라내고 (잘린 텍스트, truncated 여부)를 반환한다."""
    if len(text) <= max_chars:
        return text, False
    return text[:max_chars], True


def error_content(kind: str, message: str) -> ExtractedContent:
    """손상된 파일 등에서 예외 대신 반환할 에러 콘텐츠. 절대 raise하지 않는다."""
    return ExtractedContent(
        text=f"[{kind}] {message}",
        truncated=False,
        metadata={"error": kind},
    )

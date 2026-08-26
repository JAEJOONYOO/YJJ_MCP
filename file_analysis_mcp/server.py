import base64
import json
from pathlib import Path

from mcp.server.mcpserver import MCPServer
from mcp.types import ImageContent, TextContent

from .config import DEFAULT_SCAN_MAX_DEPTH, DEFAULT_SCAN_MAX_FILES, SUPPORTED_EXTENSIONS
from .dispatch import get_extractor
from .scanner import scan_folder as _scan_folder

mcp = MCPServer("file-analysis")


@mcp.tool()
def scan_folder(
    folder_path: str,
    max_depth: int = DEFAULT_SCAN_MAX_DEPTH,
    max_files: int = DEFAULT_SCAN_MAX_FILES,
) -> str:
    """지정한 폴더의 하위 구조(폴더 트리, 파일 개수, 확장자별 통계, 지원/미지원 파일 형식)를
    조사한다. 파일 '내용'은 읽지 않는다 - 내용을 보려면 analyze_file을 각 파일에 대해 호출하라.
    지원 형식: pdf, docx, pptx, svg, png, jpg/jpeg.
    """
    result = _scan_folder(folder_path, max_depth=max_depth, max_files=max_files)
    return json.dumps(result, ensure_ascii=False, indent=2)


@mcp.tool()
def analyze_file(file_path: str, max_chars: int | None = None) -> list[TextContent | ImageContent]:
    """단일 파일을 확장자에 맞는 방식으로 읽어 요약에 쓸 수 있는 원문/구조 정보를 반환한다.
    지원 형식: pdf, docx, pptx, svg, png, jpg/jpeg. png/jpg는 이미지 자체와 OCR 텍스트를 함께 반환하므로,
    이미지를 직접 시각적으로 해석해서 설명에 반영하라. 이 도구는 요약을 만들지 않는다 -
    반환된 내용을 바탕으로 호출자(너)가 직접 요약해야 한다.
    """
    path = Path(file_path).expanduser().resolve()

    if not path.exists():
        return [TextContent(type="text", text=f"[error] 파일을 찾을 수 없습니다: {path}")]
    if not path.is_file():
        return [TextContent(type="text", text=f"[error] 파일이 아닙니다: {path}")]

    extractor = get_extractor(path.suffix)
    if extractor is None:
        supported = ", ".join(sorted(SUPPORTED_EXTENSIONS))
        return [
            TextContent(
                type="text",
                text=f"[error] 지원하지 않는 형식입니다 ({path.suffix}). 지원 형식: {supported}",
            )
        ]

    kwargs = {}
    if max_chars is not None:
        kwargs["max_chars"] = max_chars

    extracted = extractor(path, **kwargs)

    text_parts = [f"file: {path.name}"]
    if extracted.metadata:
        text_parts.append(f"metadata: {json.dumps(extracted.metadata, ensure_ascii=False)}")
    if extracted.truncated:
        text_parts.append(f"[NOTICE] 일부만 추출됨: {extracted.truncation_note}")
    text_parts.append(extracted.text)

    contents: list[TextContent | ImageContent] = [
        TextContent(type="text", text="\n\n".join(text_parts))
    ]

    if extracted.image_bytes:
        encoded = base64.b64encode(extracted.image_bytes).decode("ascii")
        contents.append(
            ImageContent(
                type="image",
                data=encoded,
                mimeType=extracted.image_mime_type or "image/png",
            )
        )

    return contents


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()

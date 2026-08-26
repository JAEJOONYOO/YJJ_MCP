import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

from ..config import MAX_SVG_TEXT_NODES
from .common import ExtractedContent, error_content


def _local_tag(tag: str) -> str:
    """'{http://www.w3.org/2000/svg}rect' -> 'rect'"""
    return tag.split("}", 1)[-1] if "}" in tag else tag


def extract_svg(path: Path, max_text_nodes: int = MAX_SVG_TEXT_NODES) -> ExtractedContent:
    try:
        tree = ET.parse(path)
        root = tree.getroot()
    except ET.ParseError as exc:
        return error_content("svg_parse_error", f"SVG XML을 파싱하는 중 오류가 발생했습니다: {exc}")
    except Exception as exc:  # noqa: BLE001
        return error_content("svg_read_error", f"SVG 파일을 읽는 중 오류가 발생했습니다: {exc}")

    tag_counter: Counter[str] = Counter()
    text_nodes: list[str] = []
    has_embedded_image = False

    for elem in root.iter():
        tag = _local_tag(elem.tag)
        tag_counter[tag] += 1
        if tag in ("text", "tspan") and elem.text and elem.text.strip():
            text_nodes.append(elem.text.strip())
        if tag == "image":
            has_embedded_image = True

    text_truncated = len(text_nodes) > max_text_nodes
    shown_text_nodes = text_nodes[:max_text_nodes]

    width = root.get("width")
    height = root.get("height")
    view_box = root.get("viewBox")

    lines = [
        f"viewBox: {view_box or 'N/A'}, width: {width or 'N/A'}, height: {height or 'N/A'}",
        f"element counts: {dict(tag_counter)}",
    ]

    if shown_text_nodes:
        lines.append("text nodes found:")
        lines.extend(f"- {t}" for t in shown_text_nodes)
    else:
        lines.append(
            "text nodes found: none. 이 SVG는 텍스트가 없는 순수 벡터 그래픽으로 보이며, "
            "이 도구는 구조 정보만 제공할 뿐 시각적으로 무엇을 그리는지는 알 수 없습니다. "
            "시각적 내용 확인이 필요하면 PNG로 변환 후 다시 분석하세요."
        )

    if has_embedded_image:
        lines.append("주의: <image> 태그로 삽입된 raster 이미지가 있으나 이 도구는 디코딩하지 않습니다.")

    notes = f"텍스트 노드가 {max_text_nodes}개에서 잘림" if text_truncated else None

    return ExtractedContent(
        text="\n".join(lines),
        truncated=text_truncated,
        truncation_note=notes,
        metadata={
            "element_counts": dict(tag_counter),
            "text_node_count": len(text_nodes),
            "has_embedded_image": has_embedded_image,
        },
    )

from pathlib import Path

from .config import (
    BLOCKED_SCAN_ROOTS,
    DEFAULT_SCAN_MAX_DEPTH,
    DEFAULT_SCAN_MAX_FILES,
    SUPPORTED_EXTENSIONS,
)
from .errors import BlockedPathError, PathNotFoundError


def _check_folder_path(folder_path: str) -> Path:
    resolved = Path(folder_path).expanduser().resolve()

    if not resolved.exists():
        raise PathNotFoundError(f"경로를 찾을 수 없습니다: {resolved}")
    if not resolved.is_dir():
        raise PathNotFoundError(f"폴더가 아닙니다: {resolved}")

    normalized = str(resolved).lower()
    for blocked in BLOCKED_SCAN_ROOTS:
        if normalized == blocked or normalized.startswith(blocked + "\\"):
            raise BlockedPathError(
                f"'{resolved}'는 시스템 폴더로 분류되어 스캔이 차단되었습니다. "
                "사용자 문서 폴더를 지정하세요."
            )

    return resolved


def scan_folder(
    folder_path: str,
    max_depth: int = DEFAULT_SCAN_MAX_DEPTH,
    max_files: int = DEFAULT_SCAN_MAX_FILES,
) -> dict:
    """폴더 구조/파일 통계만 수집한다. 파일 내용은 읽지 않는다."""
    try:
        root = _check_folder_path(folder_path)
    except (PathNotFoundError, BlockedPathError) as exc:
        return {"error": type(exc).__name__, "message": str(exc)}

    ext_counts: dict[str, int] = {}
    total_size = 0
    file_count = 0
    tree_lines: list[str] = []
    truncated = False
    truncated_reason = None

    def walk(current: Path, depth: int, prefix: str):
        nonlocal file_count, total_size, truncated, truncated_reason

        if truncated:
            return
        if depth > max_depth:
            truncated = True
            truncated_reason = f"최대 깊이({max_depth}) 초과로 일부 폴더를 생략함"
            return

        try:
            entries = sorted(current.iterdir(), key=lambda p: (p.is_file(), p.name.lower()))
        except PermissionError:
            tree_lines.append(f"{prefix}[접근 불가]")
            return

        for entry in entries:
            if file_count >= max_files:
                truncated = True
                truncated_reason = f"최대 파일 수({max_files}) 초과로 일부 파일을 생략함"
                return

            if entry.is_dir():
                tree_lines.append(f"{prefix}{entry.name}/")
                walk(entry, depth + 1, prefix + "  ")
            else:
                file_count += 1
                try:
                    size = entry.stat().st_size
                except OSError:
                    size = 0
                total_size += size

                ext = entry.suffix.lower() or "(no ext)"
                ext_counts[ext] = ext_counts.get(ext, 0) + 1

                supported_mark = "" if ext in SUPPORTED_EXTENSIONS else " [미지원 형식]"
                tree_lines.append(f"{prefix}{entry.name}{supported_mark}")

    walk(root, 0, "")

    supported_exts = sorted(e for e in ext_counts if e in SUPPORTED_EXTENSIONS)
    unsupported_exts = sorted(e for e in ext_counts if e not in SUPPORTED_EXTENSIONS)

    return {
        "root": str(root),
        "file_count": file_count,
        "total_size_bytes": total_size,
        "extension_counts": ext_counts,
        "supported_extensions_found": supported_exts,
        "unsupported_extensions_found": unsupported_exts,
        "truncated": truncated,
        "truncated_reason": truncated_reason,
        "tree": "\n".join(tree_lines) if tree_lines else "(빈 폴더)",
    }

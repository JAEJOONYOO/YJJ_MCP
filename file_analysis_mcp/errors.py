class FileAnalysisError(Exception):
    """이 서버에서 발생하는 모든 에러의 베이스. 절대 raw traceback으로 노출하지 않는다."""


class PathNotFoundError(FileAnalysisError):
    pass


class UnsupportedFileTypeError(FileAnalysisError):
    pass


class BlockedPathError(FileAnalysisError):
    pass

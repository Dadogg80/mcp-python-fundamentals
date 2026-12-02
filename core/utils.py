from pathlib import Path
from urllib.parse import unquote, urlparse


def file_url_to_path(file_url) -> Path:
    """Convert a file:// URL to a Path object."""

    url_str = str(file_url)
    parsed = urlparse(url_str)
    path = unquote(parsed.path)

    if parsed.netloc:
        path = f"//{parsed.netloc}{path}"

    if len(path) > 2 and path[0] == "/" and path[2] == ":":
        path = path[1:]

    return Path(path)


def is_local(path: Path) -> bool:
    """Check whether a path refers to a local filesystem."""

    return path.anchor in ("", "/") or path.drive[1:] == ":"


def local_roots(roots) -> list:
    """Return only local filesystem roots."""

    return [
        root
        for root in roots
        if is_local(file_url_to_path(root.uri))
    ]


def local_path(path: str | Path) -> Path:
    """Validate that a path refers to a local filesystem."""

    if not is_local(Path(path)):
        raise ValueError("Not a local path")

    return Path(path)
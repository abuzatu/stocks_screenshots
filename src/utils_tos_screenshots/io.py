"""Image input/output helpers for TOS screenshot tools."""
from pathlib import Path

import numpy as np
from PIL import Image

_SUPPORTED_EXTENSIONS = {".png", ".PNG", ".jpg", ".jpeg", ".JPG", ".JPEG"}


def load_image(path: str | Path) -> np.ndarray:
    """Load an image as an RGB NumPy array."""
    with Image.open(path) as im:
        return np.asarray(im.convert("RGB")).copy()


def save_image(path: str | Path, image: np.ndarray) -> None:
    """Save an RGB NumPy array, creating parent directories as needed."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(np.asarray(image).astype(np.uint8)).save(str(path))


def image_size(path: str | Path) -> tuple[int, int]:
    """Return ``(width, height)`` of an image without retaining pixel data."""
    with Image.open(path) as im:
        return im.size  # PIL reports (width, height)


def list_screenshots(directory: str | Path) -> list[Path]:
    """List screenshot files in a directory, sorted by name."""
    directory = Path(directory)
    return sorted(
        p
        for p in directory.iterdir()
        if p.is_file() and p.suffix in _SUPPORTED_EXTENSIONS
    )


def assert_uniform_size(paths: list[Path]) -> tuple[int, int]:
    """Assert all images share the same size; return that ``(width, height)``."""
    sizes = set(image_size(p) for p in paths)
    if len(sizes) != 1:
        raise ValueError(f"Images have differing sizes: {sorted(sizes)}")
    return next(iter(sizes))
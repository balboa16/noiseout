import os
import shutil
import subprocess
import tempfile
from contextlib import contextmanager
from pathlib import Path
from typing import Generator

from core.config import (FFMPEG, MAX_FILE_SIZE_MB, SUPPORTED_AUDIO_FORMATS,
                         SUPPORTED_VIDEO_FORMATS, TEMP_DIR_PREFIX)


@contextmanager
def temp_processing_dir() -> Generator[str, None, None]:
    """Create a temporary directory that is cleaned up on exit."""
    dir_path = tempfile.mkdtemp(prefix=TEMP_DIR_PREFIX)
    try:
        yield dir_path
    finally:
        shutil.rmtree(dir_path, ignore_errors=True)


def get_file_type(file_path: str) -> str:
    """Return 'audio', 'video', or 'unknown' based on file extension."""
    ext = Path(file_path).suffix.lower()
    if ext in SUPPORTED_AUDIO_FORMATS:
        return "audio"
    if ext in SUPPORTED_VIDEO_FORMATS:
        return "video"
    return "unknown"


def get_media_duration(file_path: str) -> float:
    """Get duration of audio/video file in seconds using ffmpeg."""
    import re

    try:
        result = subprocess.run(
            [FFMPEG, "-i", file_path, "-hide_banner"],
            capture_output=True,
            text=True,
        )
        # Parse "Duration: HH:MM:SS.ms" from stderr
        match = re.search(r"Duration:\s*(\d+):(\d+):(\d+)\.(\d+)", result.stderr)
        if match:
            h, m, s, ms = match.groups()
            return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 100
        return 0.0
    except (subprocess.SubprocessError, ValueError):
        return 0.0


def validate_file(
    file_path: str, max_size_mb: int = MAX_FILE_SIZE_MB
) -> tuple[bool, str]:
    """Validate uploaded file. Returns (is_valid, error_message)."""
    if not file_path or not os.path.exists(file_path):
        return False, "Файл не найден"

    size_mb = os.path.getsize(file_path) / (1024 * 1024)
    if size_mb > max_size_mb:
        return (
            False,
            f"Файл слишком большой: {size_mb:.1f} МБ (максимум {max_size_mb} МБ)",
        )

    file_type = get_file_type(file_path)
    if file_type == "unknown":
        ext = Path(file_path).suffix
        supported = ", ".join(sorted(SUPPORTED_AUDIO_FORMATS | SUPPORTED_VIDEO_FORMATS))
        return False, f"Неподдерживаемый формат: {ext}. Поддерживаются: {supported}"

    return True, ""

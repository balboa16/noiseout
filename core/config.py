import os
import shutil
from dataclasses import dataclass, field


@dataclass
class AudioConfig:
    """Configuration for audio noise reduction."""

    # Noise reduction strength (0.0 = no reduction, 1.0 = maximum)
    prop_decrease: float = 0.8
    # True for constant noise (fan, hum), False for variable noise
    stationary: bool = False
    # FFT window size
    n_fft: int = 2048
    # Frequency smoothing in Hz
    freq_mask_smooth_hz: int = 500
    # Time smoothing in ms
    time_mask_smooth_ms: int = 50


@dataclass
class VideoConfig:
    """Configuration for video processing."""

    # Apply audio noise reduction
    denoise_audio: bool = True
    # Apply video denoising (hqdn3d filter)
    denoise_video: bool = False
    # hqdn3d filter parameters: luma_spatial:chroma_spatial:luma_tmp:chroma_tmp
    hqdn3d_strength: str = "4:3:6:4"
    # Audio processing config
    audio_config: AudioConfig = field(default_factory=AudioConfig)


# File constraints
MAX_FILE_SIZE_MB: int = 200

SUPPORTED_AUDIO_FORMATS: set[str] = {
    ".wav",
    ".mp3",
    ".ogg",
    ".flac",
    ".m4a",
    ".aac",
}

SUPPORTED_VIDEO_FORMATS: set[str] = {
    ".mp4",
    ".mkv",
    ".avi",
    ".mov",
    ".webm",
}

TEMP_DIR_PREFIX: str = "noiseout_"


def get_ffmpeg_path() -> str:
    """Find ffmpeg binary: system PATH first, then imageio-ffmpeg fallback."""
    path = shutil.which("ffmpeg")
    if path:
        return path
    try:
        import imageio_ffmpeg

        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        pass
    return "ffmpeg"


def get_ffprobe_path() -> str:
    """Find ffprobe binary: system PATH first, then derive from ffmpeg path."""
    path = shutil.which("ffprobe")
    if path:
        return path
    # imageio-ffmpeg ships ffmpeg but not ffprobe — derive path
    ffmpeg = get_ffmpeg_path()
    ffprobe = ffmpeg.replace("ffmpeg", "ffprobe")
    if os.path.isfile(ffprobe):
        return ffprobe
    return "ffprobe"


FFMPEG = get_ffmpeg_path()
FFPROBE = get_ffprobe_path()

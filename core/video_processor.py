import subprocess
import tempfile
from pathlib import Path
from typing import Callable

from core.audio_processor import process_audio
from core.config import TEMP_DIR_PREFIX, AudioConfig, VideoConfig

ProgressCallback = Callable[[float, str], None]


def _run_ffmpeg(args: list[str]) -> None:
    """Run ffmpeg command, raising on failure."""
    result = subprocess.run(
        ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"] + args,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(f"FFmpeg error: {result.stderr.strip()}")


def _has_audio_stream(video_path: str) -> bool:
    """Check if video file contains an audio stream."""
    result = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "a",
            "-show_entries",
            "stream=codec_type",
            "-of",
            "csv=p=0",
            video_path,
        ],
        capture_output=True,
        text=True,
    )
    return "audio" in result.stdout


def _extract_audio(video_path: str, output_path: str) -> None:
    """Extract audio track from video to WAV."""
    _run_ffmpeg(["-i", video_path, "-vn", "-acodec", "pcm_s16le", output_path])


def _merge_audio_video(
    video_path: str,
    audio_path: str,
    output_path: str,
    denoise_video: bool = False,
    hqdn3d_strength: str = "4:3:6:4",
) -> None:
    """Merge processed audio back into video, optionally applying video denoising."""
    args = ["-i", video_path, "-i", audio_path]

    if denoise_video:
        args += ["-vf", f"hqdn3d={hqdn3d_strength}"]
    else:
        # Copy video stream without re-encoding (fast)
        args += ["-c:v", "copy"]

    args += ["-map", "0:v:0", "-map", "1:a:0", "-shortest", output_path]
    _run_ffmpeg(args)


def process_video(
    input_path: str,
    config: VideoConfig | None = None,
    progress_callback: ProgressCallback | None = None,
) -> str:
    """
    Process video: remove audio noise and optionally denoise video.

    Args:
        input_path: Path to input video file.
        config: Video processing configuration.
        progress_callback: Optional callback(progress, message) for updates.

    Returns:
        Path to processed video file.
    """
    if config is None:
        config = VideoConfig()

    def report(progress: float, message: str) -> None:
        if progress_callback:
            progress_callback(progress, message)

    work_dir = tempfile.mkdtemp(prefix=TEMP_DIR_PREFIX)
    stem = Path(input_path).stem
    ext = Path(input_path).suffix or ".mp4"

    temp_audio = str(Path(work_dir) / "extracted_audio.wav")
    output_path = str(Path(work_dir) / f"{stem}_clean{ext}")

    has_audio = _has_audio_stream(input_path)

    if config.denoise_audio and has_audio:
        # Step 1: Extract audio
        report(0.1, "Извлечение аудио из видео...")
        _extract_audio(input_path, temp_audio)

        # Step 2: Process audio with noise reduction
        report(0.3, "Удаление шума из аудиодорожки...")
        processed_audio = process_audio(
            temp_audio,
            config=config.audio_config,
            output_dir=work_dir,
        )

        # Step 3: Merge cleaned audio back into video
        report(0.7, "Сборка видео...")
        _merge_audio_video(
            input_path,
            processed_audio,
            output_path,
            denoise_video=config.denoise_video,
            hqdn3d_strength=config.hqdn3d_strength,
        )
    elif config.denoise_video:
        # Video-only denoising, no audio processing
        report(0.2, "Применение видеофильтра...")
        args = ["-i", input_path, "-vf", f"hqdn3d={config.hqdn3d_strength}"]
        if has_audio:
            args += ["-c:a", "copy"]
        args.append(output_path)
        _run_ffmpeg(args)
    else:
        raise ValueError(
            "Нечего обрабатывать: и шумоподавление аудио, и видеофильтр отключены"
        )

    report(1.0, "Готово!")
    return output_path

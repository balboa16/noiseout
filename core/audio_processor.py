import subprocess
import tempfile
from pathlib import Path
from typing import Callable

import librosa
import noisereduce as nr
import numpy as np
import soundfile as sf

from core.config import FFMPEG, TEMP_DIR_PREFIX, AudioConfig

# Type alias for progress callback: (progress_fraction, status_message)
ProgressCallback = Callable[[float, str], None]


def process_audio(
    input_path: str,
    config: AudioConfig | None = None,
    output_dir: str | None = None,
    progress_callback: ProgressCallback | None = None,
) -> str:
    """
    Remove noise from an audio file.

    Args:
        input_path: Path to input audio file.
        config: Audio processing configuration.
        output_dir: Directory for output file (uses temp dir if None).
        progress_callback: Optional callback(progress, message) for updates.

    Returns:
        Path to the processed audio file (MP3 format, WAV fallback).
    """
    if config is None:
        config = AudioConfig()

    def report(progress: float, message: str) -> None:
        if progress_callback:
            progress_callback(progress, message)

    # Load audio, preserving original sample rate and channel layout
    report(0.1, "Загрузка аудиофайла...")
    audio_data, sample_rate = librosa.load(input_path, sr=None, mono=False)

    # Apply noise reduction
    report(0.3, "Удаление шума...")

    if audio_data.ndim == 1:
        # Mono audio
        reduced = nr.reduce_noise(
            y=audio_data,
            sr=sample_rate,
            stationary=config.stationary,
            prop_decrease=config.prop_decrease,
            n_fft=config.n_fft,
        )
    else:
        # Stereo/multichannel: process each channel separately
        channels = []
        num_channels = audio_data.shape[0]
        for i in range(num_channels):
            progress = 0.3 + (0.5 * i / num_channels)
            report(progress, f"Удаление шума (канал {i + 1}/{num_channels})...")
            ch = nr.reduce_noise(
                y=audio_data[i],
                sr=sample_rate,
                stationary=config.stationary,
                prop_decrease=config.prop_decrease,
                n_fft=config.n_fft,
            )
            channels.append(ch)
        reduced = np.stack(channels)

    # Save intermediate WAV, then convert to MP3
    report(0.85, "Сохранение результата...")

    stem = Path(input_path).stem
    if output_dir is None:
        output_dir = tempfile.mkdtemp(prefix=TEMP_DIR_PREFIX)

    wav_path = str(Path(output_dir) / f"{stem}_clean.wav")
    mp3_path = str(Path(output_dir) / f"{stem}_clean.mp3")

    # soundfile expects (samples, channels) for multichannel
    if reduced.ndim == 2:
        sf.write(wav_path, reduced.T, sample_rate)
    else:
        sf.write(wav_path, reduced, sample_rate)

    # Convert WAV → MP3 (192 kbps — good quality, small size)
    report(0.92, "Конвертация в MP3...")
    result = subprocess.run(
        [
            FFMPEG,
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            "-i",
            wav_path,
            "-b:a",
            "192k",
            mp3_path,
        ],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        # Fallback to WAV if MP3 conversion fails
        report(1.0, "Готово! (WAV — не удалось сконвертировать в MP3)")
        return wav_path

    report(1.0, "Готово!")
    return mp3_path

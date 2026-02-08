import os

from core.config import FFMPEG

# Ensure audioread/librosa can find ffmpeg for MP3/OGG decoding
ffmpeg_dir = os.path.dirname(FFMPEG)
if ffmpeg_dir and ffmpeg_dir not in os.environ.get("PATH", ""):
    os.environ["PATH"] = ffmpeg_dir + os.pathsep + os.environ.get("PATH", "")

from ui.gradio_app import create_app

app = create_app()
app.launch(
    server_name="0.0.0.0",
    server_port=int(os.environ.get("PORT", 7860)),
)

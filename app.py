import os

import gradio as gr

from ui.gradio_app import create_app

app = create_app()
app.launch(
    server_name="0.0.0.0",
    server_port=int(os.environ.get("PORT", 7860)),
    theme=gr.themes.Soft(),
)

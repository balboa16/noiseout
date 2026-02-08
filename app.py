import gradio as gr

from ui.gradio_app import create_app

app = create_app()
app.launch(theme=gr.themes.Soft())

import gradio as gr

from core.audio_processor import process_audio
from core.config import AudioConfig, VideoConfig
from core.file_utils import get_file_type, validate_file
from core.video_processor import process_video


def create_app() -> gr.Blocks:
    """Build and return the Gradio Blocks app with Russian UI."""

    with gr.Blocks(title="NoiseOut — Удаление шума", theme=gr.themes.Soft()) as app:
        gr.Markdown(
            "# NoiseOut — Удаление шума из аудио и видео\n"
            "Загрузите файл, настройте параметры и получите чистый звук."
        )

        with gr.Tabs():
            # ===== AUDIO TAB =====
            with gr.Tab("Аудио"):
                with gr.Row():
                    with gr.Column():
                        audio_input = gr.Audio(
                            label="Загрузите аудиофайл",
                            type="filepath",
                            sources=["upload", "microphone"],
                        )
                        audio_strength = gr.Slider(
                            minimum=0.0,
                            maximum=1.0,
                            value=0.8,
                            step=0.05,
                            label="Сила подавления шума",
                            info="0 = без изменений, 1 = максимальное подавление",
                        )
                        audio_mode = gr.Radio(
                            choices=["Авто (нестационарный)", "Постоянный шум"],
                            value="Авто (нестационарный)",
                            label="Тип шума",
                            info="«Постоянный» — для фонового гула, вентилятора и т.п.",
                        )
                        audio_btn = gr.Button("Убрать шум", variant="primary")

                    with gr.Column():
                        audio_output = gr.Audio(label="Результат", type="filepath")
                        audio_status = gr.Textbox(label="Статус", interactive=False)

            # ===== VIDEO TAB =====
            with gr.Tab("Видео"):
                with gr.Row():
                    with gr.Column():
                        video_input = gr.Video(label="Загрузите видеофайл")
                        video_audio_strength = gr.Slider(
                            minimum=0.0,
                            maximum=1.0,
                            value=0.8,
                            step=0.05,
                            label="Сила подавления шума (аудио)",
                        )
                        video_denoise_video = gr.Checkbox(
                            label="Также убрать визуальный шум (медленнее)",
                            value=False,
                        )
                        video_btn = gr.Button("Обработать видео", variant="primary")

                    with gr.Column():
                        video_output = gr.Video(label="Видео результат")
                        video_audio_output = gr.Audio(
                            label="Аудиодорожка (очищенная)", type="filepath"
                        )
                        video_status = gr.Textbox(label="Статус", interactive=False)

        gr.Markdown(
            "---\n"
            "Создано с помощью "
            "[noisereduce](https://github.com/timsainb/noisereduce) и FFmpeg"
        )

        # ===== HANDLERS =====

        def handle_audio(
            file_path: str | None,
            strength: float,
            mode: str,
            progress: gr.Progress = gr.Progress(),  # noqa: B008
        ) -> tuple[str | None, str]:
            if file_path is None:
                return None, "Пожалуйста, загрузите файл"

            is_valid, error = validate_file(file_path)
            if not is_valid:
                return None, f"Ошибка: {error}"

            file_type = get_file_type(file_path)
            if file_type != "audio":
                return (
                    None,
                    "Пожалуйста, загрузите аудиофайл (используйте вкладку «Видео» для видео)",
                )

            config = AudioConfig(
                prop_decrease=strength,
                stationary=(mode == "Постоянный шум"),
            )

            try:
                result = process_audio(
                    file_path,
                    config=config,
                    progress_callback=lambda p, msg: progress(p, desc=msg),
                )
                return result, "Готово!"
            except Exception as e:
                return None, f"Ошибка обработки: {e}"

        def handle_video(
            file_path: str | None,
            strength: float,
            denoise_vid: bool,
            progress: gr.Progress = gr.Progress(),  # noqa: B008
        ) -> tuple[str | None, str | None, str]:
            if file_path is None:
                return None, None, "Пожалуйста, загрузите файл"

            is_valid, error = validate_file(file_path)
            if not is_valid:
                return None, None, f"Ошибка: {error}"

            config = VideoConfig(
                denoise_audio=True,
                denoise_video=denoise_vid,
                audio_config=AudioConfig(prop_decrease=strength),
            )

            try:
                video_result, audio_result = process_video(
                    file_path,
                    config=config,
                    progress_callback=lambda p, msg: progress(p, desc=msg),
                )
                return video_result, audio_result, "Готово!"
            except Exception as e:
                return None, None, f"Ошибка обработки: {e}"

        audio_btn.click(
            fn=handle_audio,
            inputs=[audio_input, audio_strength, audio_mode],
            outputs=[audio_output, audio_status],
        )

        video_btn.click(
            fn=handle_video,
            inputs=[video_input, video_audio_strength, video_denoise_video],
            outputs=[video_output, video_audio_output, video_status],
        )

    return app

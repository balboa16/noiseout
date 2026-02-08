---
title: NoiseOut
emoji: "\U0001F509"
colorFrom: blue
colorTo: indigo
sdk: gradio
sdk_version: 5.12.0
app_file: app.py
pinned: false
license: mit
short_description: "Remove noise from audio and video files"
---

# NoiseOut — Удаление шума из аудио и видео

Загрузите аудио или видеофайл и получите очищенный от шума результат.

## Возможности

- Удаление шума из аудио (WAV, MP3, OGG, FLAC, M4A, AAC)
- Удаление шума из аудиодорожки видео (MP4, MKV, AVI, MOV, WEBM)
- Опциональное подавление визуального шума в видео
- Настраиваемая сила подавления шума

## Технологии

- [noisereduce](https://github.com/timsainb/noisereduce) — спектральное подавление шума
- [FFmpeg](https://ffmpeg.org/) — обработка видео
- [Gradio](https://gradio.app/) — веб-интерфейс

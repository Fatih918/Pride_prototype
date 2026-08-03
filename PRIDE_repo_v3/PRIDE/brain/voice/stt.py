"""
stt.py
Speech-to-text pakai faster-whisper (jalan lokal, tanpa API key,
latensi cukup rendah di CPU/GPU biasa). Untuk versi selalu-mendengar
(wake word), tambahkan lib wake-word terpisah (mis. openWakeWord) yang
memicu record() hanya saat trigger terdeteksi, supaya tidak transkrip
terus-menerus dan boros CPU.
"""

from __future__ import annotations
from faster_whisper import WhisperModel


class SpeechToText:
    def __init__(self, model_size: str = "base", device: str = "cpu", compute_type: str = "int8") -> None:
        self.model = WhisperModel(model_size, device=device, compute_type=compute_type)

    def transcribe_file(self, audio_path: str, language: str = "id") -> str:
        segments, _info = self.model.transcribe(audio_path, language=language)
        return " ".join(seg.text.strip() for seg in segments)


stt = SpeechToText()

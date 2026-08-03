"""
tts.py
Text-to-speech pakai Piper (ringan, jalan lokal, banyak pilihan suara).
Voice profile per-persona (Sloth/Pride/Lust) disimpan di dict supaya
saat user pindah UI, suara PRIDE ikut berubah karakter -- konsisten
dengan pengalaman visualnya.
"""

from __future__ import annotations
import subprocess
import tempfile
from pathlib import Path

VOICE_PROFILES = {
    "sloth": "id_ID-normal-medium",   # nada tenang, asisten biasa
    "pride": "id_ID-formal-medium",   # nada tegas & presisi, gaya Jarvis
    "lust": "id_ID-calm-medium",      # nada rapi, gaya akuntan/profesional
}


class TextToSpeech:
    def __init__(self, piper_binary: str = "piper") -> None:
        self.piper_binary = piper_binary

    def speak_to_file(self, text: str, persona: str = "sloth") -> Path:
        voice = VOICE_PROFILES.get(persona, VOICE_PROFILES["sloth"])
        out_path = Path(tempfile.gettempdir()) / f"pride_tts_{persona}.wav"

        subprocess.run(
            [self.piper_binary, "--model", voice, "--output_file", str(out_path)],
            input=text.encode("utf-8"),
            check=True,
        )
        return out_path


tts = TextToSpeech()

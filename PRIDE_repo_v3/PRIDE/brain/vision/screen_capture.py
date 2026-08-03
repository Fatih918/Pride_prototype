"""
screen_capture.py
"Bisa melihat layar" -> capture screen (mss, cepat & cross-platform)
lalu siap dianalisis (OCR / deteksi grafik). Analisis grafik detail
(chart -> angka) sengaja dipisah ke graph_analyzer.py supaya
screen_capture tetap ringan dan cuma tanggung jawab capture+encode.
"""

from __future__ import annotations
import base64
import io
import mss
import numpy as np
from PIL import Image


class ScreenCapture:
    def grab(self, monitor_index: int = 1) -> np.ndarray:
        with mss.mss() as sct:
            monitor = sct.monitors[monitor_index]
            shot = sct.grab(monitor)
            img = np.array(shot)  # BGRA
            return img

    def grab_as_base64_png(self, monitor_index: int = 1) -> str:
        img = self.grab(monitor_index)
        pil_img = Image.fromarray(img[:, :, [2, 1, 0]])  # BGRA -> RGB
        buf = io.BytesIO()
        pil_img.save(buf, format="PNG")
        return base64.b64encode(buf.getvalue()).decode("ascii")


screen_capture = ScreenCapture()

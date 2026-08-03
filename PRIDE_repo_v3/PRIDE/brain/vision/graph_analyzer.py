"""
graph_analyzer.py
Analisis grafik dari screenshot. Tahap awal: deteksi garis/bar pakai
OpenCV untuk estimasi tren (naik/turun/stagnan). Untuk pembacaan angka
presisi (axis label, legend), nanti tinggal disambungkan ke model vision
LLM (kirim base64 dari screen_capture -> minta model baca angkanya) --
fungsi analyze() sudah didesain untuk menerima hasil eksternal itu juga.
"""

from __future__ import annotations
import cv2
import numpy as np
from dataclasses import dataclass


@dataclass
class GraphInsight:
    trend: str  # "naik" | "turun" | "stagnan" | "tidak_terdeteksi"
    confidence: float
    note: str


class GraphAnalyzer:
    def analyze_region(self, bgra_image: np.ndarray) -> GraphInsight:
        gray = cv2.cvtColor(bgra_image, cv2.COLOR_BGRA2GRAY)
        edges = cv2.Canny(gray, 50, 150)

        # Ambil kolom dengan edge terbanyak per baris -> proxy garis tren
        ys, xs = np.where(edges > 0)
        if len(xs) < 20:
            return GraphInsight("tidak_terdeteksi", 0.0, "Tidak cukup garis terdeteksi di region ini.")

        # Fit garis linear sederhana pada titik edge (x, y)
        coeffs = np.polyfit(xs, ys, 1)
        slope = coeffs[0]

        # Ingat: origin gambar di kiri-atas, jadi slope negatif = tren naik secara visual
        if slope < -0.05:
            trend = "naik"
        elif slope > 0.05:
            trend = "turun"
        else:
            trend = "stagnan"

        confidence = min(1.0, len(xs) / 5000)
        return GraphInsight(trend, round(confidence, 2), f"slope={slope:.4f}")


graph_analyzer = GraphAnalyzer()

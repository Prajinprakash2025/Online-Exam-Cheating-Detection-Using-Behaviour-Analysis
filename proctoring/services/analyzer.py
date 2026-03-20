"""
Lightweight behavior analysis stubs.

This module keeps CPU requirements low for development by using simple Haar cascades
for face detection. Swap in MediaPipe / deep models as needed.
"""

from __future__ import annotations

import base64
import io
from dataclasses import dataclass
from typing import List, Tuple

import cv2
import numpy as np
from PIL import Image


@dataclass
class DetectionResult:
    events: List[Tuple[str, str]]  # (event_type, message)
    annotated_frame: bytes | None = None  # JPEG bytes


class BehaviorAnalyzer:
    def __init__(self) -> None:
        # Default OpenCV frontal face classifier; replace with MediaPipe for higher accuracy.
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")

    def decode_image(self, data_url: str) -> np.ndarray:
        """Decode base64 data URL to BGR image."""
        header, encoded = data_url.split(",", 1)
        img_bytes = base64.b64decode(encoded)
        image = Image.open(io.BytesIO(img_bytes)).convert("RGB")
        return cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)

    def analyze(self, data_url: str) -> DetectionResult:
        """Perform minimal detection; returns list of (event_type, message)."""
        frame = self.decode_image(data_url)
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5)

        events: List[Tuple[str, str]] = []
        if len(faces) == 0:
            events.append(("face_absent", "No face detected"))
        elif len(faces) > 1:
            events.append(("multi_face", "Multiple faces detected"))

        # Draw rectangles for quick visualization (optional)
        for (x, y, w, h) in faces:
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)

        annotated = None
        if events:
            _, buf = cv2.imencode(".jpg", frame)
            annotated = buf.tobytes()

        return DetectionResult(events=events, annotated_frame=annotated)

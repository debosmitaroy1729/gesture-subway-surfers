# src/hand_detector.py
"""
MediaPipe Hands wrapper — compatible with MediaPipe 0.10+ (Tasks API).

On first run, auto-downloads hand_landmarker.task (~8 MB) into models/.
"""

from __future__ import annotations
import logging
import os
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

import cv2
import mediapipe as mp
import numpy as np
from mediapipe.tasks.python import vision as mp_vision
from mediapipe.tasks.python.core import base_options as mp_base
from mediapipe.tasks.python.vision import (
    HandLandmarker,
    HandLandmarkerOptions,
    RunningMode,
)

from config import (
    MIN_DETECTION_CONF,
    MIN_TRACKING_CONF,
    MAX_NUM_HANDS,
    SHOW_OVERLAY,
)

logger = logging.getLogger(__name__)

# ── Model path ────────────────────────────────────────────────
_SRC_DIR   = Path(__file__).parent
_MODEL_DIR = _SRC_DIR.parent / "models"
_MODEL_PATH = _MODEL_DIR / "hand_landmarker.task"
_MODEL_URL  = (
    "https://storage.googleapis.com/mediapipe-models/"
    "hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"
)

# MediaPipe landmark index constants
WRIST       = 0
THUMB_TIP   = 4
INDEX_MCP   = 5
INDEX_TIP   = 8
MIDDLE_MCP  = 9
MIDDLE_TIP  = 12
RING_TIP    = 16
PINKY_TIP   = 20

# Connections for manual skeleton drawing (subset of 21 landmarks)
_HAND_CONNECTIONS = [
    (0,1),(1,2),(2,3),(3,4),       # thumb
    (0,5),(5,6),(6,7),(7,8),       # index
    (5,9),(9,10),(10,11),(11,12),  # middle
    (9,13),(13,14),(14,15),(15,16),# ring
    (13,17),(17,18),(18,19),(19,20),# pinky
    (0,17),                         # palm base
]


def _ensure_model() -> str:
    """Download hand_landmarker.task if not already present."""
    _MODEL_DIR.mkdir(parents=True, exist_ok=True)
    if not _MODEL_PATH.exists():
        print(f"\n[Setup] Downloading hand landmark model (~8 MB) to {_MODEL_PATH} ...")
        print(f"        URL: {_MODEL_URL}\n")
        try:
            urllib.request.urlretrieve(_MODEL_URL, str(_MODEL_PATH))
            print("[Setup] Download complete.\n")
        except Exception as e:
            raise RuntimeError(
                f"Failed to download model: {e}\n\n"
                f"Please manually download from:\n  {_MODEL_URL}\n"
                f"and save to:\n  {_MODEL_PATH}"
            ) from e
    return str(_MODEL_PATH)


@dataclass
class HandLandmarks:
    """
    Container for a single hand's 21 landmarks.
    points: ndarray shape (21, 3) — normalised x, y in [0,1], z = relative depth.
    handedness: 'Left' or 'Right'
    """
    points: np.ndarray
    handedness: str


class HandDetector:
    """
    MediaPipe 0.10+ Tasks API wrapper for hand landmark detection.

    Usage::
        with HandDetector() as detector:
            landmarks = detector.detect(bgr_frame)
    """

    def __init__(self) -> None:
        self._landmarker: Optional[HandLandmarker] = None

    def __enter__(self) -> "HandDetector":
        model_path = _ensure_model()
        options = HandLandmarkerOptions(
            base_options=mp_base.BaseOptions(model_asset_path=model_path),
            running_mode=RunningMode.IMAGE,
            num_hands=MAX_NUM_HANDS,
            min_hand_detection_confidence=MIN_DETECTION_CONF,
            min_hand_presence_confidence=MIN_TRACKING_CONF,
            min_tracking_confidence=MIN_TRACKING_CONF,
        )
        self._landmarker = HandLandmarker.create_from_options(options)
        logger.info("MediaPipe HandLandmarker initialised (Tasks API).")
        return self

    def __exit__(self, *_) -> None:
        if self._landmarker:
            self._landmarker.close()
            logger.info("MediaPipe HandLandmarker closed.")

    def detect(self, bgr_frame: np.ndarray, draw: bool = True) -> Optional[HandLandmarks]:
        """
        Detect hand landmarks in a BGR frame.
        Returns HandLandmarks for the first hand found, or None.
        """
        if self._landmarker is None:
            raise RuntimeError("HandDetector must be used as a context manager.")

        rgb = cv2.cvtColor(bgr_frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        result = self._landmarker.detect(mp_image)

        if not result.hand_landmarks:
            return None

        # First detected hand
        lms = result.hand_landmarks[0]          # list of 21 NormalizedLandmark
        hand_label = (
            result.handedness[0][0].display_name
            if result.handedness else "Unknown"
        )

        points = np.array(
            [[lm.x, lm.y, lm.z] for lm in lms],
            dtype=np.float32,
        )  # shape (21, 3)

        if draw and SHOW_OVERLAY:
            self._draw_skeleton(bgr_frame, points)

        return HandLandmarks(points=points, handedness=hand_label)

    # ── Drawing ───────────────────────────────────────────────

    @staticmethod
    def _draw_skeleton(frame: np.ndarray, points: np.ndarray) -> None:
        h, w = frame.shape[:2]
        px = [(int(points[i, 0] * w), int(points[i, 1] * h)) for i in range(21)]

        # Connections
        for a, b in _HAND_CONNECTIONS:
            cv2.line(frame, px[a], px[b], (0, 200, 100), 2, cv2.LINE_AA)

        # Landmark dots
        for i, (x, y) in enumerate(px):
            radius = 5 if i in (0, 4, 8, 12, 16, 20) else 3
            cv2.circle(frame, (x, y), radius, (255, 255, 255), -1)
            cv2.circle(frame, (x, y), radius, (0, 180, 90),    1)

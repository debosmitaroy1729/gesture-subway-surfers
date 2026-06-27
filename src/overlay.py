# src/overlay.py
"""
HUD drawing utilities for the webcam feed window.

Draws:
  - Current gesture label (top-left)
  - FPS counter (top-right)
  - Debug feature values (bottom-left, when debug=True)
  - Cooldown bar (bottom-right strip)
"""

from __future__ import annotations
import time
from collections import deque
from typing import Optional

import cv2
import numpy as np

from gesture_classifier import Gesture
from config import (
    OVERLAY_FONT_SCALE, OVERLAY_THICKNESS,
    COLOR_ACTIVE, COLOR_IDLE, COLOR_DEBUG,
)

_FONT = cv2.FONT_HERSHEY_SIMPLEX
_GESTURE_EMOJI: dict[Gesture, str] = {
    Gesture.JUMP:       "JUMP   ↑",
    Gesture.DUCK:       "DUCK   ↓",
    Gesture.LANE_LEFT:  "LEFT   ←",
    Gesture.LANE_RIGHT: "RIGHT  →",
    Gesture.NONE:       "—",
}


class Overlay:
    """
    Stateful overlay renderer (tracks FPS internally).

    Usage::

        overlay = Overlay()
        while True:
            overlay.draw(frame, gesture=Gesture.JUMP, debug_info={})
            cv2.imshow("Gesture Controller", frame)
    """

    def __init__(self, fps_window: int = 30) -> None:
        self._frame_times: deque[float] = deque(maxlen=fps_window)

    # ── Public API ────────────────────────────────────────────

    def draw(
        self,
        frame: np.ndarray,
        gesture: Gesture,
        debug_info: Optional[dict] = None,
    ) -> None:
        """
        Draw all HUD elements onto `frame` in-place.

        Args:
            frame:      BGR image (modified in-place).
            gesture:    Current classified gesture.
            debug_info: Optional dict from GestureClassifier.debug_features().
        """
        self._frame_times.append(time.perf_counter())
        h, w = frame.shape[:2]

        self._draw_gesture_label(frame, gesture, w)
        self._draw_fps(frame, w)

        if debug_info:
            self._draw_debug(frame, debug_info, h)

        self._draw_border(frame, gesture, h, w)

    # ── Private helpers ───────────────────────────────────────

    def _draw_gesture_label(self, frame, gesture: Gesture, w: int) -> None:
        label = _GESTURE_EMOJI.get(gesture, "?")
        color = COLOR_ACTIVE if gesture != Gesture.NONE else COLOR_IDLE
        cv2.putText(
            frame, label,
            (20, 50),
            _FONT, OVERLAY_FONT_SCALE * 1.4,
            color, OVERLAY_THICKNESS + 1, cv2.LINE_AA,
        )

    def _draw_fps(self, frame, w: int) -> None:
        fps = self._compute_fps()
        text = f"FPS: {fps:.0f}"
        (tw, _), _ = cv2.getTextSize(text, _FONT, OVERLAY_FONT_SCALE * 0.8, OVERLAY_THICKNESS)
        cv2.putText(
            frame, text,
            (w - tw - 20, 35),
            _FONT, OVERLAY_FONT_SCALE * 0.8,
            COLOR_IDLE, OVERLAY_THICKNESS, cv2.LINE_AA,
        )

    def _draw_debug(self, frame, info: dict, h: int) -> None:
        y = h - 20 - (len(info) - 1) * 28
        for key, val in info.items():
            cv2.putText(
                frame, f"{key}: {val}",
                (15, y),
                _FONT, OVERLAY_FONT_SCALE * 0.65,
                COLOR_DEBUG, 1, cv2.LINE_AA,
            )
            y += 28

    def _draw_border(self, frame, gesture: Gesture, h: int, w: int) -> None:
        """Flash a coloured border when a game action fires."""
        if gesture == Gesture.NONE:
            return
        color = COLOR_ACTIVE
        thickness = 8
        cv2.rectangle(frame, (0, 0), (w - 1, h - 1), color, thickness)

    def _compute_fps(self) -> float:
        if len(self._frame_times) < 2:
            return 0.0
        span = self._frame_times[-1] - self._frame_times[0]
        return (len(self._frame_times) - 1) / span if span > 0 else 0.0

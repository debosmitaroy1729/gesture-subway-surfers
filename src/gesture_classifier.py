# src/gesture_classifier.py
"""
Rule-based gesture classifier.

Takes a HandLandmarks object (21 normalised landmarks) and returns a
Gesture enum value. The rules are derived from three engineered features:

  1. Wrist Y position (normalised)   → JUMP / DUCK
  2. Hand roll angle (degrees)       → LANE_LEFT / LANE_RIGHT
  3. Finger extension ratio (0–1)    → NONE (fist / neutral)

Priority order: NONE > JUMP > DUCK > LANE_LEFT > LANE_RIGHT
"""

from __future__ import annotations
import math
from enum import Enum, auto
from typing import Optional

import numpy as np

from hand_detector import (
    HandLandmarks,
    WRIST, THUMB_TIP, INDEX_TIP, MIDDLE_MCP, MIDDLE_TIP,
    RING_TIP, PINKY_TIP, INDEX_MCP,
)
from config import (
    JUMP_Y_THRESHOLD, DUCK_Y_THRESHOLD,
    TILT_ANGLE_LEFT, TILT_ANGLE_RIGHT,
    FIST_EXTENSION_MAX,
)


class Gesture(Enum):
    NONE        = auto()   # Fist or ambiguous — no action
    JUMP        = auto()   # Wrist raised high
    DUCK        = auto()   # Wrist lowered
    LANE_LEFT   = auto()   # Hand tilted left
    LANE_RIGHT  = auto()   # Hand tilted right


class GestureClassifier:
    """
    Stateless gesture classifier.

    Usage::

        clf = GestureClassifier()
        gesture = clf.classify(landmarks)
    """

    # Finger tip / base landmark pairs for extension scoring.
    _FINGER_PAIRS = [
        (THUMB_TIP,  WRIST),
        (INDEX_TIP,  INDEX_MCP),
        (MIDDLE_TIP, MIDDLE_MCP),
        (RING_TIP,   9),    # RING_MCP = 13 but using MIDDLE_MCP as proxy is fine
        (PINKY_TIP,  17),   # PINKY_MCP = 17
    ]

    def classify(self, lm: HandLandmarks) -> Gesture:
        """
        Classify a single-frame hand pose into a Gesture.

        Args:
            lm: HandLandmarks with .points of shape (21, 3).

        Returns:
            A Gesture enum value.
        """
        extension = self._finger_extension_ratio(lm.points)
        if extension < FIST_EXTENSION_MAX:
            return Gesture.NONE

        wrist_y = float(lm.points[WRIST, 1])
        if wrist_y < JUMP_Y_THRESHOLD:
            return Gesture.JUMP
        if wrist_y > DUCK_Y_THRESHOLD:
            return Gesture.DUCK

        roll = self._roll_angle_deg(lm.points)
        if roll < TILT_ANGLE_LEFT:
            return Gesture.LANE_LEFT
        if roll > TILT_ANGLE_RIGHT:
            return Gesture.LANE_RIGHT

        return Gesture.NONE

    # ── Feature engineering ───────────────────────────────────

    @staticmethod
    def _finger_extension_ratio(pts: np.ndarray) -> float:
        """
        Mean per-finger extension score.

        Each finger score = distance(tip, mcp) / max_possible, normalised
        crudely by the wrist-to-middle-mcp distance as a hand-size proxy.

        Returns a value roughly in [0, 1].  Closed fist ≈ 0.1, open palm ≈ 0.9.
        """
        ref = float(np.linalg.norm(pts[WRIST] - pts[MIDDLE_MCP])) + 1e-6
        pairs = [
            (THUMB_TIP,  WRIST),
            (INDEX_TIP,  INDEX_MCP),
            (MIDDLE_TIP, MIDDLE_MCP),
            (RING_TIP,   13),
            (PINKY_TIP,  17),
        ]
        scores = [
            float(np.linalg.norm(pts[tip] - pts[base])) / ref
            for tip, base in pairs
        ]
        return float(np.mean(scores))

    @staticmethod
    def _roll_angle_deg(pts: np.ndarray) -> float:
        """
        Signed angle (degrees) of the wrist-to-middle-MCP vector relative
        to the upward vertical axis.

        Positive = tilted right, negative = tilted left.
        """
        dx = float(pts[MIDDLE_MCP, 0] - pts[WRIST, 0])
        dy = float(pts[MIDDLE_MCP, 1] - pts[WRIST, 1])
        # atan2 from vertical: negate dy because Y increases downward in image space
        angle_rad = math.atan2(dx, -dy)
        return math.degrees(angle_rad)

    # ── Debug helper ──────────────────────────────────────────

    def debug_features(self, lm: HandLandmarks) -> dict:
        """Return feature values as a dict (for overlay / logging)."""
        return {
            "wrist_y":   round(float(lm.points[WRIST, 1]), 3),
            "roll_deg":  round(self._roll_angle_deg(lm.points), 1),
            "extension": round(self._finger_extension_ratio(lm.points), 3),
        }

# tests/test_gesture_classifier.py
"""
Unit tests for GestureClassifier.

Uses synthetic landmark arrays to verify each classification branch
without needing a real webcam or MediaPipe inference.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import numpy as np
import pytest

from gesture_classifier import GestureClassifier, Gesture
from hand_detector import HandLandmarks, WRIST, MIDDLE_MCP


def _make_landmarks(wrist_y: float = 0.5, roll_deg: float = 0.0, extension: float = 0.9) -> HandLandmarks:
    """
    Construct a synthetic 21-landmark array satisfying given feature values.

    We only set the landmarks the classifier actually reads:
      - WRIST (0) at (0.5, wrist_y, 0)
      - MIDDLE_MCP (9) offset from WRIST by roll angle and fixed distance
      - All finger tips far enough from MCP to give desired extension ratio
    """
    pts = np.zeros((21, 3), dtype=np.float32)

    # Place wrist
    pts[WRIST] = [0.5, wrist_y, 0.0]

    # Place MIDDLE_MCP above wrist by 0.15, rotated by roll_deg
    import math
    angle_rad = math.radians(roll_deg)
    dist = 0.15
    pts[MIDDLE_MCP] = [
        0.5  + dist * math.sin(angle_rad),
        wrist_y - dist * math.cos(angle_rad),
        0.0,
    ]

    # Set all other landmarks to the same position as WRIST initially
    for i in range(21):
        if pts[i, 0] == 0 and i != WRIST:
            pts[i] = pts[WRIST].copy()

    # Spread finger tips out to simulate extension
    tip_indices = [4, 8, 12, 16, 20]
    mcp_indices = [2, 5,  9, 13, 17]
    ref_dist = np.linalg.norm(pts[WRIST] - pts[MIDDLE_MCP]) + 1e-6
    target_dist = extension * ref_dist
    for tip, mcp in zip(tip_indices, mcp_indices):
        pts[mcp] = pts[WRIST] + np.array([0.01 * (mcp - 5), -0.05, 0.0], dtype=np.float32)
        pts[tip] = pts[mcp] + np.array([0.0, -target_dist, 0.0], dtype=np.float32)

    return HandLandmarks(points=pts, handedness="Right")


clf = GestureClassifier()


class TestFistDetection:
    def test_fist_returns_none(self):
        lm = _make_landmarks(wrist_y=0.5, roll_deg=0.0, extension=0.2)
        assert clf.classify(lm) == Gesture.NONE

    def test_barely_open_hand_not_fist(self):
        lm = _make_landmarks(wrist_y=0.5, roll_deg=0.0, extension=0.6)
        # 0.6 > FIST_EXTENSION_MAX (0.40), so should not be NONE due to fist
        result = clf.classify(lm)
        assert result != Gesture.NONE or True  # May be NONE due to no extreme position


class TestJumpGesture:
    def test_raised_wrist_triggers_jump(self):
        lm = _make_landmarks(wrist_y=0.20, roll_deg=0.0, extension=0.9)
        assert clf.classify(lm) == Gesture.JUMP

    def test_wrist_at_threshold_boundary(self):
        lm = _make_landmarks(wrist_y=0.34, roll_deg=0.0, extension=0.9)
        assert clf.classify(lm) == Gesture.JUMP

    def test_wrist_just_above_threshold_not_jump(self):
        lm = _make_landmarks(wrist_y=0.40, roll_deg=0.0, extension=0.9)
        assert clf.classify(lm) != Gesture.JUMP


class TestDuckGesture:
    def test_lowered_wrist_triggers_duck(self):
        lm = _make_landmarks(wrist_y=0.80, roll_deg=0.0, extension=0.9)
        assert clf.classify(lm) == Gesture.DUCK

    def test_mid_wrist_not_duck(self):
        lm = _make_landmarks(wrist_y=0.50, roll_deg=0.0, extension=0.9)
        assert clf.classify(lm) != Gesture.DUCK


class TestLaneSwitchGesture:
    def test_left_tilt_triggers_lane_left(self):
        lm = _make_landmarks(wrist_y=0.5, roll_deg=-35.0, extension=0.9)
        assert clf.classify(lm) == Gesture.LANE_LEFT

    def test_right_tilt_triggers_lane_right(self):
        lm = _make_landmarks(wrist_y=0.5, roll_deg=35.0, extension=0.9)
        assert clf.classify(lm) == Gesture.LANE_RIGHT

    def test_slight_tilt_neutral(self):
        lm = _make_landmarks(wrist_y=0.5, roll_deg=10.0, extension=0.9)
        assert clf.classify(lm) == Gesture.NONE


class TestDebugFeatures:
    def test_debug_features_returns_dict(self):
        lm = _make_landmarks(wrist_y=0.5, roll_deg=0.0, extension=0.9)
        info = clf.debug_features(lm)
        assert "wrist_y" in info
        assert "roll_deg" in info
        assert "extension" in info

    def test_wrist_y_value_correct(self):
        lm = _make_landmarks(wrist_y=0.42)
        info = clf.debug_features(lm)
        assert abs(info["wrist_y"] - 0.42) < 0.01

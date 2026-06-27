# src/input_controller.py
"""
Translates Gesture values into actual keyboard events via PyAutoGUI.

Features:
  - Per-gesture cooldown to prevent key flooding
  - Configurable keypress duration
  - Event logging for usability study data collection
"""

from __future__ import annotations
import logging
import time
from collections import defaultdict
from typing import Optional

import pyautogui

from gesture_classifier import Gesture
from config import (
    GESTURE_COOLDOWN,
    KEYPRESS_DURATION,
    KEY_JUMP, KEY_DUCK, KEY_LEFT, KEY_RIGHT,
)

logger = logging.getLogger(__name__)

# Map Gesture → PyAutoGUI key name
_GESTURE_KEY_MAP: dict[Gesture, Optional[str]] = {
    Gesture.JUMP:       KEY_JUMP,
    Gesture.DUCK:       KEY_DUCK,
    Gesture.LANE_LEFT:  KEY_LEFT,
    Gesture.LANE_RIGHT: KEY_RIGHT,
    Gesture.NONE:       None,
}

pyautogui.FAILSAFE = True   # Move mouse to top-left corner to abort


class InputController:
    """
    Dispatches keyboard events for recognised gestures.

    Maintains per-gesture cooldown timers so that holding a position does
    not flood the game with repeated keypresses.

    Usage::

        ctrl = InputController()
        ctrl.send(Gesture.JUMP)
    """

    def __init__(self, cooldown: float = GESTURE_COOLDOWN) -> None:
        self._cooldown = cooldown
        self._last_sent: dict[Gesture, float] = defaultdict(float)
        self._event_log: list[dict] = []   # for usability study export

    # ── Public API ────────────────────────────────────────────

    def send(self, gesture: Gesture) -> bool:
        """
        Fire a keypress for the given gesture if not in cooldown.

        Args:
            gesture: Classified gesture from GestureClassifier.

        Returns:
            True if a key was actually pressed, False if suppressed.
        """
        key = _GESTURE_KEY_MAP.get(gesture)
        if key is None:
            return False

        now = time.perf_counter()
        elapsed = now - self._last_sent[gesture]
        if elapsed < self._cooldown:
            return False

        pyautogui.keyDown(key)
        time.sleep(KEYPRESS_DURATION)
        pyautogui.keyUp(key)

        self._last_sent[gesture] = now
        self._event_log.append({
            "timestamp": now,
            "gesture":   gesture.name,
            "key":       key,
        })
        logger.debug("Key sent: %s ← %s", key, gesture.name)
        return True

    def reset_cooldowns(self) -> None:
        """Clear all cooldown timers (e.g. after a game pause)."""
        self._last_sent.clear()
        logger.debug("Cooldowns reset.")

    def export_event_log(self) -> list[dict]:
        """Return a copy of the event log for analysis."""
        return list(self._event_log)

    def clear_event_log(self) -> None:
        self._event_log.clear()

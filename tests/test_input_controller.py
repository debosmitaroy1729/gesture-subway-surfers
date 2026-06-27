# tests/test_input_controller.py
"""
Unit tests for InputController.

PyAutoGUI keypresses are mocked so tests run headlessly on CI.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import time
from unittest.mock import MagicMock, patch, call

import pytest

from gesture_classifier import Gesture
from input_controller import InputController


@pytest.fixture()
def ctrl():
    return InputController(cooldown=0.2)


class TestKeySending:
    @patch("input_controller.pyautogui.keyDown")
    @patch("input_controller.pyautogui.keyUp")
    @patch("input_controller.time.sleep")
    def test_jump_sends_up_key(self, mock_sleep, mock_up, mock_down, ctrl):
        result = ctrl.send(Gesture.JUMP)
        assert result is True
        mock_down.assert_called_once_with("up")
        mock_up.assert_called_once_with("up")

    @patch("input_controller.pyautogui.keyDown")
    @patch("input_controller.pyautogui.keyUp")
    @patch("input_controller.time.sleep")
    def test_duck_sends_down_key(self, mock_sleep, mock_up, mock_down, ctrl):
        ctrl.send(Gesture.DUCK)
        mock_down.assert_called_with("down")

    @patch("input_controller.pyautogui.keyDown")
    @patch("input_controller.pyautogui.keyUp")
    @patch("input_controller.time.sleep")
    def test_none_gesture_sends_no_key(self, mock_sleep, mock_up, mock_down, ctrl):
        result = ctrl.send(Gesture.NONE)
        assert result is False
        mock_down.assert_not_called()


class TestCooldown:
    @patch("input_controller.pyautogui.keyDown")
    @patch("input_controller.pyautogui.keyUp")
    @patch("input_controller.time.sleep")
    def test_rapid_repeat_suppressed(self, mock_sleep, mock_up, mock_down, ctrl):
        ctrl.send(Gesture.JUMP)
        result = ctrl.send(Gesture.JUMP)  # immediate second call
        assert result is False
        assert mock_down.call_count == 1  # only one keypress fired

    @patch("input_controller.pyautogui.keyDown")
    @patch("input_controller.pyautogui.keyUp")
    @patch("input_controller.time.sleep")
    def test_different_gestures_not_blocked(self, mock_sleep, mock_up, mock_down, ctrl):
        ctrl.send(Gesture.JUMP)
        result = ctrl.send(Gesture.LANE_LEFT)  # different gesture — should fire
        assert result is True

    @patch("input_controller.pyautogui.keyDown")
    @patch("input_controller.pyautogui.keyUp")
    @patch("input_controller.time.sleep")
    def test_reset_clears_cooldowns(self, mock_sleep, mock_up, mock_down, ctrl):
        ctrl.send(Gesture.JUMP)
        ctrl.reset_cooldowns()
        result = ctrl.send(Gesture.JUMP)  # should now fire again
        assert result is True


class TestEventLog:
    @patch("input_controller.pyautogui.keyDown")
    @patch("input_controller.pyautogui.keyUp")
    @patch("input_controller.time.sleep")
    def test_event_log_grows(self, mock_sleep, mock_up, mock_down, ctrl):
        ctrl.send(Gesture.JUMP)
        ctrl.send(Gesture.LANE_LEFT)
        log = ctrl.export_event_log()
        assert len(log) == 2
        assert log[0]["gesture"] == "JUMP"
        assert log[1]["gesture"] == "LANE_LEFT"

    @patch("input_controller.pyautogui.keyDown")
    @patch("input_controller.pyautogui.keyUp")
    @patch("input_controller.time.sleep")
    def test_clear_event_log(self, mock_sleep, mock_up, mock_down, ctrl):
        ctrl.send(Gesture.DUCK)
        ctrl.clear_event_log()
        assert ctrl.export_event_log() == []

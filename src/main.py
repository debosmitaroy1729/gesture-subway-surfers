#!/usr/bin/env python3
# src/main.py
"""
Gesture-Controlled Subway Surfers — Entry Point
================================================

Run with:
    python src/main.py [options]

Press 'q' in the gesture window to quit.
Press 'd' to toggle debug overlay.
Press 'p' to pause/resume gesture detection.
Press 'r' to reset cooldown timers.
"""

from __future__ import annotations
import argparse
import logging
import sys
import time

import cv2

# Local imports (run from repo root so 'src' is on sys.path via -m or direct)
import os; sys.path.insert(0, os.path.dirname(__file__))  # noqa: E702

import config
from hand_detector import HandDetector
from gesture_classifier import Gesture, GestureClassifier
from input_controller import InputController
from overlay import Overlay


# ── CLI ───────────────────────────────────────────────────────

def _parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Control Subway Surfers with hand gestures.",
    )
    p.add_argument("--camera",    type=int,   default=config.CAMERA_INDEX,  help="Webcam device index")
    p.add_argument("--fps",       type=int,   default=config.TARGET_FPS,    help="Target capture FPS")
    p.add_argument("--cooldown",  type=float, default=config.GESTURE_COOLDOWN, help="Gesture cooldown (s)")
    p.add_argument("--no-overlay", action="store_true", help="Disable HUD for minimum latency")
    p.add_argument("--debug",     action="store_true",  help="Enable debug overlay + verbose logging")
    return p.parse_args()


# ── Main loop ─────────────────────────────────────────────────

def main() -> None:
    args = _parse_args()

    # Apply CLI overrides to config module (shared by all submodules)
    config.CAMERA_INDEX    = args.camera
    config.TARGET_FPS      = args.fps
    config.GESTURE_COOLDOWN = args.cooldown
    if args.no_overlay:
        config.SHOW_OVERLAY = False

    log_level = logging.DEBUG if args.debug else logging.INFO
    logging.basicConfig(
        level=log_level,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%H:%M:%S",
    )
    logger = logging.getLogger("main")

    # ── Initialise components ────────────────────────────────
    cap = cv2.VideoCapture(args.camera)
    if not cap.isOpened():
        logger.error("Cannot open camera %d. Exiting.", args.camera)
        sys.exit(1)

    cap.set(cv2.CAP_PROP_FRAME_WIDTH,  config.FRAME_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config.FRAME_HEIGHT)
    cap.set(cv2.CAP_PROP_FPS, args.fps)

    classifier  = GestureClassifier()
    controller  = InputController(cooldown=args.cooldown)
    overlay_hud = Overlay()

    paused      = False
    debug_mode  = args.debug
    frame_delay = 1.0 / args.fps

    logger.info("Starting gesture controller. Press 'q' to quit.")
    print("\n  🎮  Gesture-Controlled Subway Surfers  🎮")
    print("  ──────────────────────────────────────────")
    print("  Raise hand high     → JUMP")
    print("  Lower hand          → DUCK")
    print("  Tilt hand left      → LANE LEFT")
    print("  Tilt hand right     → LANE RIGHT")
    print("  Fist / no hand      → no action")
    print("  ──────────────────────────────────────────")
    print("  [q] Quit  [d] Debug  [p] Pause  [r] Reset\n")

    with HandDetector() as detector:
        while True:
            t0 = time.perf_counter()

            ret, frame = cap.read()
            if not ret:
                logger.warning("Frame read failed — skipping.")
                continue

            # Mirror so it feels like a mirror / selfie view
            frame = cv2.flip(frame, 1)

            gesture = Gesture.NONE

            if not paused:
                landmarks = detector.detect(frame, draw=config.SHOW_OVERLAY)
                if landmarks:
                    gesture = classifier.classify(landmarks)
                    controller.send(gesture)

                    if debug_mode and config.SHOW_OVERLAY:
                        dbg = classifier.debug_features(landmarks)
                        overlay_hud.draw(frame, gesture, debug_info=dbg)
                    elif config.SHOW_OVERLAY:
                        overlay_hud.draw(frame, gesture)
                else:
                    if config.SHOW_OVERLAY:
                        overlay_hud.draw(frame, Gesture.NONE)
            else:
                # Draw "PAUSED" banner
                cv2.putText(
                    frame, "PAUSED",
                    (frame.shape[1] // 2 - 80, frame.shape[0] // 2),
                    cv2.FONT_HERSHEY_SIMPLEX, 2.0, (0, 100, 255), 4, cv2.LINE_AA,
                )

            cv2.imshow("Gesture Controller  |  press q to quit", frame)

            # ── Key handling ──────────────────────────────────
            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                break
            elif key == ord("d"):
                debug_mode = not debug_mode
                logger.info("Debug mode: %s", "ON" if debug_mode else "OFF")
            elif key == ord("p"):
                paused = not paused
                logger.info("Detection: %s", "PAUSED" if paused else "RUNNING")
            elif key == ord("r"):
                controller.reset_cooldowns()

            # Throttle to target FPS
            elapsed = time.perf_counter() - t0
            sleep_for = frame_delay - elapsed
            if sleep_for > 0:
                time.sleep(sleep_for)

    cap.release()
    cv2.destroyAllWindows()
    logger.info("Gesture controller stopped. Total events: %d", len(controller.export_event_log()))


if __name__ == "__main__":
    main()

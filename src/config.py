# src/config.py
# ─────────────────────────────────────────────────────────────
# Central configuration for Gesture-Controlled Subway Surfers.
# Tune thresholds here without touching core logic.
# ─────────────────────────────────────────────────────────────

# ── Camera ────────────────────────────────────────────────────
CAMERA_INDEX  = 0      # Device index (0 = default webcam)
FRAME_WIDTH   = 640    # Capture width  (px)
FRAME_HEIGHT  = 480    # Capture height (px)
TARGET_FPS    = 30     # Desired capture frame rate

# ── MediaPipe Hands ───────────────────────────────────────────
MODEL_COMPLEXITY      = 1     # 0 (fast) | 1 (balanced) | 2 (accurate)
MIN_DETECTION_CONF    = 0.75  # Initial hand detection threshold (0–1)
MIN_TRACKING_CONF     = 0.60  # Subsequent tracking threshold (0–1)
MAX_NUM_HANDS         = 1     # Only track one hand for lower latency

# ── Gesture thresholds ────────────────────────────────────────
# All Y values are normalised (0 = top of frame, 1 = bottom).
# Wrist landmark index = 0.

JUMP_Y_THRESHOLD     = 0.35   # Wrist Y below this  → JUMP
DUCK_Y_THRESHOLD     = 0.65   # Wrist Y above this  → DUCK

# Hand roll: signed angle of (wrist → middle-finger-MCP) vector
# relative to vertical axis (degrees).
TILT_ANGLE_LEFT      = -25    # Roll more negative than this → LANE LEFT
TILT_ANGLE_RIGHT     =  25    # Roll more positive than this → LANE RIGHT

# Finger extension ratio: mean of 5 per-finger extension scores (0–1).
# A closed fist has a ratio near 0.
FIST_EXTENSION_MAX   = 0.40   # Below this  → treat as FIST (no action)

# ── Input controller ─────────────────────────────────────────
GESTURE_COOLDOWN     = 0.30   # Minimum seconds between identical keypresses
KEYPRESS_DURATION    = 0.05   # How long each virtual key is held down (s)

# Key mappings  (PyAutoGUI key names)
KEY_JUMP             = "up"
KEY_DUCK             = "down"
KEY_LEFT             = "left"
KEY_RIGHT            = "right"

# ── Overlay / HUD ─────────────────────────────────────────────
SHOW_OVERLAY         = True   # Draw skeleton + gesture label on feed
OVERLAY_FONT_SCALE   = 1.0
OVERLAY_THICKNESS    = 2
COLOR_ACTIVE         = (0, 255, 128)   # BGR – gesture active
COLOR_IDLE           = (200, 200, 200) # BGR – no gesture
COLOR_DEBUG          = (255, 200,   0) # BGR – debug text

# ── Logging ───────────────────────────────────────────────────
LOG_LEVEL            = "INFO"   # DEBUG | INFO | WARNING | ERROR

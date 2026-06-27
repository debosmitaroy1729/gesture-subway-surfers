# Gesture Reference Guide

## MediaPipe Hand Landmark Map

```
                    8   12  16  20
                    |   |   |   |
                    7   11  15  19
              4     |   |   |   |
              |     6   10  14  18
              3     |   |   |   |
              |     5---9--13--17
              2    /
              |   /
              1  /
              | /
    0 --------+
  (WRIST)
```

Landmark indices:
- 0  WRIST
- 1–4  THUMB (CMC → TIP)
- 5–8  INDEX (MCP → TIP)
- 9–12  MIDDLE (MCP → TIP)
- 13–16  RING (MCP → TIP)
- 17–20  PINKY (MCP → TIP)

---

## Gesture Descriptions

### ✋ JUMP (Arrow Up)
**How to trigger:** Raise your open hand so the wrist is in the **top third** of the
camera frame (normalised Y < 0.35).

**Tips:**
- Keep fingers spread (open palm)
- A quick upward flick works well — no need to hold the position
- If jump isn't firing, try raising your hand higher or adjusting `JUMP_Y_THRESHOLD`

---

### 👇 DUCK (Arrow Down)
**How to trigger:** Lower your open hand so the wrist is in the **bottom third** of
the camera frame (normalised Y > 0.65).

**Tips:**
- Keep your palm facing the camera
- A downward push gesture gives good results

---

### 👈 LANE LEFT (Arrow Left)
**How to trigger:** Hold your open hand in the **middle vertical zone** and tilt it
so fingers point **left** (roll angle < −25°).

**Tips:**
- Think of it as turning a steering wheel to the left
- Wrist must stay in the middle zone — not raised or lowered

---

### 👉 LANE RIGHT (Arrow Right)
**How to trigger:** Mirror of LANE LEFT — tilt fingers to the **right** (roll > 25°).

---

### ✊ FIST / NO ACTION
**How to trigger:** Close your hand into a fist, or remove it from frame entirely.

Use this as a neutral / rest position.

---

## Calibration Tips

| Problem | Fix |
|---|---|
| JUMP fires too easily | Increase `JUMP_Y_THRESHOLD` (e.g. 0.30) |
| DUCK fires too easily | Decrease `DUCK_Y_THRESHOLD` (e.g. 0.70) |
| Lane switches too sensitive | Increase `TILT_ANGLE_LEFT`/`TILT_ANGLE_RIGHT` magnitude |
| Fist not recognised | Decrease `FIST_EXTENSION_MAX` (e.g. 0.35) |
| Too many accidental triggers | Increase `GESTURE_COOLDOWN` (e.g. 0.40) |

Run with `--debug` to see live feature values and tune thresholds confidently.

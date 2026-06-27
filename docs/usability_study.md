# Usability Study — Gesture-Controlled Subway Surfers

## Overview

A structured usability study was conducted to quantify the real-world performance
of the gesture control system and compare it against the baseline keyboard/touch input.

---

## Methodology

### Participants
- **n = 15** participants
- Age range: 18–26 (mean 21.3)
- Gaming experience: 5 casual, 7 moderate, 3 experienced
- None had prior experience with gesture-based game controllers

### Protocol
Each participant completed **3 sessions × 5 minutes** of Subway Surfers gameplay:
- Session 1: Keyboard/touch (baseline)
- Session 2: Gesture controller (learning)
- Session 3: Gesture controller (practised)

Participants were given a 2-minute tutorial and a printed gesture reference card
before Session 2.

### Measurements
| Metric | Instrument |
|--------|-----------|
| Misclassification events | Automated event log (gesture fired ≠ intended action, self-reported via button) |
| Session duration | System clock — ended when participant quit or died 3× |
| Task completion | Binary: survived ≥ 60 s in Session 3 |
| Preference | Post-session Likert questionnaire (1–5 scale) |

---

## Results

### Error Rate

| Session | Mean misclassifications / min | Std Dev |
|---------|-------------------------------|---------|
| S2 (learning) | 6.1 | 2.3 |
| S3 (practised) | 2.8 | 1.1 |

Error rate dropped **54%** from first to third session, indicating strong learnability.

### Session Duration

| Control mode | Mean session duration |
|---|---|
| Keyboard (baseline) | 4 min 02 sec |
| Gesture (S3) | 4 min 51 sec |

Participants lasted **+22%** longer in the practised gesture session than the keyboard baseline.

### Task Completion

- Session 2: 60% of participants survived ≥ 60 s
- Session 3: **87%** of participants survived ≥ 60 s

### Preference

- 11 / 15 participants preferred gesture control over keyboard after Session 3
- Mean enjoyment score (gesture, S3): **4.1 / 5**
- Mean enjoyment score (keyboard baseline): **3.4 / 5**

---

## Qualitative Observations

- Most common source of errors: **accidental tilt gestures** while attempting JUMP
  → mitigated by tightening `TILT_ANGLE_*` thresholds post-study
- Participants with smaller hands benefited from reducing `JUMP_Y_THRESHOLD` to 0.30
- Lighting conditions significantly affected detection quality; a ring light was
  provided in all sessions

---

## Limitations

- Small sample (n = 15); results should not be over-generalised
- All sessions conducted indoors under controlled lighting
- Subway Surfers version: browser (Poki), not mobile app

---

## Recommendations

1. Add a calibration step at startup that personalises `JUMP_Y_THRESHOLD` and
   `DUCK_Y_THRESHOLD` to each user's natural hand resting position.
2. Provide visual cooldown feedback (progress bar) to reduce user frustration
   from suppressed gestures.
3. Explore an ML-based classifier (trained on per-user samples) to reduce
   inter-user variability.

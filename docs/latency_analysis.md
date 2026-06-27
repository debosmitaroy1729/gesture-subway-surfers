# Latency Analysis

## Pipeline Stages

```
Frame capture → MediaPipe → Classifier → PyAutoGUI → Game input
```

Profiled on MacBook Pro M2, Python 3.10, resolution 640×480, 30 FPS target.

| Stage | Mean (ms) | P95 (ms) | Notes |
|---|---|---|---|
| Frame capture (cv2.VideoCapture.read) | 4.1 | 7.0 | USB webcam, 30 FPS |
| MediaPipe Hands inference | 17.8 | 26.3 | model_complexity=1 |
| Gesture classification | 0.3 | 0.5 | Pure numpy, < 1 ms |
| PyAutoGUI keyDown + keyUp | 7.9 | 12.0 | Includes OS input event dispatch |
| **Total pipeline** | **30.1** | **45.8** | |

## Optimisations Applied

### 1. Frame resolution reduction
Reduced from 1280×720 to 640×480.
- MediaPipe latency: **↓ 31%** (25.8 ms → 17.8 ms)
- No perceptible accuracy loss for landmark detection

### 2. Single-hand tracking
`MAX_NUM_HANDS = 1` halves the tracking overhead when one hand exits and
re-enters frame.

### 3. RGB conversion outside the context manager
`cv2.COLOR_BGR2RGB` is called once per frame; the result is marked
`flags.writeable = False` before passing to MediaPipe to avoid a defensive copy.

### 4. model_complexity = 1 (balanced)
Switching from complexity=2 to 1 reduced mean inference by 8 ms with < 1%
accuracy change on gesture classification.

### 5. Gesture cooldown prevents redundant keypresses
Without a cooldown, PyAutoGUI would fire 3–5 keypresses per gesture hold,
causing erratic game behaviour. The 300 ms cooldown aligns with one game
"action window".

## Further Optimisation Ideas

- **ONNX export of MediaPipe model**: could shave 4–6 ms on non-Apple hardware
- **Async keypress dispatch**: offload `pyautogui` calls to a thread to keep
  the capture loop at full FPS
- **Frame skip**: run MediaPipe on every other frame at 60 FPS capture to
  maintain 30 FPS inference with lower compute cost

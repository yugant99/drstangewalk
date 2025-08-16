# drstrangerunthru — Avengers FX (Doctor Strange)

Demo: Real-time webcam FX using OpenCV + MediaPipe.

## Quick start

- Python 3.9 recommended (for MediaPipe wheels)
- Create venv and install deps:

```bash
python3.9 -m venv .venv39
source .venv39/bin/activate
pip install mediapipe opencv-python numpy
```

- Run:

```bash
python avengers_fx.py
```

- Quit with `q`.

## Features (current)
- Webcam capture at 640x480
- MediaPipe Hands detection + landmark debug draw
- Doctor Strange: rotating chakra overlay on both palms (when both palms face camera)

## Assets
- Place your chakra PNG into `assets/` (transparent background). The code will try the uploaded name or `assets/chakra.png`.

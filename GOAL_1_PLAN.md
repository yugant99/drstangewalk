## Goal 1 — Basic Pipeline (Hands + Pose + Landmarks) Plan

- **Objective**: Real-time webcam at 640x480 with MediaPipe Hands and Pose; draw landmarks and connections; mirrored view; FPS overlay; quit on `q`.

### Steps
- **Dependencies**
  - Install: `pip install opencv-python mediapipe numpy`
- **Capture setup**
  - Open default camera index `0`.
  - Set width/height to 640x480 and attempt 30 FPS.
  - Mirror image using horizontal flip for natural interaction.
- **MediaPipe**
  - Use `mp.solutions.hands.Hands(model_complexity=0, max_num_hands=2)`.
  - Use `mp.solutions.pose.Pose(model_complexity=0)`.
  - Convert frame BGR→RGB for inference; reuse buffers where possible.
- **Drawing**
  - Use `mp_drawing.draw_landmarks` with default styles for hands and pose.
  - Show simple FPS counter using a rolling timestamp.
- **Controls**
  - Window title: `Avengers FX — Goal 1`.
  - Exit key: `q`.
- **Performance**
  - Keep model complexity low, cap resolution to 640x480, and mirror with `cv2.flip`.

### Acceptance Criteria
- Live feed at 640x480.
- Hands and pose landmarks drawn when visible.
- FPS displayed and view mirrored.
- Stable exit with `q`.

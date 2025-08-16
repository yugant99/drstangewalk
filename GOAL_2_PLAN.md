## Goal 2 — Gesture Detection (Doctor Strange + Thor)

- **Objective**: Detect two gestures reliably and trigger FX hooks:
  - **Doctor Strange**: Both palms open and facing camera → rotating chakra overlays on each palm.
  - **Thor**: Right hand raised above right shoulder → hammer flies into right hand.

### Detection Heuristics
- **Palm facing camera (hands)**
  - Use MediaPipe Hands z-coordinates: compare average fingertips z to wrist z; if fingertips are closer (smaller z) than wrist by a small threshold, treat palm as facing camera.
- **Both palms (Doctor Strange)**
  - Require at least two hands detected and both palms facing camera.
- **Right hand raised (Thor)**
  - Use MediaPipe Pose landmarks: `RIGHT_WRIST.y < RIGHT_SHOULDER.y - 0.05` with visibility checks.
  - For overlay target, prefer right-hand palm center from Hands if available; otherwise fallback to Pose right wrist position.

### Overlay Positioning & Scaling
- Compute palm center as average of wrist and MCPs (0,5,9,13,17).
- Scale overlays proportional to hand width (distance between index MCP (5) and pinky MCP (17)).
- Rotation angle increments each frame for Doctor Strange chakras.

### Animation (Thor Hammer)
- Maintain simple state:
  - `thor_active: bool`, `hammer_pos: (x,y)`.
  - On activation: start hammer off-screen (e.g., x = -200, y = 0.6 * H).
  - Each frame: move hammer toward target with smoothing (e.g., lerp factor 0.2).
  - Deactivate when gesture no longer detected; reset after a short cooldown.

### API/Helpers (to implement now)
- `overlay_image(frame, overlay, x, y, scale, angle=0)`
- `rotate_image(image, angle)`
- `detect_gesture(results) -> "doctor_strange" | "thor" | None`
- Utilities: `palm_center_px`, `palm_width_px`, `is_palm_facing_camera`, asset loading with alpha support.

### Acceptance Criteria
- When both palms face camera, two rotating chakras appear centered on palms, scaled to hand size.
- When right hand is raised above shoulder, a hammer image fly-in animation moves to the right hand.
- Runs smoothly at 640x480 with landmarks drawn and FPS visible.

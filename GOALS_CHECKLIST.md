## Project Goals Checklist

- **Goal 1 — Basic pipeline**: Webcam capture at 640x480, real-time MediaPipe hands + pose, draw landmarks; mirror view; FPS overlay; quit with `q`.
- **Goal 2 — Gesture detection**: Implement heuristic `detect_gesture` using z-coordinates and joint angles for Doctor Strange, Thor, Iron Man, and Hulk.
- **Goal 3 — Overlay engine**: `overlay_image(frame, overlay, x, y, scale, angle=0)` with alpha blending; `rotate_image(image, angle)`; position overlays at palm centers; scale to hand size.
- **Goal 4 — FX per hero**:
  - **Doctor Strange**: Rotating chakra on both palms when both palms face camera.
  - **Thor**: Right-hand raised → hammer flies into right hand (simple tween).
  - **Iron Man**: One palm facing camera → repulsor glow/pulse.
  - **Hulk**: Both fists clenched down → screen shake + cracked overlay.
- **Goal 5 — Animation & state**: Per-gesture state machine, debouncing, cooldowns, and simple easing; optional multi-frame sequences.
- **Goal 6 — Performance polish**: Ensure smooth performance on MacBook Air M3 (no GPU): cap resolution, reduce model complexity, reuse buffers, optional ROI processing.
- **Goal 7 — Audio & screen shake**: Add sound effects (if time) and finalize camera shake effect; keybinds for toggling effects.
- **Goal 8 — Packaging**: Minimal README, dependency list, and run instructions.

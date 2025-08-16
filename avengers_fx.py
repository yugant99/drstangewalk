import cv2
import time
import mediapipe as mp
import numpy as np
import math
import os

CAM_W, CAM_H = 640, 480
WINDOW_TITLE = "Avengers FX — Doctor Strange"
DEBUG_DRAW = True

mp_hands = mp.solutions.hands
mp_pose = mp.solutions.pose
mp_drawing = mp.solutions.drawing_utils

# Try multiple locations/filenames for your uploaded chakra asset
ASSET_PATHS = {
    "chakra": [
        os.path.join("assets", "@png-transparent-doctor-strange-magic-circle-comics-doctor-strange-symmetry-magic-spell-thumbnail.png"),
        "@png-transparent-doctor-strange-magic-circle-comics-doctor-strange-symmetry-magic-spell-thumbnail.png",
        os.path.join("assets", "chakra.png"),
        "chakra.png",
    ],
}


def to_bgra(img: np.ndarray) -> np.ndarray:
    if img is None:
        return None
    if img.shape[2] == 4:
        return img
    b, g, r = cv2.split(img)
    a = np.full_like(b, 255)
    return cv2.merge([b, g, r, a])


def load_png_multiple(paths) -> np.ndarray:
    for p in paths:
        if os.path.exists(p):
            img = cv2.imread(p, cv2.IMREAD_UNCHANGED)
            if img is not None:
                if img.shape[2] == 3:
                    img = to_bgra(img)
                return img
    return None


def make_placeholder_ring(size: int = 200, thickness: int = 14, color=(0, 215, 255, 230)) -> np.ndarray:
    img = np.zeros((size, size, 4), dtype=np.uint8)
    cx, cy = size // 2, size // 2
    r_outer = size // 2 - 2
    r_inner = r_outer - thickness
    y, x = np.ogrid[:size, :size]
    dist2 = (x - cx) ** 2 + (y - cy) ** 2
    mask = (dist2 <= r_outer ** 2) & (dist2 >= r_inner ** 2)
    img[mask] = color
    return img


def load_assets():
    chakra = load_png_multiple(ASSET_PATHS["chakra"]) or make_placeholder_ring()
    return {"chakra": chakra}


def rotate_image(image_bgra: np.ndarray, angle_deg: float) -> np.ndarray:
    h, w = image_bgra.shape[:2]
    center = (w / 2, h / 2)
    M = cv2.getRotationMatrix2D(center, angle_deg, 1.0)
    cos = abs(M[0, 0])
    sin = abs(M[0, 1])
    new_w = int((h * sin) + (w * cos))
    new_h = int((h * cos) + (w * sin))
    M[0, 2] += (new_w / 2) - center[0]
    M[1, 2] += (new_h / 2) - center[1]
    rotated = cv2.warpAffine(
        image_bgra,
        M,
        (new_w, new_h),
        flags=cv2.INTER_LINEAR,
        borderMode=cv2.BORDER_CONSTANT,
        borderValue=(0, 0, 0, 0),
    )
    return rotated


def overlay_image(frame_bgr: np.ndarray, overlay_bgra: np.ndarray, cx: int, cy: int, scale: float, angle: float = 0.0) -> np.ndarray:
    if overlay_bgra is None:
        return frame_bgr
    ov = overlay_bgra
    if angle != 0.0:
        ov = rotate_image(ov, angle)
    if scale != 1.0:
        ov = cv2.resize(ov, (0, 0), fx=scale, fy=scale, interpolation=cv2.INTER_LINEAR)

    h, w = ov.shape[:2]
    hf, wf = frame_bgr.shape[:2]
    x1 = int(cx - w / 2)
    y1 = int(cy - h / 2)
    x2 = x1 + w
    y2 = y1 + h

    # clip
    ox1 = 0
    oy1 = 0
    if x1 < 0:
        ox1 = -x1
        x1 = 0
    if y1 < 0:
        oy1 = -y1
        y1 = 0
    if x2 > wf:
        x2 = wf
    if y2 > hf:
        y2 = hf

    ow = x2 - x1
    oh = y2 - y1
    if ow <= 0 or oh <= 0:
        return frame_bgr

    overlay_crop = ov[oy1:oy1 + oh, ox1:ox1 + ow]
    alpha = overlay_crop[:, :, 3:4] / 255.0
    frame_roi = frame_bgr[y1:y2, x1:x2]
    frame_roi = (1.0 - alpha) * frame_roi + alpha * overlay_crop[:, :, :3]
    frame_bgr[y1:y2, x1:x2] = frame_roi.astype(np.uint8)
    return frame_bgr


def norm_to_pixel(lm, w: int, h: int):
    return int(lm.x * w), int(lm.y * h), float(lm.z)


def palm_center_px(hand_lms, w: int, h: int):
    idxs = [0, 5, 9, 13, 17]
    xs, ys = [], []
    for i in idxs:
        x, y, _ = norm_to_pixel(hand_lms.landmark[i], w, h)
        xs.append(x)
        ys.append(y)
    return int(sum(xs) / len(xs)), int(sum(ys) / len(ys))


def palm_width_px(hand_lms, w: int, h: int) -> int:
    x1, y1, _ = norm_to_pixel(hand_lms.landmark[5], w, h)
    x2, y2, _ = norm_to_pixel(hand_lms.landmark[17], w, h)
    return max(1, int(math.hypot(x2 - x1, y2 - y1)))


def is_palm_facing_camera(hand_lms) -> bool:
    wz = hand_lms.landmark[0].z
    tip_ids = [4, 8, 12, 16, 20]
    avg_tip_z = np.mean([hand_lms.landmark[i].z for i in tip_ids])
    return avg_tip_z < wz - 0.02


def detect_gesture_doctor_strange(hands_res) -> bool:
    if not (hands_res and hands_res.multi_hand_landmarks):
        return False
    if len(hands_res.multi_hand_landmarks) < 2:
        return False
    palms = [is_palm_facing_camera(h) for h in hands_res.multi_hand_landmarks[:2]]
    return all(palms)


def run_basic_pipeline() -> None:
    assets = load_assets()

    cap = cv2.VideoCapture(0, cv2.CAP_AVFOUNDATION) if hasattr(cv2, "CAP_AVFOUNDATION") else cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Camera not accessible. On macOS, grant camera access to your terminal app in System Settings > Privacy & Security > Camera, then rerun.")
        return
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, CAM_W)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAM_H)
    cap.set(cv2.CAP_PROP_FPS, 30)

    chakra_angle = 0.0

    with mp_hands.Hands(
        model_complexity=0,
        max_num_hands=2,
        min_detection_confidence=0.6,
        min_tracking_confidence=0.6,
    ) as hands:
        prev_time = time.time()

        while True:
            ok, frame = cap.read()
            if not ok:
                break

            frame = cv2.resize(frame, (CAM_W, CAM_H))
            frame = cv2.flip(frame, 1)
            h, w = frame.shape[:2]

            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            hands_res = hands.process(rgb)

            if DEBUG_DRAW and hands_res.multi_hand_landmarks:
                for hand_lms in hands_res.multi_hand_landmarks:
                    mp_drawing.draw_landmarks(frame, hand_lms, mp_hands.HAND_CONNECTIONS)

            # Doctor Strange gesture: both palms facing camera
            gesture_active = detect_gesture_doctor_strange(hands_res)
            if gesture_active and hands_res.multi_hand_landmarks:
                for hand_lms in hands_res.multi_hand_landmarks[:2]:
                    if is_palm_facing_camera(hand_lms):
                        cx, cy = palm_center_px(hand_lms, w, h)
                        pw = palm_width_px(hand_lms, w, h)
                        base_w = assets["chakra"].shape[1]
                        scale = max(0.25, min(3.0, (pw * 1.6) / base_w))
                        frame = overlay_image(frame, assets["chakra"], cx, cy, scale=scale, angle=chakra_angle)
                chakra_angle = (chakra_angle + 4.0) % 360
            else:
                chakra_angle = (chakra_angle + 2.0) % 360

            # HUD
            now = time.time()
            fps = 1.0 / (now - prev_time) if now != prev_time else 0.0
            prev_time = now
            cv2.putText(frame, f"FPS: {fps:.1f}", (10, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
            if gesture_active:
                cv2.putText(frame, "Gesture: doctor_strange", (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 200, 0), 2)

            cv2.imshow(WINDOW_TITLE, frame)
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    run_basic_pipeline()

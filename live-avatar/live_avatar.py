#!/usr/bin/env python3
"""Live avatar camera: turns your face into fictional characters, fully local.

Webcam -> MediaPipe face landmarks -> procedurally drawn character that follows
your head pose, blinks and opens its mouth with you -> preview window and/or a
virtual webcam (OBS Virtual Camera, v4l2loopback, ...) for Zoom/Meet/Teams.

Only fictional characters are provided. An "AVATAR - AI generated" badge is always
drawn so viewers are not misled. Nothing is uploaded; the only download is the
public MediaPipe face model, once.

Keys: 1-9 pick persona | n/p next/prev | m mirror | s screenshot | q or Esc quit
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
import urllib.request
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
MODEL_URL = ("https://storage.googleapis.com/mediapipe-models/face_landmarker/"
             "face_landmarker/float16/1/face_landmarker.task")
MODEL_PATH = HERE / "face_landmarker.task"
S = 400  # avatar canvas size (square, head fills it)

# MediaPipe face-mesh landmark indices
L_EYE_OUT, R_EYE_OUT = 263, 33
L_CHEEK, R_CHEEK = 454, 234
FOREHEAD, CHIN = 10, 152
LIP_TOP, LIP_BOT = 13, 14
L_LID = (386, 374)
R_LID = (159, 145)


# --------------------------------------------------------------------------- utils
def hex_bgr(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return int(h[4:6], 16), int(h[2:4], 16), int(h[0:2], 16)


def shade(c, f):
    return tuple(int(max(0, min(255, v * f))) for v in c)


def ensure_model() -> str:
    if not MODEL_PATH.exists():
        print(f"Downloading face model once to {MODEL_PATH} ...", file=sys.stderr)
        urllib.request.urlretrieve(MODEL_URL, MODEL_PATH)
    return str(MODEL_PATH)


# ------------------------------------------------------------------ avatar drawing
# Every drawer paints on a BGRA canvas (S x S). mouth in 0..1, blink in 0..1 (1 = closed).
def _eyes(img, y, dx, r, blink, col=(255, 255, 255), pupil=(30, 30, 30)):
    for sx in (-1, 1):
        cx = S // 2 + sx * dx
        if blink > 0.6:
            cv2.line(img, (cx - r, y), (cx + r, y), pupil + (255,), 6, cv2.LINE_AA)
        else:
            cv2.circle(img, (cx, y), r, col + (255,), -1, cv2.LINE_AA)
            cv2.circle(img, (cx, y), r // 2, pupil + (255,), -1, cv2.LINE_AA)


def _mouth(img, y, w, mouth, col=(40, 40, 60)):
    h = int(6 + 60 * mouth)
    cv2.ellipse(img, (S // 2, y), (w, h), 0, 0, 180 if mouth < 0.15 else 360, col + (255,), -1 if mouth >= 0.15 else 7, cv2.LINE_AA)


def draw_robot(img, p, mouth, blink):
    c, a = hex_bgr(p["color"]), hex_bgr(p["accent"])
    cv2.rectangle(img, (40, 50), (S - 40, S - 30), c + (255,), -1, cv2.LINE_AA)
    cv2.rectangle(img, (40, 50), (S - 40, S - 30), shade(c, 0.6) + (255,), 8, cv2.LINE_AA)
    cv2.line(img, (S // 2, 50), (S // 2, 12), shade(c, 0.6) + (255,), 8, cv2.LINE_AA)
    cv2.circle(img, (S // 2, 12), 14, a + (255,), -1, cv2.LINE_AA)
    cv2.rectangle(img, (15, 150), (45, 250), shade(c, 0.7) + (255,), -1)
    cv2.rectangle(img, (S - 45, 150), (S - 15, 250), shade(c, 0.7) + (255,), -1)
    for sx in (-1, 1):
        cx = S // 2 + sx * 85
        cv2.rectangle(img, (cx - 42, 130), (cx + 42, 200), (30, 30, 30, 255), -1)
        if blink > 0.6:
            cv2.line(img, (cx - 30, 165), (cx + 30, 165), a + (255,), 8, cv2.LINE_AA)
        else:
            cv2.circle(img, (cx, 165), 26, a + (255,), -1, cv2.LINE_AA)
    h = int(8 + 70 * mouth)
    cv2.rectangle(img, (S // 2 - 80, 280), (S // 2 + 80, 280 + h), (30, 30, 30, 255), -1)
    for i in range(-70, 80, 30):
        cv2.line(img, (S // 2 + i, 280), (S // 2 + i, 280 + h), (200, 200, 200, 255), 3)


def draw_fox(img, p, mouth, blink):
    c, a = hex_bgr(p["color"]), hex_bgr(p["accent"])
    for sx in (-1, 1):
        pts = np.array([[S // 2 + sx * 60, 120], [S // 2 + sx * 150, 0], [S // 2 + sx * 170, 150]])
        cv2.fillConvexPoly(img, pts, c + (255,), cv2.LINE_AA)
        pts2 = np.array([[S // 2 + sx * 80, 110], [S // 2 + sx * 140, 30], [S // 2 + sx * 150, 130]])
        cv2.fillConvexPoly(img, pts2, shade(a, 0.9) + (255,), cv2.LINE_AA)
    cv2.ellipse(img, (S // 2, 210), (165, 150), 0, 0, 360, c + (255,), -1, cv2.LINE_AA)
    cv2.ellipse(img, (S // 2, 290), (110, 90), 0, 0, 360, a + (255,), -1, cv2.LINE_AA)
    _eyes(img, 190, 70, 20, blink)
    cv2.ellipse(img, (S // 2, 255), (22, 15), 0, 0, 360, (30, 30, 30, 255), -1, cv2.LINE_AA)
    _mouth(img, 300, 40, mouth)


def draw_cat(img, p, mouth, blink):
    c, a = hex_bgr(p["color"]), hex_bgr(p["accent"])
    for sx in (-1, 1):
        pts = np.array([[S // 2 + sx * 70, 100], [S // 2 + sx * 130, 5], [S // 2 + sx * 165, 140]])
        cv2.fillConvexPoly(img, pts, c + (255,), cv2.LINE_AA)
        pts2 = np.array([[S // 2 + sx * 90, 100], [S // 2 + sx * 130, 40], [S // 2 + sx * 150, 130]])
        cv2.fillConvexPoly(img, pts2, a + (255,), cv2.LINE_AA)
    cv2.ellipse(img, (S // 2, 215), (170, 150), 0, 0, 360, c + (255,), -1, cv2.LINE_AA)
    _eyes(img, 195, 70, 22, blink, col=(120, 230, 180), pupil=(20, 20, 20))
    cv2.fillConvexPoly(img, np.array([[S // 2 - 14, 245], [S // 2 + 14, 245], [S // 2, 262]]), a + (255,), cv2.LINE_AA)
    for sx in (-1, 1):
        for dy in (-8, 8):
            cv2.line(img, (S // 2 + sx * 40, 262 + dy), (S // 2 + sx * 140, 255 + dy * 3), (240, 240, 240, 255), 3, cv2.LINE_AA)
    _mouth(img, 285, 28, mouth)


def draw_alien(img, p, mouth, blink):
    c, a = hex_bgr(p["color"]), hex_bgr(p["accent"])
    for sx in (-1, 1):
        cv2.line(img, (S // 2 + sx * 50, 40), (S // 2 + sx * 90, 5), shade(c, 0.7) + (255,), 6, cv2.LINE_AA)
        cv2.circle(img, (S // 2 + sx * 90, 5), 10, a + (255,), -1, cv2.LINE_AA)
    pts = np.array([[S // 2, 380], [S // 2 - 150, 120], [S // 2 - 110, 45], [S // 2 + 110, 45], [S // 2 + 150, 120]])
    cv2.ellipse(img, (S // 2, 180), (160, 150), 0, 0, 360, c + (255,), -1, cv2.LINE_AA)
    cv2.ellipse(img, (S // 2, 290), (95, 95), 0, 0, 360, c + (255,), -1, cv2.LINE_AA)
    del pts
    for sx in (-1, 1):
        cx = S // 2 + sx * 80
        cv2.ellipse(img, (cx, 190), (50, 70) if blink < 0.6 else (50, 8), -sx * 20, 0, 360, a + (255,), -1, cv2.LINE_AA)
        if blink < 0.6:
            cv2.circle(img, (cx - sx * 8, 175), 10, (255, 255, 255, 255), -1, cv2.LINE_AA)
    _mouth(img, 310, 22, mouth, col=shade(c, 0.4))


def draw_panda(img, p, mouth, blink):
    c, a = hex_bgr(p["color"]), hex_bgr(p["accent"])
    for sx in (-1, 1):
        cv2.circle(img, (S // 2 + sx * 125, 60), 55, a + (255,), -1, cv2.LINE_AA)
    cv2.ellipse(img, (S // 2, 215), (170, 160), 0, 0, 360, c + (255,), -1, cv2.LINE_AA)
    for sx in (-1, 1):
        cv2.ellipse(img, (S // 2 + sx * 75, 190), (45, 60), sx * 25, 0, 360, a + (255,), -1, cv2.LINE_AA)
    _eyes(img, 190, 75, 16, blink, col=(255, 255, 255), pupil=(10, 10, 10))
    cv2.ellipse(img, (S // 2, 255), (24, 16), 0, 0, 360, a + (255,), -1, cv2.LINE_AA)
    _mouth(img, 295, 34, mouth, col=a)


def draw_pixel(img, p, mouth, blink):
    """Blocky 16x16 character, drawn small and scaled with nearest-neighbour."""
    c, a = hex_bgr(p["color"]), hex_bgr(p["accent"])
    n = 16
    t = np.zeros((n, n, 4), np.uint8)
    t[1:4, 3:13] = c + (255,)           # hat
    t[0:2, 5:11] = c + (255,)
    t[4:14, 3:13] = a + (255,)          # face
    t[4:6, 3:13] = shade(c, 0.5) + (255,)  # hat brim
    ey = 7
    for x in (5, 10):
        if blink > 0.6:
            t[ey + 1, x:x + 2] = (30, 30, 30, 255)
        else:
            t[ey:ey + 2, x:x + 2] = (30, 30, 30, 255)
    my = 11
    mh = 1 + int(round(2 * mouth))
    t[my:my + mh, 6:10] = (40, 40, 160, 255)
    img[:] = cv2.resize(t, (S, S), interpolation=cv2.INTER_NEAREST)


DRAWERS = {"robot": draw_robot, "fox": draw_fox, "cat": draw_cat,
           "alien": draw_alien, "panda": draw_panda, "pixel": draw_pixel}


def render_persona(persona: dict, mouth: float, blink: float) -> np.ndarray:
    img = np.zeros((S, S, 4), np.uint8)
    DRAWERS[persona["kind"]](img, persona, mouth, blink)
    return img


# ------------------------------------------------------------------- face tracking
class Pose:
    """Smoothed head pose derived from landmarks."""
    def __init__(self):
        self.v = None  # cx, cy, scale, angle(rad), mouth, blink

    def update(self, raw, alpha=0.55):
        raw = np.asarray(raw, np.float64)
        if self.v is None:
            self.v = raw
        else:
            diff = raw[3] - self.v[3]
            raw[3] = self.v[3] + (diff + math.pi) % (2 * math.pi) - math.pi
            self.v = alpha * raw + (1 - alpha) * self.v
        return self.v


def pose_from_landmarks(lm, w, h):
    pt = lambda i: np.array([lm[i].x * w, lm[i].y * h])
    cheek = np.linalg.norm(pt(L_CHEEK) - pt(R_CHEEK))
    center = (pt(FOREHEAD) + pt(CHIN)) / 2
    eyes = pt(L_EYE_OUT) - pt(R_EYE_OUT)
    angle = math.atan2(eyes[1], eyes[0])
    face_h = np.linalg.norm(pt(FOREHEAD) - pt(CHIN))
    mouth = np.linalg.norm(pt(LIP_TOP) - pt(LIP_BOT)) / max(face_h, 1) * 9
    def lid(pair):
        return np.linalg.norm(pt(pair[0]) - pt(pair[1])) / max(cheek, 1)
    openness = (lid(L_LID) + lid(R_LID)) / 2
    blink = float(np.clip(1 - (openness - 0.02) / 0.05, 0, 1))
    scale = cheek * 1.7 / S
    return [center[0], center[1] - face_h * 0.08, scale, angle, float(np.clip(mouth, 0, 1)), blink]


def overlay(frame, avatar, cx, cy, scale, angle):
    """Rotate/scale the BGRA avatar around the face centre and alpha-blend it."""
    ca, sa = math.cos(angle) * scale, math.sin(angle) * scale
    M = np.array([[ca, -sa, cx - (ca * S / 2 - sa * S / 2)],
                  [sa, ca, cy - (sa * S / 2 + ca * S / 2)]], np.float32)
    h, w = frame.shape[:2]
    warped = cv2.warpAffine(avatar, M, (w, h), flags=cv2.INTER_LINEAR,
                            borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    alpha = warped[:, :, 3:4].astype(np.float32) / 255.0
    frame[:] = (warped[:, :, :3] * alpha + frame * (1 - alpha)).astype(np.uint8)


def badge(frame, persona_name):
    h, w = frame.shape[:2]
    txt = f"AVATAR - AI generated | {persona_name}"
    scale = max(0.45, w / 1600)
    (tw, th), _ = cv2.getTextSize(txt, cv2.FONT_HERSHEY_SIMPLEX, scale, 2)
    x0, y0 = 12, h - 14
    cv2.rectangle(frame, (x0 - 6, y0 - th - 8), (x0 + tw + 8, y0 + 8), (0, 0, 0), -1)
    cv2.putText(frame, txt, (x0, y0), cv2.FONT_HERSHEY_SIMPLEX, scale, (255, 255, 255), 2, cv2.LINE_AA)


# -------------------------------------------------------------------------- main
class Tracker:
    def __init__(self, max_faces):
        from mediapipe.tasks.python import vision, BaseOptions
        import mediapipe as mp
        self.mp = mp
        opts = vision.FaceLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=ensure_model()),
            running_mode=vision.RunningMode.VIDEO, num_faces=max_faces,
            min_face_detection_confidence=0.5, min_tracking_confidence=0.5)
        self.lm = vision.FaceLandmarker.create_from_options(opts)
        self.t0 = time.monotonic()

    def close(self):
        self.lm.close()

    def __call__(self, bgr):
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        img = self.mp.Image(image_format=self.mp.ImageFormat.SRGB, data=rgb)
        ts = int((time.monotonic() - self.t0) * 1000)
        return self.lm.detect_for_video(img, ts).face_landmarks


def load_personas(path):
    personas = json.loads(Path(path).read_text(encoding="utf-8"))
    for p in personas:
        if p["kind"] not in DRAWERS:
            sys.exit(f"Unknown kind '{p['kind']}' in {path}. Use: {', '.join(DRAWERS)}")
    return personas


def selftest(personas, out):
    """Render every persona (open/closed mouth, open/blinking eyes) on a dummy frame."""
    tiles = []
    for p in personas:
        row = []
        for mouth, blink in ((0, 0), (0.9, 0), (0, 1)):
            f = np.full((300, 300, 3), 235, np.uint8)
            overlay(f, render_persona(p, mouth, blink), 150, 150, 0.7, math.radians(8))
            badge(f, p["name"])
            row.append(f)
        tiles.append(np.hstack(row))
    cv2.imwrite(out, np.vstack(tiles))
    print(f"Selftest sheet written to {out}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--camera", type=int, default=0, help="webcam index")
    ap.add_argument("--video", help="use a video file instead of the webcam")
    ap.add_argument("--image", help="use a single photo instead of the webcam")
    ap.add_argument("--personas", default=str(HERE / "personas.json"))
    ap.add_argument("--persona", type=int, default=1, help="starting persona (1-based)")
    ap.add_argument("--width", type=int, default=1280)
    ap.add_argument("--height", type=int, default=720)
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--faces", type=int, default=1, help="max faces to replace")
    ap.add_argument("--virtual-cam", action="store_true", help="also publish to a virtual webcam")
    ap.add_argument("--no-window", action="store_true", help="do not show the preview window")
    ap.add_argument("--record", help="write the result to this .mp4 file")
    ap.add_argument("--save", help="with --image: write the result here and exit")
    ap.add_argument("--no-mirror", action="store_true", help="do not mirror the picture")
    ap.add_argument("--selftest", metavar="PNG", help="render all personas to a PNG and exit (no camera needed)")
    a = ap.parse_args()

    personas = load_personas(a.personas)
    if a.selftest:
        return selftest(personas, a.selftest)

    idx = min(max(a.persona, 1), len(personas)) - 1
    still = cv2.imread(a.image) if a.image else None
    if a.image and still is None:
        sys.exit(f"Cannot read image {a.image}")
    cap = None
    if still is None:
        cap = cv2.VideoCapture(a.video if a.video else a.camera)
        if not a.video:
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, a.width)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, a.height)
            cap.set(cv2.CAP_PROP_FPS, a.fps)
        if not cap.isOpened():
            sys.exit("Cannot open the camera/video. Try --camera 1 or check permissions.")

    tracker = Tracker(a.faces)
    mirror = not a.no_mirror and not a.video and still is None
    poses = [Pose() for _ in range(a.faces)]
    lost_since = None
    vcam = writer = None
    t_prev, fps_s = time.monotonic(), 0.0

    try:
        while True:
            if still is not None:
                frame = still.copy()
            else:
                ok, frame = cap.read()
                if not ok:
                    break
            if mirror:
                frame = cv2.flip(frame, 1)
            h, w = frame.shape[:2]

            faces = tracker(frame)
            if faces:
                lost_since = None
                out = frame
                for i, lm in enumerate(faces[:a.faces]):
                    cx, cy, sc, ang, mouth, blink = poses[i].update(pose_from_landmarks(lm, w, h))
                    overlay(out, render_persona(personas[idx], mouth, blink), cx, cy, sc, ang)
            else:
                lost_since = lost_since or time.monotonic()
                # Never show the real face: after a short grace period hide the whole picture.
                out = cv2.GaussianBlur(frame, (0, 0), 40) if time.monotonic() - lost_since > 0.4 else frame
                if time.monotonic() - lost_since > 0.4:
                    cv2.putText(out, "no face found", (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2, cv2.LINE_AA)
                    for pz in poses:
                        pz.v = None
                else:
                    # brief dropout: keep showing the last avatar pose instead of the real face
                    out = frame
                    if poses[0].v is not None:
                        cx, cy, sc, ang, mouth, blink = poses[0].v
                        overlay(out, render_persona(personas[idx], mouth, blink), cx, cy, sc, ang)
            badge(out, personas[idx]["name"])

            now = time.monotonic()
            fps_s = 0.9 * fps_s + 0.1 / max(now - t_prev, 1e-6)
            t_prev = now

            if a.save and still is not None:
                cv2.imwrite(a.save, out)
                print(f"Saved {a.save}")
                break
            if a.record:
                if writer is None:
                    writer = cv2.VideoWriter(a.record, cv2.VideoWriter_fourcc(*"mp4v"), a.fps, (w, h))
                writer.write(out)
            if a.virtual_cam:
                if vcam is None:
                    import pyvirtualcam
                    vcam = pyvirtualcam.Camera(w, h, a.fps, fmt=pyvirtualcam.PixelFormat.BGR)
                    print(f"Virtual camera: {vcam.device}", file=sys.stderr)
                vcam.send(out)
                vcam.sleep_until_next_frame()
            if not a.no_window:
                view = out.copy()
                cv2.putText(view, f"{fps_s:4.0f} fps  [1-{len(personas)}] persona  n/p  m mirror  s shot  q quit",
                            (10, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1, cv2.LINE_AA)
                cv2.imshow("Live Avatar", view)
                k = cv2.waitKey(1) & 0xFF
                if k in (ord("q"), 27):
                    break
                if ord("1") <= k <= ord("9") and k - ord("1") < len(personas):
                    idx = k - ord("1")
                elif k == ord("n"):
                    idx = (idx + 1) % len(personas)
                elif k == ord("p"):
                    idx = (idx - 1) % len(personas)
                elif k == ord("m") and cap is not None:
                    mirror = not mirror
                elif k == ord("s"):
                    name = f"avatar-{int(time.time())}.png"
                    cv2.imwrite(name, out)
                    print(f"Saved {name}")
            elif still is None and not a.virtual_cam and not a.record:
                break
    except KeyboardInterrupt:
        pass
    finally:
        tracker.close()
        if cap is not None:
            cap.release()
        if writer is not None:
            writer.release()
        if vcam is not None:
            vcam.close()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()

---
name: avatar-transform
description: Recipes for turning the user's look into multiple fictional characters/avatars in photos, video files and live camera. Use with the avatar-transformer agent or when asked to "change my appearance", make avatars, AR masks or a live character camera.
---

# Avatar transform recipes

Ready-made script: `live-avatar/live_avatar.py` (see its README). Scope: **fictional characters, mascots, stylized avatars, AI-generated non-existent people.** Not real-person impersonation (see the agent's hard rules).

## 1. Photos
- Generate/edit with an image tool (`generate-image`, `edit-image` skills if available): prompt = "portrait of <character>, same pose and framing as the reference" and use the user's photo only as pose/expression reference.
- Produce N variants per request; name files `persona-<n>-<name>.png`.
- Add metadata/visible mark "AI-modified".

## 2. Video files
```bash
ffmpeg -i in.mp4 -vf fps=24 frames/%05d.png        # split
# stylize each frame with the chosen model/tool, keep seed fixed for consistency
ffmpeg -framerate 24 -i out/%05d.png -i in.mp4 -map 0:v -map 1:a -c:v libx264 -pix_fmt yuv420p out.mp4
```
Keep the seed and style prompt constant, process in short clips to limit flicker.

## 3. Live camera (local, no upload)
Stack: Python, `opencv-python`, `mediapipe` (face mesh), `pyvirtualcam`.
```python
import cv2, mediapipe as mp, pyvirtualcam
mesh = mp.solutions.face_mesh.FaceMesh(max_num_faces=1, refine_landmarks=True)
cap = cv2.VideoCapture(0)
with pyvirtualcam.Camera(1280, 720, 30) as cam:
    while True:
        ok, frame = cap.read()
        if not ok: break
        res = mesh.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        if res.multi_face_landmarks:
            frame = apply_persona(frame, res.multi_face_landmarks[0], current_persona)
        cam.send(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)); cam.sleep_until_next_frame()
```
- `apply_persona`: warp a character mask/asset onto landmarks (2D overlay) or drive a 3D avatar with blendshapes.
- Hotkeys 1–9 switch among personas defined in `personas.json`:
```json
[{"name":"Robot","asset":"assets/robot.png"},{"name":"Fox","asset":"assets/fox.png"},{"name":"Pixel Hero","asset":"assets/pixel.png"}]
```
- Output appears as a webcam in OBS/Zoom/Meet. Show an "avatar" indicator so viewers aren't misled.

## Limits to tell the user
Photoreal live face-swap needs a strong GPU; stylized overlays run on any laptop. Calls: tell participants you use an avatar.

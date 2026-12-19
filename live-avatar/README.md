# live-avatar

Turn your face into fictional characters (robot, fox, pixel hero, cat, alien, panda) on a **live webcam**, a **photo** or a **video file**. Everything runs locally; the characters follow your head, blink and open their mouth with you. A visible "AVATAR - AI generated" badge is always drawn.

## Install

```bash
cd live-avatar
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```
The MediaPipe face model (~4 MB) is downloaded once on first run.

## Use

```bash
python live_avatar.py                         # webcam + preview window
python live_avatar.py --virtual-cam           # also publish as a webcam for Zoom/Meet/Teams
python live_avatar.py --faces 3               # replace up to 3 faces
python live_avatar.py --video in.mp4 --record out.mp4 --no-window
python live_avatar.py --image me.jpg --persona 2 --save me-fox.png --no-window
python live_avatar.py --selftest sheet.png    # render all personas, no camera needed
```

Keys in the window: `1`-`9` pick persona, `n`/`p` next/previous, `m` mirror, `s` screenshot, `q`/Esc quit.

Virtual camera needs a backend: **OBS** (Windows/macOS, install and start its Virtual Camera once) or `v4l2loopback` on Linux (`sudo modprobe v4l2loopback`). Then pick "OBS Virtual Camera" / the loopback device in your call app.

## Add your own persona

Add an entry to `personas.json` with `kind` one of `robot`, `fox`, `cat`, `alien`, `panda`, `pixel` and your own `color` / `accent` hex colours. New shapes: add a `draw_<name>(img, persona, mouth, blink)` function in `live_avatar.py` and register it in `DRAWERS`.

## Rules

Fictional characters only: no imitating real people, no using it to deceive others in calls or identity checks. When the face is lost the picture is blurred, so your real face is never exposed by accident. Tell call participants you are using an avatar.

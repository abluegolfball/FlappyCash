# Flappy Cash

A native-style Flappy Bird-inspired game where you control a flying dollar bill. Press `Enter` to make the dollar flap upwards; otherwise gravity pulls it down. Hands (obstacles) try to grab the bill — avoid them to score.

Files of interest:
- `main.py` — game implementation (Pygame)
- `requirements.txt` — Python dependencies
- `assets/` — put your `dollar.png` asset here (see instructions)
- `run.sh` — run the game locally
- `build.sh` — build a standalone binary using PyInstaller

Getting started (Linux / Zorin OS):

1. Install Python 3.8+ and pip.

2. Create a virtualenv (recommended):

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

3. Add the player and hand assets:
- Save the dollar GIF you attached as `assets/dollar.gif` (animated GIF is supported) or as `assets/dollar.png` (single-frame). The game will automatically use the GIF frames for animation if `dollar.gif` is present.
- Save the hand image you attached as `assets/hand.png`. The game will use this image for obstacle hands; if the image has a flat background the loader will attempt to make that blue background transparent automatically.

To convert an animated GIF to a single PNG (first frame) using ImageMagick:

```bash
convert dollar.gif[0] assets/dollar.png
```

**Desktop launcher (Zorin OS / Linux)**

To install a desktop launcher so Flappy Cash appears in the applications menu, run the installer script from the project root:

```bash
bash install_desktop.sh
```

This creates:
- a small wrapper `flappycash-launcher.sh` in the project folder (runs `run.sh` and activates `.venv` if present),
- a desktop file at `~/.local/share/applications/FlappyCash.desktop` so the game appears in the system menu.

If you have an icon at `assets/dollar.png` it will be used automatically. If you prefer a system-wide install, move the `.desktop` file to `/usr/share/applications/` (requires sudo).

4. Run the game:

```bash
bash run.sh
```

Packaging to a single Linux executable using PyInstaller:

```bash
# Install pyinstaller in your env
pip install pyinstaller
# Create a single-file windowed executable
bash build.sh
# Output will be in ./dist/FlappyCash
```

Notes:
- Press `Enter` to flap; avoid the hands, score increases each time you pass an obstacle.
- If you want animated bill frames, replace `main.py`'s loader to handle frames. This scaffold uses a single static image or fallback placeholder.

Enjoy! If you want additional polish (sound effects, animated sprite frames, difficulty scaling, packaging for Windows), tell me which target and I'll add it.
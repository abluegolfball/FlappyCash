Place your dollar image (provided as an attachment) and hand image here.

Preferred filenames:
- `dollar.gif` (animated) or `dollar.png` (single-frame)
- `hand.png` (hand obstacle image)

If you only have an animated GIF and want a single PNG, extract first frame with ImageMagick:

```
convert dollar.gif[0] dollar.png
```

Then move the files into this folder (`assets/dollar.gif`, `assets/hand.png`). The game will automatically use the GIF frames for animation when `dollar.gif` is present.
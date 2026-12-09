#!/usr/bin/env python3
"""Make a website portrait in the site's shared style.

The person is cut out, rendered in greyscale and placed in front of a shared,
sand-toned and softly blurred view of the Singapore skyline, so every portrait
looks alike whatever the original photo.

Usage:
  python3 tools/portrait.py INPUT OUTPUT [--offset 0.3]   # a portrait
  python3 tools/portrait.py --backdrop-only OUTPUT         # the backdrop alone (behind initials)

Needs: pip install opencv-python pillow numpy torch torchvision
       (the first run downloads a ~160 MB person-segmentation model)

Backdrop photo: tools/backdrop-skyline.jpg, "Marina Bay skyline sunset (Unsplash).jpg"
from Wikimedia Commons, CC0 (no attribution required).
"""
import argparse
import zlib
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageFilter, ImageOps

SIZE = 240                # output size in px
FACE_FRAC = 0.40          # face width as a share of the square crop
FACE_Y = 0.42             # face centre this far from the top of the crop
SAND = (236, 227, 214)    # backdrop colour, matches the site's warm neutrals
BACKDROP = Path(__file__).with_name("backdrop-skyline.jpg")


def person_mask(rgb):
    """Soft person mask from DeepLabV3 (COCO/VOC class 15), trimmed to avoid light fringes."""
    import torch
    from torchvision.models.segmentation import DeepLabV3_ResNet50_Weights, deeplabv3_resnet50

    weights = DeepLabV3_ResNet50_Weights.DEFAULT
    model = deeplabv3_resnet50(weights=weights).eval()
    with torch.no_grad():
        prob = model(weights.transforms()(rgb).unsqueeze(0))["out"][0].softmax(0)[15].numpy()
    m = cv2.resize(prob, rgb.size, interpolation=cv2.INTER_LINEAR)
    m = np.clip((m - 0.35) / 0.3, 0, 1)                           # firmer edge
    m = cv2.erode(m, np.ones((3, 3), np.uint8), iterations=1)     # trim background fringe
    m = cv2.GaussianBlur(m, (0, 0), 0.8)                          # soft anti-aliased edge
    return Image.fromarray((m * 255).astype(np.uint8))


def backdrop(size, offset):
    """Sand-toned, blurred skyline with a gentle vignette; `offset` (0-1) pans along the skyline."""
    sky = ImageOps.autocontrast(ImageOps.grayscale(Image.open(BACKDROP)), cutoff=1)
    w, h = sky.size
    side, top = int(h * 0.66), int(h * 0.20)
    left = int((w - side) * offset)
    view = sky.crop((left, top, left + side, top + side)).resize((size, size), Image.LANCZOS)
    sand = np.array(SAND, dtype=float)
    dark = tuple(int(v) for v in np.clip((sand - sand.mean()) * 2.2 + sand.mean() * 0.45, 0, 255))
    light = tuple(int(v) for v in sand + (255 - sand) * 0.6)
    toned = Image.blend(ImageOps.colorize(view, black=dark, white=light), Image.new("RGB", (size, size), SAND), 0.25)
    yy, xx = np.mgrid[0:size, 0:size] / size
    shade = 1 - 0.10 * np.clip(np.hypot(xx - 0.5, yy - 0.4) / 0.6, 0, 1) ** 2
    toned = Image.fromarray(np.clip(np.array(toned) * shade[..., None], 0, 255).astype(np.uint8))
    return toned.filter(ImageFilter.GaussianBlur(1.8 * size / 240))


def cut_out(path, size):
    """Greyscale person and mask, cropped to the shared head-and-shoulders framing."""
    src = Image.open(path)
    alpha = src.convert("RGBA").getchannel("A") if src.mode in ("RGBA", "LA", "P") else None
    rgb = src.convert("RGB")
    mask = alpha if alpha is not None else person_mask(rgb)
    opaque = mask.point(lambda v: 255 if v > 128 else 0)
    grey = ImageOps.autocontrast(ImageOps.grayscale(rgb), cutoff=1, mask=opaque)

    detect = np.array(Image.composite(grey, Image.new("L", rgb.size, 214), mask))
    cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    faces = cascade.detectMultiScale(detect, scaleFactor=1.05, minNeighbors=6,
                                     minSize=(int(min(detect.shape) * 0.12),) * 2)
    if len(faces) == 0:
        raise SystemExit("No face found: crop the photo roughly by hand and try again.")
    x, y, w, h = max(faces, key=lambda f: f[2] * f[3])

    side = w / FACE_FRAC
    pad = int(side)  # extend the edges so crops near the border stay seamless
    l, t, s = int(x + w / 2 - side / 2 + pad), int(y + h / 2 - side * FACE_Y + pad), int(side)

    def crop(a):
        a = cv2.copyMakeBorder(a, pad, pad, pad, pad, cv2.BORDER_REPLICATE)[t:t + s, l:l + s]
        return Image.fromarray(a).resize((size, size), Image.LANCZOS)

    return crop(np.array(grey)), crop(np.array(mask)), side


def main():
    ap = argparse.ArgumentParser(description="Make a website portrait in the site's shared style.")
    ap.add_argument("paths", nargs="+", metavar="PATH", help="INPUT OUTPUT, or just OUTPUT with --backdrop-only")
    ap.add_argument("--backdrop-only", action="store_true", help="write only the backdrop")
    ap.add_argument("--offset", type=float, help="part of the skyline to show, 0-1 (default: from the file name)")
    ap.add_argument("--size", type=int, default=SIZE)
    args = ap.parse_args()
    if len(args.paths) != (1 if args.backdrop_only else 2):
        ap.error("give INPUT OUTPUT, or OUTPUT with --backdrop-only")
    output = args.paths[-1]
    offset = args.offset if args.offset is not None else zlib.crc32(Path(output).stem.encode()) % 1000 / 1000

    picture = backdrop(args.size, offset)
    if not args.backdrop_only:
        person, mask, side = cut_out(args.paths[0], args.size)
        picture.paste(person.convert("RGB"), (0, 0), mask)
        picture = picture.filter(ImageFilter.UnsharpMask(radius=1.0, percent=50, threshold=2))
        if side < args.size:
            print(f"note: the original is small ({side:.0f}px around the face); a larger photo would be sharper")
    picture.save(output, quality=88, optimize=True, progressive=True)
    print(f"{output}: done (skyline offset {offset:.2f})")


if __name__ == "__main__":
    main()

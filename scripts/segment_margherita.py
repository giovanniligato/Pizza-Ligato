"""Cut the margherita out of its photo so only the pizza disc appears on the site.

Primary path: rembg (ML matting) removes the background; an optional elliptical
mask then trims anything the model kept beyond the pizza itself (plate, hands).
Fallback path (--mode ellipse): a pure Pillow supersampled elliptical mask for a
deterministic cutout if rembg misbehaves.

Source image lives outside the repo: ~/Downloads/margherita.jpeg
Outputs (committed): assets/img/margherita-cutout-1000.png, -{600,1000}.webp

Usage:
  python scripts/segment_margherita.py [--mode rembg|ellipse]
      [--ellipse CX,CY,RX,RY] [--debug] [--input PATH]

CX,CY,RX,RY are fractions of image width/height (e.g. 0.5,0.55,0.46,0.32);
when given in rembg mode, the ellipse is intersected with the matting alpha.
--debug also writes margherita-debug.jpg (alpha shown over a magenta ground)
next to this script for visual inspection before committing outputs.
"""

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageOps

REPO = Path(__file__).resolve().parents[1]
IMG = REPO / "assets" / "img"


def ellipse_mask(size: tuple, cx: float, cy: float, rx: float, ry: float) -> Image.Image:
    """Anti-aliased elliptical mask, drawn at 4x and downscaled."""
    ss = 4
    w, h = size[0] * ss, size[1] * ss
    mask = Image.new("L", (w, h), 0)
    draw = ImageDraw.Draw(mask)
    box = [w * cx - w * rx, h * cy - h * ry, w * cx + w * rx, h * cy + h * ry]
    draw.ellipse(box, fill=255)
    return mask.resize(size, Image.LANCZOS)


def refine_alpha(alpha: Image.Image) -> Image.Image:
    """Erode 1px to kill halo fringes, then feather the edge slightly."""
    alpha = alpha.filter(ImageFilter.MinFilter(3))
    return alpha.filter(ImageFilter.GaussianBlur(2))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=Path.home() / "Downloads" / "margherita.jpeg")
    parser.add_argument("--mode", choices=["rembg", "ellipse"], default="rembg")
    parser.add_argument("--ellipse", help="CX,CY,RX,RY as fractions of image size")
    parser.add_argument("--debug", action="store_true")
    args = parser.parse_args()

    IMG.mkdir(parents=True, exist_ok=True)
    src = ImageOps.exif_transpose(Image.open(args.input)).convert("RGBA")

    if args.mode == "rembg":
        from rembg import new_session, remove
        session = new_session("isnet-general-use")
        cut = remove(src, session=session)
        alpha = cut.getchannel("A")
    else:
        if not args.ellipse:
            parser.error("--mode ellipse requires --ellipse CX,CY,RX,RY")
        cut = src.copy()
        alpha = Image.new("L", src.size, 255)

    if args.ellipse:
        cx, cy, rx, ry = (float(v) for v in args.ellipse.split(","))
        from PIL import ImageChops
        alpha = ImageChops.multiply(alpha, ellipse_mask(src.size, cx, cy, rx, ry))

    alpha = refine_alpha(alpha)
    cut.putalpha(alpha)

    bbox = alpha.getbbox()
    if not bbox:
        raise SystemExit("Empty alpha — nothing segmented; check parameters.")
    margin = round(0.01 * max(cut.size))
    bbox = (max(bbox[0] - margin, 0), max(bbox[1] - margin, 0),
            min(bbox[2] + margin, cut.width), min(bbox[3] + margin, cut.height))
    cut = cut.crop(bbox)
    print(f"Cutout bbox {bbox}, size {cut.size}")

    if args.debug:
        ground = Image.new("RGBA", cut.size, (255, 0, 255, 255))
        ground.alpha_composite(cut)
        debug_path = Path(__file__).parent / "margherita-debug.jpg"
        ground.convert("RGB").save(debug_path, "JPEG", quality=85)
        print(f"Debug overlay: {debug_path}")

    for width in (1000, 600):
        h = round(cut.height * width / cut.width)
        resized = cut.resize((width, h), Image.LANCZOS)
        if width == 1000:
            resized.save(IMG / f"margherita-cutout-{width}.png", "PNG")
            print(f"  margherita-cutout-{width}.png")
        resized.save(IMG / f"margherita-cutout-{width}.webp", "WEBP", quality=80, method=6)
        print(f"  margherita-cutout-{width}.webp")


if __name__ == "__main__":
    main()

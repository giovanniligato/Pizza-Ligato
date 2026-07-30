"""Process source photos and the chef logo into the optimized assets used by the site.

Source images live OUTSIDE the repo (only processed outputs are committed):
  - chef logo   : <repo parent>/chef.png          (512px RGBA, transparent background)
  - oven photo  : ~/Downloads/oven.jpeg

Outputs (committed):
  assets/img/chef.png, chef-light.png
  assets/img/oven-{800,1400}.{webp,jpg}, og-image.jpg
  assets/favicon/favicon-{16,32,192,512}.png, apple-touch-icon.png

Usage: python scripts/process_images.py [--chef PATH] [--oven PATH]
"""

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

REPO = Path(__file__).resolve().parents[1]
IMG = REPO / "assets" / "img"
FAV = REPO / "assets" / "favicon"

GOLD = (212, 165, 116)   # #d4a574
IVORY = (250, 247, 242)  # #faf7f2
IVORY_GLYPH = (240, 233, 223)  # #f0e9df — glyph tint for dark contexts
INK = (26, 26, 26)       # #1a1a1a


def load_rgb(path: Path) -> Image.Image:
    img = Image.open(path)
    img = ImageOps.exif_transpose(img)
    return img.convert("RGB")


def save_resized(img: Image.Image, width: int, stem: str) -> None:
    h = round(img.height * width / img.width)
    resized = img.resize((width, h), Image.LANCZOS)
    resized.save(IMG / f"{stem}-{width}.webp", "WEBP", quality=82, method=6)
    resized.save(IMG / f"{stem}-{width}.jpg", "JPEG", quality=85, optimize=True, progressive=True)
    print(f"  {stem}-{width}.webp / .jpg ({width}x{h})")


def make_og_image(oven: Image.Image, focus: float = 0.42) -> None:
    """1200x630 crop of the oven photo, centered on `focus` (fraction of height)."""
    ratio = 1200 / 630
    crop_w = oven.width
    crop_h = round(crop_w / ratio)
    top = min(max(round(oven.height * focus - crop_h / 2), 0), oven.height - crop_h)
    band = oven.crop((0, top, crop_w, top + crop_h)).resize((1200, 630), Image.LANCZOS)
    band.save(IMG / "og-image.jpg", "JPEG", quality=85, optimize=True, progressive=True)
    print("  og-image.jpg (1200x630)")


def tint_glyph(chef: Image.Image, color: tuple) -> Image.Image:
    """Recolor the logo glyph using its alpha channel as a mask."""
    alpha = chef.getchannel("A")
    out = Image.new("RGBA", chef.size, color + (255,))
    out.putalpha(alpha)
    return out


def badge(chef: Image.Image, size: int, bg=None, glyph_scale: float = 0.68) -> Image.Image:
    """Gold circular badge with the chef glyph, optionally on an opaque square bg."""
    ss = 4  # supersample for a clean circle edge
    big = size * ss
    img = Image.new("RGBA", (big, big), (bg + (255,)) if bg else (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    pad = round(big * 0.02)
    draw.ellipse([pad, pad, big - pad, big - pad], fill=GOLD + (255,))
    g = round(big * glyph_scale)
    glyph = chef.resize((g, g), Image.LANCZOS)
    img.alpha_composite(glyph, ((big - g) // 2, (big - g) // 2))
    return img.resize((size, size), Image.LANCZOS)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--chef", type=Path, default=REPO.parent / "chef.png")
    parser.add_argument("--oven", type=Path, default=Path.home() / "Downloads" / "oven.jpeg")
    args = parser.parse_args()

    IMG.mkdir(parents=True, exist_ok=True)
    FAV.mkdir(parents=True, exist_ok=True)

    print("Logo:")
    chef = Image.open(args.chef).convert("RGBA")
    chef.save(IMG / "chef.png")
    print("  chef.png (copied)")
    tint_glyph(chef, IVORY_GLYPH).save(IMG / "chef-light.png")
    print("  chef-light.png (ivory tint)")

    print("Oven photo:")
    oven = load_rgb(args.oven)
    for width in (800, 1400):
        save_resized(oven, width, "oven")
    make_og_image(oven)

    print("Favicons:")
    for size in (16, 32, 192, 512):
        badge(chef, size).save(FAV / f"favicon-{size}.png")
        print(f"  favicon-{size}.png")
    badge(chef, 180, bg=IVORY).convert("RGB").save(FAV / "apple-touch-icon.png")
    print("  apple-touch-icon.png (180, opaque)")


if __name__ == "__main__":
    main()

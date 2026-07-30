"""Generate the print-ready Pizza-Ligato QR code with the chef logo embedded.

Error correction H (30% redundancy) makes the center badge safe for scanning.
Charcoal-on-ivory keeps the dark-on-light polarity scanners require.

Outputs: qr/pizza-ligato-qr.png (~3300px, print-ready) and a 800px preview.

Usage: python scripts/generate_qr.py [--url URL] [--chef PATH]
"""

import argparse
from pathlib import Path

import qrcode
from PIL import Image, ImageDraw
from qrcode.image.styledpil import StyledPilImage
from qrcode.image.styles.colormasks import SolidFillColorMask
from qrcode.image.styles.moduledrawers.pil import RoundedModuleDrawer

REPO = Path(__file__).resolve().parents[1]
QR_DIR = REPO / "qr"

INK = (26, 26, 26)       # #1a1a1a
IVORY = (250, 247, 242)  # #faf7f2
GOLD = (212, 165, 116)   # #d4a574


def logo_badge(chef_path: Path, size: int = 1024) -> Image.Image:
    """Ivory disc with a thin gold ring and the chef glyph, for the QR center."""
    ss = 4
    big = size * ss
    img = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    pad = round(big * 0.015)
    ring = round(big * 0.018)
    draw.ellipse([pad, pad, big - pad, big - pad], fill=GOLD + (255,))
    draw.ellipse([pad + ring, pad + ring, big - pad - ring, big - pad - ring],
                 fill=IVORY + (255,))
    glyph_size = round(big * 0.62)
    glyph = Image.open(chef_path).convert("RGBA").resize((glyph_size, glyph_size), Image.LANCZOS)
    img.alpha_composite(glyph, ((big - glyph_size) // 2, (big - glyph_size) // 2))
    return img.resize((size, size), Image.LANCZOS)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default="https://giovanniligato.github.io/Pizza-Ligato/")
    parser.add_argument("--chef", type=Path, default=REPO / "assets" / "img" / "chef.png")
    args = parser.parse_args()

    QR_DIR.mkdir(parents=True, exist_ok=True)

    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_H,
                       box_size=80, border=4)
    qr.add_data(args.url)
    qr.make(fit=True)
    img = qr.make_image(
        image_factory=StyledPilImage,
        module_drawer=RoundedModuleDrawer(),
        color_mask=SolidFillColorMask(front_color=INK, back_color=IVORY),
    ).convert("RGBA")

    badge_size = round(img.width * 0.24)
    badge = logo_badge(args.chef, badge_size)
    img.alpha_composite(badge, ((img.width - badge_size) // 2, (img.height - badge_size) // 2))

    out = img.convert("RGB")
    out.save(QR_DIR / "pizza-ligato-qr.png", "PNG")
    print(f"qr/pizza-ligato-qr.png ({out.width}x{out.height}) -> {args.url}")

    preview = out.resize((800, 800), Image.LANCZOS)
    preview.save(QR_DIR / "pizza-ligato-qr-preview.png", "PNG")
    print("qr/pizza-ligato-qr-preview.png (800x800)")


if __name__ == "__main__":
    main()

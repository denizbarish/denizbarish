"""GitHub avatar -> portrait.txt. Pillow-only, no cv2/rembg."""
import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets" / "me.jpg"  # https://github.com/denizbarish.png?size=460
OUT = ROOT / "assets" / "portrait.txt"

RAMP = " `.:~;=+?|)]oX#%&@"
CELL_ASPECT = 0.52
# Background is a navy studio gradient (blue beats red by 20+, green by 10+);
# skin and the black shirt never do, so those pixels map to blank, not dots.
BG_BLUE_OVER_RED, BG_BLUE_OVER_GREEN = 20, 10
# Fixed head-and-shoulders crop of the 460x460 avatar; re-tune if you swap image.
BOX = (40, 10, 420, 380)


def convert(cols: int = 76, box: tuple = BOX, gamma: float = 1.0) -> list[str]:
    from PIL import Image, ImageFilter, ImageOps

    im = Image.open(SRC).convert("RGB").crop(box)
    w, h = im.size
    rows = max(1, round(cols * h / w * CELL_ASPECT))
    small = im.filter(ImageFilter.GaussianBlur(1)).resize((cols, rows), Image.LANCZOS)
    rgb = list(small.get_flattened_data())
    lum = list(ImageOps.autocontrast(small.convert("L"), cutoff=2).get_flattened_data())
    n = len(RAMP) - 1
    # dark -> dense char; blue backdrop -> blank
    lines = []
    for r in range(rows):
        out = []
        for i in range(r * cols, (r + 1) * cols):
            red, green, blue = rgb[i]
            if blue - red > BG_BLUE_OVER_RED and blue - green > BG_BLUE_OVER_GREEN:
                out.append(" ")
            else:
                out.append(RAMP[min(n, int(((255 - lum[i]) / 255) ** gamma * n + 0.5))])
        lines.append("".join(out).rstrip())
    while lines and not lines[-1]:
        lines.pop()
    return lines


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cols", type=int, default=76)
    ap.add_argument("--box", type=int, nargs=4, default=BOX)
    ap.add_argument("--gamma", type=float, default=1.0)
    args = ap.parse_args()
    lines = convert(args.cols, tuple(args.box), args.gamma)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{len(lines)} rows x {max(map(len, lines))} cols -> {OUT.relative_to(ROOT)} from {SRC.name}")


if __name__ == "__main__":
    main()

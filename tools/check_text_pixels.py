"""Visual regression for the 955 indexed palette, default 544x408 captures and the natural five slots."""
from pathlib import Path
import sys
from PIL import Image


def frame(run, second):
    path = run / f"scummvm-worldbroke-{second:05d}.png"
    with Image.open(path) as image:
        if image.size != (544, 408):
            raise SystemExit(f"Unexpected dimensions at {path}")
        return image.convert("RGB")


def count(image, rect, rgb):
    return sum(pixel == rgb for pixel in image.crop(rect).getdata())


def choices(image):
    if count(image, (180, 380, 360, 406), (255, 255, 255)) > 50:
        raise SystemExit("White checkerboard covers the scene")
    # The idle script requests blue. Cyan is reserved for hover.
    return tuple(count(image, (0, y, 365, y + 17), (16, 158, 255)) for y in (315, 351))


if __name__ == "__main__":
    dialog, busy = map(Path, sys.argv[1:])
    first = choices(frame(dialog, 92))
    second = choices(frame(dialog, 119))
    # Both old placeholder rows had exactly 123 foreground pixels. The two
    # real prompts have opposite long/short ordering with this fallback font.
    if min(*first, *second) < 180 or first[0] <= first[1] or second[0] >= second[1]:
        raise SystemExit(f"Inspect dialogue glyphs {first} -> {second}")
    slot = frame(busy, 34)
    rect = (66, 107, 239, 122)
    if count(slot, rect, (0, 0, 0)) < 2300 or count(slot, rect, (247, 247, 231)) < 15:
        raise SystemExit("First saved name or its black background is missing")
    print("PASS menu contrast, bar transparency and two distinct prompts", first, second)

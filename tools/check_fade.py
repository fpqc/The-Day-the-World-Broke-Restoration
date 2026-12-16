"""Validate a fresh fade.ini run at -d5, including decoded pixels (Pillow)."""
import re
import sys
from collections import defaultdict
from pathlib import Path

from PIL import Image, ImageStat


def check(folder):
    phases = defaultdict(list)
    frames = {}
    gain = None
    for line in (folder / "log").read_text(errors="replace").splitlines():
        if "Fade transitions are not implemented" in line or "Unsupported fade" in line:
            raise ValueError(line)
        match = re.search(r"Indexed fade (\d+) phase (\d+) gain (\d+)", line)
        if match:
            start, phase, gain = map(int, match.groups())
            if not 0 <= phase < 512 or gain != abs(phase - 256):
                raise ValueError(line)
            phases[start].append(phase)
        if "Scene Transition Ended" in line:
            gain = None
        shot = re.search(r"Saved screenshot '([^']+png)'", line)
        if shot:
            with Image.open(folder / Path(shot[1]).name) as im:
                frames[len(frames)] = gain, ImageStat.Stat(im.convert("RGB")).mean
    if len(phases) < 2:
        raise ValueError("Missing opening fades")
    for values in list(phases.values())[:2]:
        if values != sorted(values) or values[0] > 16 or min(abs(p - 256) for p in values) > 25 or values[-1] < 480:
            raise ValueError("Incomplete fade through black")
    # Incoming logo after the second click. Compare each channel with
    # the fully lit logo before its movie starts changing the image.
    gain, mid = frames[6]
    _, lit = frames[7]
    if gain is None or not 64 < gain < 212 or min(lit) < 50:
        raise ValueError("Logo capture outside test window")
    if max(abs(a - b * gain / 256) for a, b in zip(mid, lit)) > 8:
        raise ValueError((gain, mid, lit))
    print("Opening fades passed", gain, mid, lit)


if __name__ == "__main__":
    check(Path(sys.argv[1]))

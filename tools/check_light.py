"""Check logo, image coverage, mask handlers and both photo renderers."""
import re
import sys
from pathlib import Path
from statistics import median
from PIL import Image
from check_photo import check
from check_release import trace, ordered


def decode(c):
    v = c / 255
    return v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4


def encode(v):
    return 255 * (12.92 * v if v <= .0031308 else 1.055 * v ** (1 / 2.4) - .055)


def verify(smooth, classic, mask, logo):
    for folder in (smooth, classic):
        check(folder)
    if "Linear dissolve" in trace(classic):
        raise ValueError("Classic mode selected the new renderer")
    text = trace(smooth).split("REPLAY e04b3 click", 1)[1]
    before, marker, after = text.partition("CAPTURE 44000")
    weights = [int(x) for x in re.findall(r"Linear dissolve \d+ weight (\d+)", before)]
    if not marker or not weights or not 45 < weights[-1] < 211 or "Linear dissolve" not in after:
        raise ValueError("Missed mid-dissolve capture, check host frame pacing")
    t = weights[-1] / 256
    files = sorted(smooth.glob("scummvm-worldbroke-*.png"))
    a, mid, b = [Image.open(files[i]).convert("RGB") for i in (43, 44, 45)]
    errors = []
    for y in range(10, 390, 5):
        if 170 < y < 240:  # SDL screenshot notification
            continue
        for x in range(10, 530, 5):
            for l, m, r in zip(a.getpixel((x, y)), mid.getpixel((x, y)), b.getpixel((x, y))):
                if abs(l - r) > 70:
                    errors.append(abs(m - encode((1-t)*decode(l) + t*decode(r))))
    if len(errors) < 500 or median(errors) > 6:
        raise ValueError("Unexpected linear-light pixels")
    log = trace(mask)
    for script in ("ddbe0a", "126f1", "3dca3"):
        if f"Miniscript error in ({script} " in log:
            raise ValueError(script)
    ordered(log, "Modifier ddbe0a 'PE->set wm.cursorelement to none' consumed message (2001,0)", "Indexed image fade d4db",
            "Object 126f1 ", "'disablebuttons' to ddf547", "Object 126f1 ", "'setLayer' to 478079 'maskoverlay' with value 973")
    ordered(trace(logo), "'Play' to d165 'HMILOGO'", "Movie d165 remapped indexed palette", "'At Last Cell' to d165")
    if "Alpha fade was applied" in log or "Indexed image fade 25f0d9" not in log:
        raise ValueError("Check title opacity")
    print("PASS mask, logo, image fades and", len(errors), "contrast samples. Median error", round(median(errors), 2))


if __name__ == "__main__":
    verify(*map(Path, sys.argv[1:]))

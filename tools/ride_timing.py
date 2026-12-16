"""Compare the first descent using matched visual landmarks (OpenCV, NumPy)."""
from pathlib import Path
import cv2
import numpy as np
import sys


def measurements(image):
    # Center doors, omitting the screenshot notification strip.
    im = cv2.resize(image, (160, 120))
    door = im[72:103, 50:88].astype(float)
    red = np.mean((door[:, :, 2] - door[:, :, 1]) > 55)
    return red, door.mean()


def movie(path):
    stream = cv2.VideoCapture(str(path))
    fps = stream.get(cv2.CAP_PROP_FPS)
    i = 0
    while stream.grab():
        if i % 6 == 0:
            ok, image = stream.retrieve()
            if not ok:
                raise ValueError(i)
            # Part 1 stream has the webcam and chat on the left.
            yield i / fps, *measurements(image[:, round(image.shape[1] * .29):])
        i += 1
    stream.release()


def windows(folder):
    for p in sorted(folder.glob("scummvm-worldbroke-*.png")):
        second = int(p.stem.split("-")[-1])
        if second >= 46:
            yield second, *measurements(cv2.imread(str(p)))


def landmarks(samples):
    t, red, brightness = np.array(list(samples)).T
    # Use the same red coverage threshold on both sets of frames.
    doors = t[red > .40]
    groups = [g for g in np.split(doors, np.where(np.diff(doors) > 2)[0] + 1)
              if len(g) >= 2]
    if len(groups) != 2:
        raise ValueError(f"Need both red door passes, got {groups}")
    first, last = groups
    middle = (t > first[-1]) & (t < last[0])
    dark = t[middle & (brightness < 56)]
    if not len(dark):
        raise ValueError("Dark cabin not detected")
    # First sample of each phase, measured on the capture clock.
    light = t[middle & (t > dark[-1]) & (brightness >= 56)][0]
    markers = np.array([first[0], dark[0], light, last[0]])
    return markers


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("ride_timing.py elevator.webm windows-captures")
    ref = landmarks(movie(Path(sys.argv[1])))
    native = landmarks(windows(Path(sys.argv[2])))
    print("Seconds from first red door coverage, including closing and opening motion")
    for name, r, n in zip(("close", "dark", "light", "reopen"), ref-ref[0], native-native[0]):
        print(f"{name:8} recording {r:5.1f}  native {n:5.1f}  difference {n-r:+5.1f}")

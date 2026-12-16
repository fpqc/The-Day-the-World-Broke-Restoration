"""Inspect the static left side of a PD01NW pod capture for N30 stripes."""
import argparse
from PIL import Image, ImageChops, ImageStat


def check(path):
    with Image.open(path) as capture:
        if capture.size != (544, 408):
            raise ValueError("Use a native unscaled game capture")
        im = capture.convert("RGB")
    # Avoid the moving face and the screenshot notification.
    patch = im.crop((0, 10, 170, 240))
    delta = ImageChops.difference(patch, im.crop((1, 10, 171, 240)))
    means = ImageStat.Stat(delta).mean
    print(path, "mean horizontal RGB differences", [round(x, 2) for x in means])
    # Good frame ~7-10 per channel. Packed bytes read as indices ~73-108.
    if max(means) > 35 or min(ImageStat.Stat(patch).stddev) < 20:
        raise ValueError("Striped or empty pod background")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("capture")
    check(parser.parse_args().capture)

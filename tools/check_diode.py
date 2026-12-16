"""Detect premature departure audio on the first conversation with Diode."""
import argparse
from pathlib import Path
import re


def check(path, full=False):
    log = Path(path).read_text(errors="replace")
    pod = log.index("'Scene Started' to f325b ")
    intro = log.index("'Scene Started' to 324d22 'DI01'", pod)
    end = log.find("'Scene Started' to f325b ", intro)
    window = log[pod:end if end >= 0 else None]
    for forbidden in ("'Stop' to c7987 'DiodeWalks.aiff'", "'Scene Started' to 10a81e ",
                      "Miniscript error in (35925 ", "'Scene Started' to 23f755 "):
        if forbidden in window:
            raise ValueError(forbidden)
    reply = re.search(r"'Mouse Up' to \w+ 'response[12]'", window[intro-pod:])
    if not reply:
        raise ValueError("No first reply")
    pos = intro - pod + reply.end()
    for event in ("'Play' to ad04 'sound'", "Object ad04 'sound' posted message (202,0)",
                  "'toonUpdate->Play' posted message"):
        pos = window.index(event, pos) + len(event)
    if full and (end < 0 or "'Scene Started' to 462cce 'DI03'" not in window[pos:]):
        raise ValueError("Missing pole conversation or return to pod")
    print(path, "first reply and audio passed", "including DI03 and return" if full else "")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log")
    parser.add_argument("--full", action="store_true")
    args = parser.parse_args()
    check(args.log, args.full)

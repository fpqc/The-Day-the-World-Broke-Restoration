"""Check one fresh Windows run, from launch to the game's own close event."""
import argparse
from pathlib import Path
import re

from check_valves import item, routes, scene


def checkpoints():
    yield "new game", [scene(s) for s in "d50c e07f ef43 25a75b dc71f7 13dcb 15c24".split()]
    yield "briefing", [scene(s) for s in "bb700 c194d e20c0 e4aff eb430 ef736 50ac08 508687".split()]
    yield "kit", ["'Mouse Up' to 514cc", "'advanceslides' to 60783", scene("4f9cc7"), "'ekitfound' to 3cbed7"]
    yield "descent", [scene(s) for s in "15c24 1504d dd350d 2caf0e 57e20a 10009b 34398 e0678".split()]
    yield "fitted", ["'Mouse Up' to 3993f", scene("133a31"), scene("e36d"), scene("dd38cf")]
    yield "records", [scene(s) for s in "12292 137ab 1425ba".split()]
    yield "postcard", [scene("32d230"), item("Insert", "556f4"), scene("328fdc"),
                       item("Delete", "556f4"), item("Insert", "5739f"), scene("5ccfb"),
                       item("Delete", "5739f"), scene("50263")]
    yield "board", [scene("94c53"), scene("5474d"),
                    "'Element Show' to b4783 'circuitBoard'", item("Insert", "5739f"),
                    scene("1ec07a"), item("Delete", "5739f"), "Modifier 1eecf1 'SS->freePods+=1' consumed", scene("c005")]
    for key in ("sludge-request", "photo", "carbine", "phlange", "ambient", "waterfall", "ending"):
        # Adjacent routes share their boundary scene.
        yield key, routes[key][1:] if key in ("waterfall", "ending") else routes[key]


def check(path, partial):
    text = path.read_text(encoding="cp1252", errors="replace")
    if text.count("REPLAY d50c click") != 1 or text.count(scene("d50c")) != 1:
        raise ValueError("Expected one opening")
    for forbidden in (scene("3787ea"), scene("377e5e"), "TEST ", "Unsupported fade", "Fade transitions are not implemented"):
        if forbidden in text:
            raise ValueError(forbidden)
    serials = [int(s) for s in re.findall(r"INPUT \d+ (\d+) ", text)]
    rejected = [int(s) for s in re.findall(r"REJECT (\d+)", text)]
    # A rejected attempt was never delivered. Count it for serial continuity
    # but never let it satisfy any of the actual gameplay checkpoints.
    if rejected:
        print("Undelivered attempts", rejected)
    if sorted(serials + rejected) != list(range(1, len(serials) + len(rejected) + 1)):
        raise ValueError("Non-contiguous input capture")
    pos = 0
    for label, events in checkpoints():
        for event in events:
            found = text.find(event, pos)
            if found < 0:
                if partial:
                    print("Next", label, event)
                    return
                raise ValueError(f"{label} missing {event}")
            pos = found + len(event)
        print("Reached", label)
    if "--- Log closed successfully." not in text[pos:]:
        raise ValueError("Wait for normal shutdown")
    print("Complete", len(serials), "live actions")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    parser.add_argument("--partial", action="store_true")
    args = parser.parse_args()
    check(args.log, args.partial)

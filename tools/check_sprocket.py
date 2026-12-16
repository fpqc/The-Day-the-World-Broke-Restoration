"""Check actual item messages and scene order along the Sprocket quest."""
import argparse
from pathlib import Path


def scene(guid):
    return "'Scene Started' to " + guid + " "


def item(action, guid):
    return f"'{action}Artifact' to 3cbed7 'ekit' with value Object {guid} "


def check(log, route):
    s = Path(log).read_text(errors="replace")
    if route in ("sprocket-first", "ohm-first"):
        events = [item("Insert", "556f4"), scene("328fdc"), scene("d7f18"),
                  item("Delete", "556f4"), item("Insert", "5739f")]
        events.insert(0 if route == "sprocket-first" else len(events), scene("32d230"))
        events += [scene("5ccfb"), item("Delete", "5739f"), scene("10a631"),
                   scene("50263"), scene("d76a0")]
    else:
        events = []
        if route == "continuous":
            events += [scene("5474d"), "TE->insert circuitBoard;circuitBoardHere=false;circuitBoardModified=true' consumed",
                       item("Insert", "5739f")]
        events += [scene("f67d8"), scene("1ec07a"), scene("d6ce5"), item("Delete", "5739f"),
                   scene("c9020"), "SS->freePods+=1' consumed"]
        if route == "reload":
            events.append(scene("c005"))
    pos = 0
    for event in events:
        if not event.startswith("'Scene Started'") and s.count(event) != 1:
            raise ValueError(f"Expected one occurrence of {event}, found {s.count(event)}")
        pos = s.index(event, pos) + len(event)
    print(route, "passed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("route", choices=["sprocket-first", "ohm-first", "continuous", "reload"])
    parser.add_argument("log")
    args = parser.parse_args()
    check(args.log, args.route)

"""Check actual CursorMan replacements for a natural shop approach."""
from pathlib import Path
import sys
from check_release import ordered, trace


def check(folder):
    log = trace(folder)
    ordered(log, "Found plug-in workspace/RESOURCE/CURSORS.C95",
            "Found plug-in workspace/RESOURCE/TDTWB.C95")
    if any("Cursor resource" in line and "missing" in line for line in log.splitlines()):
        raise SystemExit("Missing cursor resource")
    for hover, resource, hotspot in [
        ("dd05d3 hover 270 200", 10038, "8,1"),
        ("dd3db0 hover 26 200", 20000, "1,7"),
        ("dd3db0 hover 518 200", 20001, "13,7"),
        ("dd3db0 hover 270 40", 10011, "5,1"),
        ("34398 hover 273 162", 10005, "6,1"),
        ("34398 hover 518 200", 20001, "13,7"),
        ("34398 hover 26 200", 20000, "1,7"),
    ]:
        _, marker, rest = log.partition("REPLAY " + hover)
        if not marker:
            raise SystemExit("Missing " + hover)
        interval = rest.split("REPLAY ", 1)[0]
        ordered(interval, f"Cursor resource {resource} ready",
                f"Cursor displayed 32x32 hotspot {hotspot}")
    print("PASS forward, left, right, background, hand and repeated turn hovers")


if __name__ == "__main__":
    check(Path(sys.argv[1]))

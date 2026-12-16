"""Feed scene-checked input to a private native live probe. No desktop input."""
import argparse
from pathlib import Path
import re
import time


GATES = {
    "mask": "Image asset 3993f -> EAnB0",
    "alarm": "playklaxon' to 2cdba8 ",
    "returnlift": "'At Last Cell' to faba7a ",
    "bottom": "'At Last Cell' to 11e90 ",
    "pole": "'At Last Cell' to 7fc9c ",
    "desk": "'Scene Transition Ended' to 107da3 ",
    "map": "'Pause' to 53878 'Map02_mToon'",
    "slide": "'advanceslides' to 60783 ",
    "works": "'At Last Cell' to edcc 'BigDoor(CBt)_mToon'",
    "magnetic": "'At Last Cell' to 9c0b1 'BMElevDoorInside_mToon'",
    "greenhouse": "'At Last Cell' to 84de3 ",
    "tunnel": "'At Last Cell' to 4272d4 ",
    "exit": "'At Last Cell' to 43ada3 ",
    "lift": "'At Last Cell' to a8bec ",
    "bar": "Object 3cf0a9 'barStopped->enabled&barIsUp?MOWillLowerCBar' posted",
    "outer": "'At Last Cell' to ae576 'IWWalkDoorOpen_mToon'",
    "inner": "'Element Hide' to 205ff 'IW03EEDoorOpen_mToon'",
    "ingot": "Continue->reset ingot game' consumed",
    "hub": "'InsertArtifact' to 3cbed7 'ekit' with value Object 52e04 ",
}


def tail(folder):
    with (folder / "log").open("rb") as stream:
        stream.seek(max(0, stream.seek(0, 2)-262144))
        return stream.read().decode("cp1252", errors="replace")


def send(folder, actions, timeout=35):
    path = folder / "input.txt"
    for action in actions:
        scene, op, x, y = action.split(",")
        if op not in ("m", "c", "d", "u", "k", "reply", *GATES) or not re.fullmatch("[0-9a-f]+", scene):
            raise ValueError(action)
        if not 0 <= int(x) < (128 if op == "k" else 544) or not 0 <= int(y) < 408:
            raise ValueError(action)
        deadline = time.monotonic() + timeout
        while True:
            log = tail(folder)
            active = re.findall(r"LIVE \d+ ([a-f0-9]+)", log)[-1:]
            # A completed transition can precede the next periodic capture.
            # Never let a stale capture authorize input in the previous room.
            if op in ("m", "c", "u", "d", "k", "alarm"):
                ready = re.findall(r"(?:LIVE \d+ |'Scene Transition Ended' to )([a-f0-9]+)", log)
                if ready:
                    active = ready[-1:]
            if active == [scene]:
                if op in GATES:
                    recent = log.rsplit("INPUT ", 1)[-1]
                    gate = GATES[op]
                    if gate in recent and (op == "alarm" or "LIVE " in recent.split(gate, 1)[1]):
                        op = "m" if op == "hub" else "c"
                        break
                elif op != "reply":
                    break
                else:
                    # Never guess a dialogue duration. Wait for the authored button.
                    row = {325: 1, 358: 2, 391: 3}[int(y)]
                    recent = log.rsplit("INPUT ", 1)[-1]
                    events = re.findall(r"'Element (Show|Hide)' to \w+ 'response%d'" % row, recent)
                    # A newly shown button can still be below the viewport.
                    # Wait for a capture after ControlUp finishes on first entry.
                    visible = recent.rsplit("'Element Show' to ", 1)[-1]
                    if events[-1:] == ["Show"] and "LIVE " in visible and (
                            "'ControlUp!' to " not in recent or "'barStopped' to 3cf8b5" in recent):
                        op = "c"
                        break
            if time.monotonic() > deadline:
                raise RuntimeError("No scene " + scene)
            time.sleep(.25)
        # A manual door click may have been needed while waiting for a scene.
        serial = int(path.read_text().split()[0]) + 1
        path.write_text(f"{serial} {scene} {op} {int(x)} {int(y)} .")
        while True:
            log = tail(folder)
            if re.search(rf"REJECT {serial}\b", log):
                raise RuntimeError("Rejected " + action)
            if re.search(rf"INPUT \d+ {serial} ", log):
                break
            if time.monotonic() > deadline:
                raise RuntimeError("No acknowledgement " + action)
            time.sleep(.15)
        print(serial, action, flush=True)
        time.sleep(.35)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, fromfile_prefix_chars="@")
    parser.add_argument("folder", type=Path)
    parser.add_argument("--timeout", type=int, default=35, help="seconds to wait per expected scene")
    parser.add_argument("actions", nargs="+")
    args = parser.parse_args()
    send(args.folder, args.actions, args.timeout)

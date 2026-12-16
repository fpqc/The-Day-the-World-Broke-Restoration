"""Read selected fields of a worldbroke mTSV v2 checkpoint without modifying it."""
import argparse
import json
from pathlib import Path
import struct


# MPL variables 788, 797, 808, 815 and K.PodRoom.*.q.leftPod.
QUESTS = {"Diode": (0x88397, 4), "Phlange": (0x1299c8, 2),
          "Ohm": (0x1156a4, 3), "Carbine": (0x157058, 18)}


def read(data):
    if not data.startswith(b"mTSV\0\0\0\2"):
        raise ValueError("Expected an mTSV version 2 game slot")

    def field(guid, name, fmt=">i"):
        key = struct.pack(">IH", guid, len(name)) + name.encode("ascii")
        if data.count(key) != 1:
            raise ValueError(f"Expected exactly one {guid:x} {name}")
        return struct.unpack_from(fmt, data, data.index(key) + len(key))[0]

    quests = {name: field(guid, "quest") for name, (guid, _) in QUESTS.items()}
    return dict(quests=quests,
                vacated=[n for n, v in quests.items() if v == QUESTS[n][1]],
                freePods=field(0x1ea9d2, "freePods"),
                phone=field(0x13f5e6, "videophoneOn", ">?"),
                heardAllClear=field(0x15459c, "heardallclear", ">?"),
                medallion=field(0x106e11, "medallionCel"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("slots", type=Path, nargs="+")
    parser.add_argument("--complete", action="store_true", help="require four departures and VPVC01 acknowledgement")
    args = parser.parse_args()
    for slot in args.slots:
        state = read(slot.read_bytes())
        print(json.dumps(dict(path=str(slot), **state)))
        if args.complete and (len(state["vacated"]) != 4 or not state["heardAllClear"]):
            raise SystemExit("Incomplete valve checkpoint")

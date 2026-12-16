"""Check the calibrated retirement photo and its audio callback on native Windows."""
from pathlib import Path
import re
import sys
from check_release import ordered, trace


def check(folder):
    text = trace(folder)
    _, click, visit = text.partition("REPLAY e04b3 click 112 292")
    if not click:
        raise SystemExit("Photo click missing")
    visit = visit.split("REPLAY ", 1)[0]
    ended = "'Scene Transition Ended' to 8d0ab"
    ordered(visit, "Modifier 420cbd", "'Scene Started' to 8d0ab",
            "WorldBroke dissolve start", "WorldBroke dissolve end", ended, "'Play' to 66b62")
    starts = re.findall(r"WorldBroke dissolve start (\d+) duration (\d+)", visit)
    ends = re.findall(r"WorldBroke dissolve end (\d+) elapsed (\d+)", visit)
    if len(starts) != 1 or len(ends) != 1 or visit.count(ended) != 1:
        raise SystemExit("Expected one photo transition and completion")
    start, target = map(int, starts[0])
    end, elapsed = map(int, ends[0])
    if target != 450 or end - start != elapsed or not target <= elapsed <= 520:
        raise SystemExit(f"Check timing or host load {start=} {end=} {elapsed=} {target=}")
    print(f"PASS photo dissolve {elapsed} ms, one completion and MN10S01 playback request")


if __name__ == "__main__":
    check(Path(sys.argv[1]))

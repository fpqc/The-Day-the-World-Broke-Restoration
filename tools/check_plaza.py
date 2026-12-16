"""Verify the loaner return and a fresh Plaza restore via the upper right slots."""
from pathlib import Path
import sys
from check_release import ordered, trace


def check(exit_run, restored):
    ordered(trace(exit_run), "Image asset 13850 -> OHM.PICT", "REPLAY 137ab click 36 220",
            "'Scene Started' to 120c8", "'Scene Started' to 10e46", "'Mouse Up' to 41ddb",
            "'Play' to 49289 'cantkeepmask'", "'Stop' to 49289", "'Element Hide' to 478079",
            "'Scene Started' to 1425ba", "'SRgame8' consumed message (900,389)")
    name = "saves/worldbroke.game8.dat"
    saved = (exit_run / name).read_bytes()
    if not saved or saved != (restored / name).read_bytes():
        raise SystemExit("Different Plaza checkpoint")
    s = trace(restored)
    load = "'SRgame8' consumed message (900,390)"
    ordered(s, load, "'Scene Started' to 1425ba", "'Scene Started' to 141ce4",
            "'Scene Started' to 145e6a")
    if "'Element Show' to 478079" in s.split(load, 1)[1]:
        raise SystemExit("Loaner returned after leaving the Hall")
    print("PASS loaner returned, Plaza saved, cold restore and two moves")


if __name__ == "__main__":
    check(*map(Path, sys.argv[1:]))

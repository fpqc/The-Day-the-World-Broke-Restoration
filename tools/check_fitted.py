"""Verify a mask through cold restore and both Hall of Records guard responses."""
from pathlib import Path
import sys
from check_release import ordered, trace


def check(save, load, fitted, bare):
    ordered(trace(save), "Image asset 3993f -> EAnB0", "'Mouse Up' to 3993f",
            "'Scene Started' to 133a31", "'Scene Started' to e36d",
            "'Scene Started' to dd38cf", "REPLAY 377e5e key 13",
            "'SRgame7' consumed message (900,387)", "'SRNameRoom' consumed message (900,411)")
    slot = "saves/worldbroke.game7.dat"
    original = (save / slot).read_bytes()
    if not original or any((run / slot).read_bytes() != original for run in (load, fitted, bare)):
        raise SystemExit("Expected the same saved slot in each private run")
    restore = "'SRgame7' consumed message (900,388)"
    ordered(trace(load), restore, "'Element Show' to 478079 'maskoverlay'",
            "'ekitOpen' to eebdf", "'ShowArtifact' to 7c8fe", "'ShowArtifact' to 3cdbd0",
            "'ekitClosed' to eebdf", "'Scene Started' to e540f", "'Scene Started' to e04b3")
    for run, wearing in ((fitted, True), (bare, False)):
        s = trace(run)
        ordered(s, restore if wearing else "REPLAY 3787ea click 120 267",
                "'Scene Started' to dcda4b", "'Scene Started' to f402",
                "'Scene Started' to 12292", "REPLAY 12292 click 270 213",
                "'Mouse Up' to 249add", "'Scene Started' to 12415", "'Scene Started' to e3e3")
        scan = s.split("REPLAY 12292 click 270 213", 1)[1]
        allow = "'Play' to 121ea 'BDAllow.aif'"
        deny = "'Play' to 11ced 'BDDeny.aif'"
        door = "'Play' to 938d06 'HallDoor_mToon'"
        inside = "'Scene Started' to 120c8"
        if wearing:
            ordered(scan, allow, "'Scene Started' to 10804", door, inside)
            if deny in scan:
                raise SystemExit("Guard denied fitted mask")
        else:
            ordered(scan, deny, "'Scene Started' to 10804", "'Scene Transition Ended' to 102c7")
            if any(x in scan for x in (allow, door, inside)):
                raise SystemExit("Unexpected admission without mask")
    print("PASS fitted save, cold load, inventory, Manny, guard approval and denial")


if __name__ == "__main__":
    check(*map(Path, sys.argv[1:]))

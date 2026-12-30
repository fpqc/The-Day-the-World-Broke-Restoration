"""Check actual targets and author events. Scene entry alone can mask a failed restore."""
from pathlib import Path
import sys


def ordered(log, *tokens):
    pos = 0
    for token in tokens:
        found = log.find(token, pos)
        if found < 0:
            raise SystemExit(f"Missing after offset {pos}: {token}")
        pos = found + len(token)


def check(case, path):
    log = Path(path).read_text(encoding="cp1252", errors="replace")
    for line in log.splitlines():
        if ("Miniscript error" in line and "(ddbe0a " not in line) or any(
                term in line for term in ("ERROR:", "Assertion failed", "dumped core",
                                         "SIGSEGV", "Failed to assign value to proxy")):
            raise SystemExit(line)
    gear = "'Mouse Up' to 3cae9e"
    menu = "'Scene Started' to 378ed0"
    # Require the Up modifier and both motion events on the bar before gear input.
    bar = ("Modifier 3cda5e 'ControlUp!->Into Scene, Up<-Control Down!' consumed message (900,336)",
           "posted message (501,0) 'Motion Started' to 3cf8b5 'controlbar'",
           "posted message (502,0) 'Motion Started' to 3cf8b5 'controlbar'")
    south = "'Scene Started' to dc71f7"
    east = "'Scene Started' to dc653e"
    if case == "slot-save":
        ordered(log, south, *bar, gear, menu, "'Scene Started' to 377e5e",
                "'Element Enable Edit' to 44c2cd", "REPLAY 377e5e key 120",
                "REPLAY 377e5e key 121", "REPLAY 377e5e key 13",
                "'SRgame1' consumed message (900,375)",
                "'SRNameRoom' consumed message (900,411)", menu)
    elif case == "slot-restore":
        ordered(log, south, east, *bar, gear, menu, "'Scene Started' to 3787ea",
                "'SRNameRoom' consumed message (900,412)",
                "'SRgame1' consumed message (900,376)", south,
                "'Mouse Up' to ddc336", east)
        if "attempting to open save file" in log:
            raise SystemExit("Save file missing")
    elif case in ("kit", "iron", "iron-load", "iron-close", "iron-fast", "iron-retry"):
        scene = "dc71f7" if case == "kit" else "dca9e2"
        prefix = ["TEST EkitFound", "'ekitfound-ekit behavior' consumed message (900,110)"]
        if case == "iron":
            prefix += ["TEST IW03SS", "'Scene Started' to dca9e2", "'Mouse Up' to 12dba3",
                       "Modifier 59b98", "consumed message (900,91)"]
        if case.startswith("iron-"):
            if "TEST EkitFound" in log or "TEST IW03SS" in log:
                raise SystemExit("Expected a real restore")
            prefix = [gear, menu, "'Scene Started' to 3787ea",
                      "'SRNameRoom' consumed message (900,412)",
                      "'SRgame2' consumed message (900,378)",
                      "'ekitfound' to 3cbed7", "'Scene Started' to dca9e2"]
            if case in ("iron-close", "iron-fast", "iron-retry"):
                prefix.extend(["'Scene Started' to 43b5c", "'Scene Started' to dca9e2"])
        ordered(log, *prefix, *bar, "'Mouse Up' to 3cbed7", "posted message (900,218)",
                "'ekitOpen' to eebdf", "'ekitOpen' to " + scene,
                "'Mouse Up' to 3cbed7", "posted message (900,176)",
                "'ekitClosed' to eebdf", "'ekitClosed' to " + scene, gear, menu)
        if case.startswith("iron"):
            ordered(log, *prefix, "'ekitOpen' to eebdf",
                    "'ShowArtifact' to 3cbe9b 'hubcap' with value 0",
                    "'ShowArtifact' to 7c8fe 'medallion' with value 1",
                    "'ShowArtifact' to 3cdbd0 'note' with value 2")
        if case == "iron":
            ordered(log, menu, "'SRgame2' consumed message (900,377)",
                    "'SRNameRoom' consumed message (900,411)", menu)
    else:
        raise SystemExit("Unknown UI fixture")
    print("PASS", case, path)


if __name__ == "__main__":
    check(*sys.argv[1:])

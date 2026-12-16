"""Check release logs without relying on development-only harness or variable traces."""
from pathlib import Path
import sys


def trace(run):
    text = (run / "log").read_text(encoding="cp1252", errors="replace")
    for line in text.splitlines():
        if line.startswith(("TEST ", "INPUT ", "REJECT ", "ERROR:")) or any(
                key in line for key in ("Command type 219 was ignored", "Unsupported calculated field",
                                        "SIGSEGV", "dumped core", "Assertion failed", "Miniscript error in (53cfc")):
            raise SystemExit(line)
    return text


def ordered(text, *tokens):
    pos = 0
    for token in tokens:
        i = text.find(token, pos)
        if i == -1:
            raise SystemExit(f"Missing {token} after offset {pos}")
        pos = i + len(token)


if __name__ == "__main__":
    dialog, busy = map(Path, sys.argv[1:])
    ordered(trace(dialog), "REPLAY 3787ea click 120 229", "'Scene Started' to dd05d3",
            "'assignresponse' to 3ce312", "'Element Updated Calculated' to 3ce312",
            "'assignresponse' to 3cb2ca", "'Element Updated Calculated' to 3cb2ca",
            "'Scene Started' to e0678", "REPLAY e0678 click 54 326", "'userchose' to cde12")
    ordered(trace(busy), "REPLAY 3787ea click 120 267", "'Scene Started' to e04b3",
            "'Scene Started' to e540f", "'Scene Started' to e04b3", "'Scene Started' to 542ca",
            "'Scene Started' to e04b3", "'ekitOpen' to eebdf", "'ShowArtifact' to 7c8fe",
            "'ShowArtifact' to 3cdbd0", "'ekitClosed' to eebdf", "'Scene Started' to 378ed0")
    print("PASS release slot loads, calculated-field delivery, choice, MN08/MN15, kit and menu")

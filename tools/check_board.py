"""Verify both circuit orders against the Hall record and actual scene events."""
import argparse
from pathlib import Path
import re


def check(log, alternate=False):
    text = Path(log).read_text(errors="replace")
    start = text.index("'Scene Started' to 94c53 ")
    end = text.index("'Scene Started' to aaba9 'transfer'", start)
    clicks = re.findall(r"'Mouse Up' to [0-9a-f]+ 'button' with value \((\d+),(\d+)\)", text[start:end])
    goal = int("10101" "01110" "11111" "01110" "10101", 2)
    expected = 19 if alternate else 17
    if len(clicks) != expected:
        raise ValueError(f"Expected {expected} button releases before transfer, got {len(clicks)}")
    mask = 0
    for i, (x, y) in enumerate(clicks, 1):
        col, dx = divmod(int(x) - 170, 54)
        row, dy = divmod(int(y) - 88, 36)
        if dx or dy or not (0 <= col < 5 and 0 <= row < 5):
            raise ValueError("Unexpected button coordinates")
        mask ^= 1 << (5 * row + col)
        if alternate and i == 9 and mask != 0x1151151:
            raise ValueError("Alternate route did not test X")
        if (mask == goal) != (i == expected):
            raise ValueError(f"Unexpected solution state at click {i}")
    for event in ("'Scene Started' to 5474d 'SP18'", "SS->Sprocket.quest = done;circuitBoardHere=true' consumed",
                  "'Element Show' to b4783 'circuitBoard'", "'Scene Started' to d76a0 "):
        end = text.index(event, end) + len(event)
    print(log, len(clicks), "clicks, transfer, SP18, board visible")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log")
    parser.add_argument("--alternate", action="store_true")
    args = parser.parse_args()
    check(args.log, args.alternate)

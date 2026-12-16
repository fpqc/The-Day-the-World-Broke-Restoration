"""Check the Hall terminal search, clear, selection, close-up and second click."""
from pathlib import Path
import re
import sys
from check_release import ordered, trace


def terminal(folder):
    s = trace(folder)
    ordered(s, "'Play' to 121ea 'BDAllow.aif'", "'Scene Started' to 120c8", "'Scene Started' to 137ab")
    s = s.split("'Scene Started' to 137ab", 1)[1]
    for line in s.splitlines():
        if "Miniscript error" in line and "(126f1 " not in line and "(ddbe0a " not in line:
            raise SystemExit(line)
    return s


def check(retry, full):
    lookup = terminal(retry)
    first, clear, second = lookup.partition("'Mouse Up' to 10a06 'CLEAR'")
    if not clear:
        raise SystemExit("CLEAR was not clicked")
    for segment, key, start in [(first, "12720 'M'", 23), (second, "10b28 'A'", 1)]:
        ordered(segment, "'Mouse Up' to " + key, "'Mouse Up' to e4c2 'Enter'",
                "'wordnotinlist' to " + key)
        results = re.findall(r"'SetResultText' to [0-9a-f]+ 'result(\d)' with value (\d+)", segment)
        expected = [(str(i + 1), str(start + i)) for i in range(6)]
        if results != expected:
            raise SystemExit(f"Unexpected results for {key}: {results}")
    ordered(second, "'Mouse Up' to 12d6c 'result3'", "Image asset 13850 -> AMP.PICT")
    hit = "'Mouse Up' to 13850 'BLUE' with value (318,300)"
    ordered(terminal(full), "'Mouse Up' to bf6f 'O'", "'Mouse Up' to d973 'H'",
            "'Mouse Up' to 12720 'M'", "'Mouse Up' to e4c2 'Enter'",
            "Image asset 13850 -> OHM.PICT", "Record bounds 126 169 280 176",
            hit, "Image asset 13850 -> OHMcu.PICT", "Record bounds 0 0 544 408",
            hit, "Image asset 13850 -> OHM.PICT", "Record bounds 126 169 280 176")
    print("PASS M, Clear, A, AMP result, OHM card, zoom and return")


if __name__ == "__main__":
    check(*map(Path, sys.argv[1:]))

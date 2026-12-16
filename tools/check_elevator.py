"""Screen streamed traces for the forest-to-elevator crash and flash loop."""
from pathlib import Path
import sys

steps = ["'Scene Started' to dc71f7", "'Scene Started' to dc7708",
         "'Mouse Up' to 22030", "'Mouse Up' to ddf547", "'Scene Started' to 16612",
         "'Scene Started' to 13dcb", "'Mouse Up' to 11a3f", "'Scene Started' to 15923",
         "'Play' to 85129", "(202,0) 'Stop' to 85129", "consumed message (900,588)",
         "'Scene Started' to 10f04", "'Scene Started' to 15c24"]
pos = cycles = 0
with Path(sys.argv[1]).open(encoding="cp1252", errors="replace") as log:
    for line in log:
        if "dumped core" in line or "SIGSEGV" in line or "ERROR:" in line:
            raise SystemExit(line)
        if "Miniscript error" in line and "(ddbe0a " not in line:
            raise SystemExit(line)
        if "Modifier 1481e " in line and "consumed message (223,0)" in line:
            cycles += 1
            if cycles > 1000:
                raise SystemExit("Excess Hidden events in the elevator, see N15")
        if pos < len(steps) and steps[pos] in line:
            pos += 1
if pos < len(steps):
    raise SystemExit("Missing " + steps[pos])
print("PASS elevator descent, el10 Hidden responses", cycles)

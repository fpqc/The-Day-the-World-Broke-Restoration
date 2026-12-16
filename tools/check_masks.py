"""Verify both mask sizes through Manny’s fitting choice on natural slot five."""
from pathlib import Path
import sys
from check_photo import check
from check_release import ordered, trace


def mask(folder, tube, image, asset, price, y):
    check(folder)
    text = trace(folder)
    ordered(text, "REPLAY 8d0ab click 250 200", "'Scene Started' to dd38cf",
            "'Scene Started' to 35a225", "'Business Hotspot' with value",
            "'Antique Hotspot' with value", f"'{price} Hotspot' with value",
            "'Generate hotspot' with value", "'setfinalvalue' to",
            f"'Scene Started' to {tube}", f"Image asset {image} -> {asset}",
            f"REPLAY {tube} click 262 181", f"'Mouse Up' to {image} 'Mask'",
            "'Scene Started' to 12eb7e", "'At Last Cell' to 12ec01",
            "'Scene Started' to 542fb", f"REPLAY 542fb click 48 {y}", "'userchose' to cde12")
    branch = text.split(f"REPLAY 542fb click 48 {y}", 1)[1]
    if tube == "3c429":
        ordered(branch, "'Mouse Up' to 3ce312", "'Scene Started' to 133a31",
                "'Scene Started' to e36d", "'Scene Started' to 12fb9a")
    else:
        ordered(branch, "'Mouse Up' to 3cb2ca", "'Scene Started' to 12fb9a")
        if "'Scene Started' to 133a31" in branch:
            raise SystemExit("Declining the fitting triggered welding")
    ordered(branch, "'Scene Started' to 12fb9a", "'Scene Transition Ended' to dd38cf")
    print(f"PASS {asset} selected, fitting response y={y} and return to shop")


if __name__ == "__main__":
    large, small = map(Path, sys.argv[1:])
    mask(large, "3c429", "3993f", "EAnB0", "Expensive", 326)
    mask(small, "3507a", "39b88", "CAntB18", "Cheap", 358)

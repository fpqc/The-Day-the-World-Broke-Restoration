"""Native Windows regression runs, using a private copy of the supplied checkpoint saves."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
DURATIONS = {"logo": 32, "fade": 40, "slot-save": 50, "slot-restore": 57, "shop": 125, "natural-busy": 105, "linear": 55, "photo": 55,
             "cursors": 76, "fit-save": 189, "fit-load": 110, "hall": 157, "hall-bare": 157,
             "elevator": 172, "records": 175, "records-retry": 196, "ohm": 177, "ohm-exit": 256,
             "garden": 106, "glassworks": 141, "postcard": 120, "board": 55, "brain": 140, "brain-alt": 142,
             "return-board": 144, "garden-talk": 125, "ohm-free": 58,
             "diode": 112, "diode-wait": 127,
             "videophone": 205, "videophone-alt": 215, "four": 112, "oil": 60, "carb": 60,
             "ending": 275, "border-back": 75, "wear": 175, "wear-small": 175}


def run(player, fixture, target, saves=None, seconds=None, live=False, smooth=False):
    exe = player / "scummvm.exe"
    if live and (player / "sp.exe").is_file():
        exe = player / "sp.exe"
    game = player / "game"
    if not exe.is_file() or not (game / "TDTWB2.MPX").is_file():
        raise SystemExit("Run Install.ps1 in the Windows player folder first")
    target.mkdir(parents=True, exist_ok=False)
    slots = target / "saves"
    if saves:
        shutil.copytree(saves, slots)
    else:
        slots.mkdir()
    config = target / "probe.ini"
    shutil.copyfile(ROOT / "reference" / (fixture + ".ini"), config)
    if smooth:
        with config.open("a") as stream:
            stream.write("\nworldbroke_linear=true\n")
    if live:
        (target / "input.txt").write_text("0 0 m 0 0 .")
        with config.open("a") as stream:
            stream.write("\nmtropolis_live=input.txt\n")
    env = os.environ.copy()
    env.update(PATH=os.pathsep.join([os.environ["SystemRoot"] + r"\System32", os.environ["SystemRoot"]]),
               SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy",
               SDL_VIDEO_DRIVER="dummy", SDL_AUDIO_DRIVER="dummy")
    args = [exe, "--no-console", "--no-fullscreen", "--gfx-mode=surfacesdl", "-d5" if live or fixture == "fade" else "-d4",
            "--config=" + str(config), "--logfile=" + str(target / "log"),
            "--screenshotpath=" + str(target), "--savepath=" + str(slots),
            "--path=" + str(game), "mtropolis:worldbroke"]
    si = subprocess.STARTUPINFO()
    si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    si.wShowWindow = subprocess.SW_HIDE
    with (target / "output.txt").open("wb") as output:
        try:
            subprocess.run(args, cwd=target, env=env, stdout=output, stderr=subprocess.STDOUT,
                           startupinfo=si, timeout=seconds or DURATIONS[fixture], check=True)
        except subprocess.TimeoutExpired:
            pass  # A game session stays open. The event and capture checks determine success.
    log = target / "log"
    if not log.exists() or not log.stat().st_size:
        raise SystemExit("No engine log. Inspect " + str(target / "output.txt"))
    if not list(target.glob("*.png")):
        raise SystemExit("No captures. Inspect " + str(log))
    if not seconds and fixture.startswith("slot-"):
        subprocess.run([sys.executable, ROOT / "tools/check_ui.py", fixture, log], check=True)
    print("Captured", fixture, "in", target)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("player", type=Path)
    parser.add_argument("fixture", choices=DURATIONS)
    parser.add_argument("target", type=Path)
    parser.add_argument("--saves", type=Path)
    parser.add_argument("--seconds", type=int)
    parser.add_argument("--live", action="store_true", help="accept scene-checked input in the private test folder")
    parser.add_argument("--smooth", action="store_true", help="use linear-light crossfades")
    opts = parser.parse_args()
    if opts.fixture not in ("slot-save", "elevator", "fade", "logo") and opts.saves is None:
        parser.error("This fixture requires --saves")
    run(opts.player.resolve(), opts.fixture, opts.target.resolve(), opts.saves, opts.seconds, opts.live, opts.smooth)

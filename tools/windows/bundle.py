"""Make local Windows bundles from a verified player ZIP and five installed files."""
from hashlib import sha256
import argparse
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[2]
RELEASE = ROOT / "work/releases/win64"
DATA = ROOT / "work/player/tdtwb-win64/game"
PREFIX = "tdtwb-win64/"
FILES = {
    "RESOURCE/CURSORS.C95": "78a228958cd9551d138d18cc1ea7d9df684d1c5d568f733759d92ef4548af0a2",
    "RESOURCE/TDTWB.C95": "c2b00e3262ec538371919f6ca1b3bf28074c7d57b31dcb0f7333b78f02ec8f79",

    "TDTWB.EXE": "c5d694b8f1f187db256235623d522fecdf37ba669de519c3585f96f4afea7f91",
    "TDTWB1.MPL": "f68ac3bd4662f5ef98f014224e95523d06a1077a578be38b4a6d9812b106b2bd",
    "TDTWB2.MPX": json.loads((ROOT / "patches/mn15.json").read_bytes())["sha256"][0],
}
INTRO = """# The Day the World Broke | Windows x64 preview with game data

Extract the entire ZIP into a new writable folder. Open tdtwb-win64 and
double-click Play.cmd. No installation step is required. Keep the game
folder together with the player. TDTWB.EXE is included for detection.
Launch Play.cmd to use the restored ScummVM runtime.

This preview uses the original English Windows data. The player handles
the Manny MN15 exit in memory. One continuous route reached the credits on the preceding build. The game data is separate
from the ScummVM license. The launcher creates an empty saves folder on
first use. Back up that folder before upgrading.

"""


def digest(stream):
    h = sha256()
    for block in iter(lambda: stream.read(4 << 20), b""):
        h.update(block)
    return h.hexdigest()


def archive_hash(path):
    with path.open("rb") as src:
        return digest(src)


def manifest(entries):
    return "".join(f"{value} *./{name}\n" for name, value in sorted(entries.items()))


def build(dest):
    base = RELEASE / "tdtwb-win64.zip"
    if f"{archive_hash(base)} *{base.name}" not in (RELEASE / "SHA256SUMS").read_text().splitlines():
        raise SystemExit("Unexpected player archive")
    dest.mkdir(parents=True, exist_ok=False)
    full = dest / "tdtwb-win64-with-game.zip"
    assets = dest / "tdtwb-game-data.zip"
    game = {"game/" + name: value for name, value in FILES.items()}
    player = {}
    with ZipFile(base) as old, ZipFile(full, "x", ZIP_DEFLATED, compresslevel=1) as bundle, \
            ZipFile(assets, "x", ZIP_DEFLATED, compresslevel=1) as pack:
        for item in old.infolist():
            if item.is_dir():
                continue
            name = item.filename.removeprefix(PREFIX)
            if not item.filename.startswith(PREFIX) or name.startswith(("game/", "saves/")):
                raise ValueError(item.filename)
            if name in ("SHA256SUMS", "Install.ps1"):
                continue
            data = old.read(item)
            if name == "WINDOWS.md":
                text = data.decode("utf-8")
                data = (INTRO + "## Playing and upgrading" + text.split("## Playing and upgrading", 1)[1]
                        .split("## Build and package", 1)[0]).replace(
                            "run its installer using the previous game folder (or the original TDTWB directory for a three-file preview) and copy",
                            "copy").encode("utf-8")
            if name == "Play.cmd":
                data = data.replace(b"Run Install.ps1 first. See WINDOWS.md for instructions.",
                                    b"Extract the entire game ZIP before playing.")
            player[name] = sha256(data).hexdigest()
            bundle.writestr(PREFIX + name, data)
        for name, expected in FILES.items():
            h = sha256()
            with (DATA / name).open("rb") as src, bundle.open(PREFIX + "game/" + name, "w") as a, \
                    pack.open("game/" + name, "w") as b:
                for block in iter(lambda: src.read(4 << 20), b""):
                    h.update(block)
                    a.write(block)
                    b.write(block)
            if h.hexdigest() != expected:
                raise ValueError("Unexpected game data: " + name)
            print("Verified", name, flush=True)
        bundle.writestr(PREFIX + "SHA256SUMS", manifest(player | game))
        pack.writestr("GAME-SHA256SUMS", manifest(game))
        pack.writestr("GAME-README.txt", "Extract beside Play.cmd in a fresh Windows player folder.\r\n"
                      "The player handles MN15 in memory. Never overwrite original data.\r\n")
    for path, prefix, contents in [(full, PREFIX, player | game), (assets, "", game)]:
        with ZipFile(path) as z:
            for name, expected in contents.items():
                with z.open(prefix + name) as stream:
                    if digest(stream) != expected:
                        raise ValueError(name)
            print("Verified", path, path.stat().st_size, flush=True)
    (dest / "SHA256SUMS").write_text("".join(f"{archive_hash(p)} *{p.name}\n" for p in [full, assets]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, nargs="?", default=ROOT / "work/releases/local")
    parser.add_argument("--release", type=Path, default=RELEASE)
    args = parser.parse_args()
    RELEASE = args.release
    build(args.destination)

# The Day the World Broke - Restoration

<p align="center">
  <img src="reference/images/cover.png" width="37%" alt="The Day the World Broke cover art">
  <img src="reference/images/camera-lizard.png" width="59%" alt="The green camera lizard talking to the player beneath a ring of lights">
</p>

Unofficial restoration of the English Windows adventure from 1997. The player is a modified ScummVM mTropolis build. This is an independent project. Please report problems here, including the last room, action and version. Do not attach game files or private saves to public issues.

[Download a release](https://github.com/fpqc/The-Day-the-World-Broke-Restoration/releases/latest)

**Source validation on original data.** At [1c08c8c](https://github.com/fpqc/The-Day-the-World-Broke-Restoration/commit/1c08c8c), the [synchronized 3x test](https://github.com/fpqc/uncle-albert-mtropolis/blob/main/notes/quirks.md#synchronized-3x-replay-on-original-media) passed all 1,024 recorded actions from New Game through normal shutdown in 29 minutes 18 seconds without retries. The route skips MN15. A separate normal-speed kit test passed that branch on the same original file hashes. The speed changes were private test instrumentation. The results below describe the older packaged build.

**Windows preview 0.2.0 is in validation.** The Windows engine now shares the [Uncle Albert](https://github.com/fpqc/uncle-albert-mtropolis) work on object references, cloning, animation, editable labels, collisions and Bitmap. Detection remains specific to this restoration. The normal-speed packaged executable passed the shop and busy-room event and pixel tests with the corrected Manny data. A separate [accelerated development replay](https://github.com/fpqc/uncle-albert-mtropolis/blob/main/notes/dev-diary.md#the-merged-replay-reaches-the-ending) reached the ending and normal shutdown in 30 minutes 29 seconds. It passed tools/check_full.py with 1,024 recorded actions and one extra elevator click. That assisted build predates the save-field background correction. Full-route verification of the exact packaged executable remains open. No speed change is enabled in the release.

Use the [previous release](https://github.com/fpqc/The-Day-the-World-Broke-Restoration/releases/tag/v0.1.0) for the unchanged data archive and the Linux players. The Linux packages still use the previous engine.

Download **one compatible player** and **tdtwb-game-data.zip**. Extract the data archive only once per installation. It includes the Manny correction. Keep the five files inside the game folder together. Do not run the original TDTWB.EXE. The executable is used for game identification. Back up saves before upgrades. Stock ScummVM does not contain these restoration changes.

## Windows x64

Extract tdtwb-win64.zip into a writable directory. Extract tdtwb-game-data.zip into the resulting tdtwb-win64 folder. Check that game/TDTWB2.MPX is directly under that folder. Open **Play.cmd** for the original patterned dissolve or **Play-Smooth.cmd** for linear-light crossfades. Both use the same saves folder. No external runtime or WSL is needed. If using original media instead, see [Windows installation and build instructions](WINDOWS.md).

## Linux x86-64

### Flatpak

Install Flatpak and enable Flathub for the Freedesktop 25.08 runtime. Run the following from the downloads folder. Extract into a fresh directory. The launcher uses only the app's own data area.

```sh
flatpak install --user ./tdtwb-x86_64.flatpak
mkdir -p ~/.var/app/io.github.fpqc.WorldBroke/data/worldbroke
unzip tdtwb-game-data.zip -d ~/.var/app/io.github.fpqc.WorldBroke/data/worldbroke
flatpak run io.github.fpqc.WorldBroke check
flatpak run io.github.fpqc.WorldBroke
```

Append `smooth` to the last command for the alternative transition. Saves live under the same worldbroke directory in saves.

### Native tarball

This native build targets recent Arch Linux x86-64 systems with glibc 2.43 or later, SDL2, libpng, libjpeg.so.8, zlib, FreeType, FriBidi, Ogg and the C++ runtime. Use Flatpak if a required shared library is missing.

```sh
tar xzf tdtwb-linux-x86_64.tar.gz
unzip tdtwb-game-data.zip -d tdtwb-linux
cd tdtwb-linux
./worldbroke check
./worldbroke
```

Use `./worldbroke smooth` for smooth transitions. Saves are in `$XDG_DATA_HOME/worldbroke/saves`, normally ~/.local/share/worldbroke/saves.

## Status

The native Linux tarball passed a headless launch on Arch. Both Flatpak modes started from the imported bundle under the Freedesktop runtime. A normal desktop installation has not been verified because the build host lacked a system D-Bus.

A continuous Windows playthrough reached the credits on the previous build. This release adds optional smooth dissolves, fixes reversed black and white in the HMI movie, restores indexed image fades and fixes cursor scripts. Focused Windows regressions cover those changes. A full repeat on this revision, all possible puzzle orders, hardware audio and visual parity remain unverified. When replacing a save, give it a different nonempty name.

## Engine integration

The source branch now includes the Voyage synchronization, per-game HackSuites, element insertion and clone drawing order, and Rotator dimension access. See the [shared engine review and regression notes](https://github.com/fpqc/uncle-albert-mtropolis/blob/main/notes/quirks.md). These changes postdate the packaged release. Build from source for original game data. The Windows installer copies the files unchanged, and the World Broke suite handles the MN15 exit in memory. Previously packaged builds used an experimental modified copy.

Apply the patches in tools/build.sh order. The [compatibility patch](patches/albert-engine.patch) reconciles the two projects on the same ScummVM pin. Asset assignment and nested preload use one write proxy. Calculated text keeps its template, copy ink fills the field background, and the slide calculation uses a wide intermediate. The Album repository applies the complementary changes in its own build order. Do not stack both patch directories. The test-only kit patch accounts for hover replay commands and stays outside release builds.

## Source and attribution

ScummVM source revision `2bbefad4a420d18cb50a67e18749df05638f1c9e` is from [ScummVM](https://github.com/scummvm/scummvm). The release source archive contains that tree as work/source.tar. Extract the archive and use its work/source.tar in this checkout. The patches and restoration build scripts here are distributed under the GNU GPL version 3. See COPYING and the original AUTHORS, COPYRIGHT and LICENSES in the packages. Game data and original runtime components remain separate and are not licensed under the GPL.

Build a native Linux release with the dependencies above and a C++ toolchain, git, make and pkg-config.

```sh
BUILD_MODE=release JOBS=5 bash tools/build.sh "$HOME/tdtwb-build"
bash tools/linux/package-native.sh "$HOME/tdtwb-build" dist
```

For Flatpak, install the Freedesktop 25.08 Platform and SDK, then run these commands from the source root using a new directory.

```sh
bash tools/linux/build-flatpak.sh "$HOME/tdtwb-sdk-build"
bash tools/linux/package-flatpak.sh "$HOME/tdtwb-sdk-build" dist
```

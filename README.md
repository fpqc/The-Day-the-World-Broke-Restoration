# The Day the World Broke - Restoration

<p align="center">
  <img src="reference/images/cover.png" width="37%" alt="The Day the World Broke cover art">
  <img src="reference/images/camera-lizard.png" width="59%" alt="The green camera lizard talking to the player beneath a ring of lights">
</p>

Unofficial restoration of the English Windows adventure from 1997. The player is a modified ScummVM mTropolis build. This is an independent project. Please report problems here, including the last room, action and version. Do not attach game files or private saves to public issues.

[Download a release](https://github.com/fpqc/The-Day-the-World-Broke-Restoration/releases/latest)

**Windows x64 preview 0.3.0** uses [shared mTropolis build 955](https://github.com/fpqc/uncle-albert-mtropolis/tree/6def039280d55a45e9e6b9c2c03cdf0061f4b178). The Windows installer copies original game files unchanged. Manny's MN15 exit is handled in memory. If you already have a working game folder from the earlier preview, keep it. Back up your saves before upgrading.

Download **tdtwb-win64.zip** and extract it to a fresh writable folder. To use your own English Windows media, follow the [installation instructions](WINDOWS.md). For the existing data archive and the earlier Linux builds see [v0.1.0](https://github.com/fpqc/The-Day-the-World-Broke-Restoration/releases/tag/v0.1.0). The Windows update contains the player, corresponding source kit and checksums. Game data remains separate.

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

The stripped 0.3.0 Windows executable passed normal-speed checks on original media for slot save and restore, shop dialogue, Manny's MN15 exit, kit contents, menu contrast, six cursor cases, mask scripts, logo playback and both photo renderers. These are automated runs with isolated saves and dummy SDL drivers.

The [earlier full replay](https://github.com/fpqc/uncle-albert-mtropolis/blob/6def039280d55a45e9e6b9c2c03cdf0061f4b178/notes/quirks.md#synchronized-3x-replay-on-original-media) reached the credits using 1,024 recorded actions on original media. That accelerated test used an earlier engine. The 0.3.0 preview runs at normal speed. A full playthrough of this exact binary, all puzzle orders and hardware audio remain unverified. When replacing a save, give it a different nonempty name.

## Engine integration

The [ordered engine patches](patches/series) are shared with the [eight-game compatibility project](https://github.com/fpqc/uncle-albert-mtropolis/blob/6def039280d55a45e9e6b9c2c03cdf0061f4b178/notes/implementation-api.md). Changes include message ordering, clone and variable lifetimes, single-frame animation, drawing and sound shutdown. In the [IronWorks comparison](https://github.com/fpqc/uncle-albert-mtropolis/blob/6def039280d55a45e9e6b9c2c03cdf0061f4b178/notes/scene-sound.md), the engine stopped issuing four redundant sound notifications during scene changes.

Use [tools/build.sh](tools/build.sh) once against the pinned source. It applies only the World Broke detector override, then the ten engine patches, then separate replay and capture controls. The [game quirks](patches/engine/07-game-quirks.patch) include the original-data Manny handling. Test-only state injection stays out of the release. Do not stack older restoration patches on this series.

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

#!/bin/bash
# From the project root with the Freedesktop SDK and Platform installed.
set -euo pipefail
id=io.github.fpqc.WorldBroke
dest=${1:?new absolute build directory}
test ! -e "$dest"
mkdir -p "$dest/src/work"
cp work/source.tar "$dest/src/work/"
mkdir "$dest/src/patches" "$dest/src/tools"
cp -r patches/engine patches/series patches/*.patch "$dest/src/patches/"
cp tools/build.sh "$dest/src/tools/"
flatpak build-init "$dest/app" "$id" org.freedesktop.Sdk org.freedesktop.Platform 25.08
flatpak build --bind-mount="/run/source=$dest/src" --build-dir=/run/source \
  --env=BUILD_MODE=release --env=JOBS="${JOBS:-5}" "$dest/app" bash tools/build.sh /run/source/engine

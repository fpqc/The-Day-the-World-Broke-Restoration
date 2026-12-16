#!/bin/bash
set -euo pipefail
engine=${1:?absolute engine build directory}
out=${2:?output directory}
tmp=$(mktemp -d)
root=$tmp/tdtwb-linux
mkdir -p "$root" "$out"
cp -r "$engine"/{LICENSES,COPYRIGHT,COPYING,AUTHORS,scummvm} "$root/"
strip "$root/scummvm"
install -m755 tools/linux/worldbroke "$root/worldbroke"
cp README.md "$root/"
tar czf "$out/tdtwb-linux-x86_64.tar.gz" -C "$tmp" tdtwb-linux

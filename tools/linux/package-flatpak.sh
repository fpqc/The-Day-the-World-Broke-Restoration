#!/bin/bash
set -euo pipefail
dest=${1:?absolute Flatpak build directory}
out=${2:?output directory}
id=io.github.fpqc.WorldBroke
app=$dest/app
mkdir -p "$app/files/bin" "$app/files/share/applications" "$app/files/share/licenses/$id" "$out"
install -m755 "$dest/src/engine/scummvm" "$app/files/bin/scummvm"
strip "$app/files/bin/scummvm"
install -m755 tools/linux/worldbroke "$app/files/bin/worldbroke"
cp -r "$dest/src/engine"/{LICENSES,COPYRIGHT,COPYING,AUTHORS} "$app/files/share/licenses/$id/"
cat > "$app/files/share/applications/$id.desktop" <<'EOF'
[Desktop Entry]
Type=Application
Name=The Day the World Broke
Exec=worldbroke
Categories=Game;AdventureGame;
Actions=Smooth;

[Desktop Action Smooth]
Name=Play with smooth crossfades
Exec=worldbroke smooth
EOF
flatpak build-finish --command=worldbroke --socket=wayland --socket=fallback-x11 --share=ipc --socket=pulseaudio "$app"
flatpak build-export "$dest/repo" "$app" stable
flatpak build-bundle --runtime-repo=https://dl.flathub.org/repo/flathub.flatpakrepo "$dest/repo" "$out/tdtwb-x86_64.flatpak" "$id" stable

#!/bin/bash
# Run in MSYS2 UCRT64 from the project or unpacked source-kit root.
set -euo pipefail
[[ $MSYSTEM == UCRT64 ]]
build=${1:?release build directory}
label=${2:?fresh package label}
[[ $label =~ ^[a-zA-Z0-9_-]+$ ]]
build=$(cd "$build" && pwd)
test -s "$build/scummvm.exe"
grep -q -- '-DRELEASE_BUILD' "$build/config.mk"
grep -q -- '-DWIN32' "$build/config.mk"
grep -q -- '-O2' "$build/config.mk"
test "$(git get-tar-commit-id < work/source.tar)" = 2bbefad4a420d18cb50a67e18749df05638f1c9e
root=$PWD
dest="${RELEASE_ROOT:-$root/work/releases}/$label"
mkdir -p "$root/work/releases"
mkdir -p "$dest"
[[ -z $(ls -A "$dest") ]] || { echo "Choose an empty output folder" >&2; exit 1; }
name="tdtwb-$label"
tmp=$(mktemp -d)
player="$tmp/$name"
src="$tmp/$name-source"
mkdir -p "$player/licenses-runtime" "$src/tools/windows" "$src/patches" "$src/reference"
strip -o "$player/scummvm.exe" "$build/scummvm.exe"
# Optionally distribute the exact tested strip. Only PE timestamp and
# checksum may differ from a fresh strip of this build.
if [[ -n ${TESTED_EXE:-} ]]; then
    normalize_pe() {
        local pe
        pe=$(od -An -tu4 -j60 -N4 "$1")
        cp "$1" "$2"
        for offset in "$((pe+8))" "$((pe+88))"; do
            dd if=/dev/zero of="$2" bs=1 count=4 seek="$offset" conv=notrunc status=none
        done
    }
    normalize_pe "$player/scummvm.exe" "$tmp/fresh"
    normalize_pe "$TESTED_EXE" "$tmp/tested"
    cmp "$tmp/fresh" "$tmp/tested"
    cp "$TESTED_EXE" "$player/scummvm.exe"
fi
cp -r "$build"/{LICENSES,AUTHORS,COPYRIGHT,COPYING} "$player/"
cp tools/windows/{Install.ps1,Play.cmd,Play-Smooth.cmd} patches/mn15.json WINDOWS.md "$player/"
# SDL2-compat loads SDL3 dynamically. Include the latter even if import inspection misses it.
cp /ucrt64/bin/{SDL2,SDL3,libiconv-2,libpng16-16,zlib1,libz-1,libwinpthread-1}.dll "$player/"
cp -r /ucrt64/share/licenses/{sdl2-compat,SDL3,libiconv,libpng,zlib,libgcc,libstdc++,libwinpthread} "$player/licenses-runtime/"
for dir in "$player"/licenses-runtime/*; do
    [[ -n $(find "$dir" -type f -print -quit) ]] || { echo "Missing runtime license in $dir" >&2; exit 1; }
done
for file in "$player"/*.exe "$player"/*.dll; do
    objdump -p "$file" | sed -n 's/^.*DLL Name: //p' > "$tmp/imports"
    while read -r dep; do
        case "$dep" in
            msys-*.dll|cygwin*.dll) echo "Unexpected shell dependency $dep" >&2; exit 1 ;;
        esac
        if [[ -f /ucrt64/bin/$dep && ! -f "$player/$dep" ]]; then
            echo "Missing runtime $dep" >&2
            exit 1
        fi
    done < "$tmp/imports"
done
cp -r "$player"/{LICENSES,COPYING,COPYRIGHT,AUTHORS,WINDOWS.md} "$src/"
cp tools/{build.sh,extract.ps1,check_diode.py,check_valves.py,check_fade.py,check_light.py,check_full.py,valve_state.py,check_board.py,check_sprocket.py,check_sp09.py,check_pod.py,check_release.py,check_elevator.py,ride_timing.py,check_fitted.py,check_plaza.py,check_records.py,check_photo.py,check_cursors.py,check_masks.py,check_ui.py,check_text_pixels.py} "$src/tools/"
cp tools/windows/*.{py,sh,ps1,cmd} "$src/tools/windows/"
cp reference/{logo,linear,fade,fit-save,fit-load,hall,hall-bare,records,records-retry,ohm,ohm-exit,garden,glassworks,brain,brain-alt,return-board,garden-talk,ohm-free,diode,diode-wait,videophone,videophone-alt,ending,border-back,oil,carb,four,board,postcard,elevator,natural-busy,cursors,photo,wear,wear-small,shop,slot-save,slot-restore}.ini "$src/reference/"
cp reference/full.json "$src/reference/"
cp reference/{valves,last-valve,waterfall}.actions "$src/reference/"
cp patches/{worldbroke-dev,replay,capture,keys,live,cursor-probe,trace,bool-trace,kit-test,iron-test,shop-test}.patch patches/{series,mn15.json} "$src/patches/"
cp -r patches/engine "$src/patches/"
pacman -Q | grep '^mingw-w64-ucrt-x86_64-' > "$src/toolchain.txt"
(
    cd "$player"
    find . -type f ! -name SHA256SUMS -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS
    cd "$tmp"
    bsdtar --format=zip -cf "$dest/$name.zip" "$name"
)
tar -czf "$dest/$name-source.tar.gz" --transform="s|^work/source.tar$|$name-source/work/source.tar|" -C "$tmp" "$name-source" -C "$root" work/source.tar
cd "$dest"
sha256sum "$name.zip" "$name-source.tar.gz" > SHA256SUMS
sha256sum -c SHA256SUMS

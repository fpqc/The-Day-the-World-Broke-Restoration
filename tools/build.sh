#!/bin/bash
# Run at the project root in MSYS2 UCRT64 or Linux. Use a fresh destination.
set -eu
root=$PWD
dest=${1:-$HOME/tdtwb-dev}
mode=${BUILD_MODE:-debug}
case "$mode" in
    debug) flags=(--enable-debug --disable-optimizations) ;;
    release)
        [[ ${KIT_TEST:-0} == 0 ]] || { echo "KIT_TEST requires debug" >&2; exit 2; }
        flags=(--enable-release --disable-debug --disable-cloud --disable-libcurl --disable-discord --disable-sndio --disable-alsa --disable-vorbis --disable-flac) ;;
    *) echo "Unknown BUILD_MODE" >&2; exit 2 ;;
esac
if [[ ${MSYSTEM:-} == UCRT64 ]]; then
    flags+=(--disable-windows-console --disable-nasm --with-sdl-prefix=/ucrt64)
fi
mkdir "$dest"
cd "$dest"
tar xf "$root/work/source.tar"
# Keep the detector and optional World Broke playback controls separate.
export GIT_CEILING_DIRECTORIES="$(dirname "$PWD")"
if [[ ${MSYSTEM:-} == UCRT64 ]]; then
    export GIT_CEILING_DIRECTORIES="$(cygpath -w "$GIT_CEILING_DIRECTORIES")"
fi
apply_patch_file() {
    git apply --whitespace=error - < "$root/patches/$1.patch"
}
apply_patch_file worldbroke-dev
while IFS= read -r entry; do
    [[ $entry =~ ^engine/[0-9][0-9]-[a-z-]+\.patch$ ]] || exit 1
    apply_patch_file "${entry%.patch}"
done < "$root/patches/series"
for patch in replay capture keys live cursor-probe; do
    apply_patch_file "$patch"
done
if [[ $mode == debug ]]; then
    apply_patch_file trace
    apply_patch_file bool-trace
fi
if [[ ${KIT_TEST:-0} == 1 ]]; then
    git apply "$root/patches/kit-test.patch"
    git apply "$root/patches/iron-test.patch"
    git apply "$root/patches/shop-test.patch"
fi
bash configure --disable-all-engines --enable-engine=mtropolis --disable-detection-full "${flags[@]}"
make -j"${JOBS:-7}"

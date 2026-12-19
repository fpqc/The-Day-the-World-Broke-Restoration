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
for patch in worldbroke-dev trace vector movie-range movie-stop replay shared slots hotload autoplay behavior cues layers capture hit motion edit keys indirect drag indexed-key list-edit auto-shared visibility mtoon-name hidden live movie-palette objref-copy worldbroke-timer worldbroke-door image-name asset-read duplicate-key calculated-fields text-copy worldbroke-dissolve worldbroke-mask cursor-probe worldbroke-records indexed-copy worldbroke-board sound-start worldbroke-vp movie-asset worldbroke-ambient worldbroke-border fade indexed-fade cursor-element worldbroke-cursor worldbroke-logo indexed-alpha worldbroke-linear albert-engine notebook-sync zzzz-game-quirks zzzzz-clone-layers zzzzz-rotator-dimensions zzzzzz-element-objectid zzzzzzz-path-loop zzzzzzzz-alias-destination bool-trace; do
    if [[ $mode == release && ( $patch == trace || $patch == bool-trace ) ]]; then continue; fi
    git apply - < "$root/patches/$patch.patch"
done
if [[ ${KIT_TEST:-0} == 1 ]]; then
    git apply "$root/patches/kit-test.patch"
    git apply "$root/patches/iron-test.patch"
    git apply "$root/patches/shop-test.patch"
fi
bash configure --disable-all-engines --enable-engine=mtropolis --disable-detection-full "${flags[@]}"
make -j"${JOBS:-7}"

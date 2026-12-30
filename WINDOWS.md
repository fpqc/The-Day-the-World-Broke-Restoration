# The Day the World Broke ÃƒÂ¢Ã¢â€šÂ¬Ã‚Â¢ Windows x64 preview

**Double-click Play.cmd** in the installed player folder. This is a portable, unofficial ScummVM build for 64-bit Windows 10/11. It includes its application DLLs. WSL, PCem, Python and MSYS2 are unnecessary to play. Use a writable folder outside Program Files. Keep the launcher, executable and DLLs together.

When overwriting a save, enter a **different, nonempty name** and press Enter. Retyping the same name cancels the save. At the magnetic border, leaving the code panel now restores the bottom controls. After the door opens, click the two people to start the last conversation. The game closes itself after the credits.

## Install from the ZIP

1. Extract tdtwb-win64.zip using Explorer's Extract All. Open the resulting tdtwb-win64 folder.
2. Open PowerShell there. Replace the example source path below with the directory containing your English Windows TDTWB.EXE, TDTWB1.MPL, TDTWB2.MPX and the RESOURCE folder containing CURSORS.C95 and TDTWB.C95. Supply the directory, not a PCem image.
3. Run the following command once. Then launch Play.cmd.

```powershell
.\Install.ps1 -Source "D:\Games\TDTWB"
```

Windows PowerShell 5.1 or PowerShell 7 works for installation. If Windows marks a downloaded script as blocked, review its contents and verify the ZIP against SHA256SUMS before using the file's Properties dialog to unblock it. Leave your system execution policy unchanged.

In Windows preview 0.3.0, Install.ps1 verifies the five files and copies them byte for byte. The engine handles the Manny MN15 exit in memory. The installer also accepts the previous experimental MPX hash without rewriting it. Use original media for regression tests. Allow about 700 MB for this copy. If installation fails, the source remains untouched. An incomplete install-* folder can be discarded after checking the error. Rerunning the installer with the original source also adds missing cursor files to a previous three-file game folder. Existing saves are preserved.

For the Zomb's Lair layout, the project checkout or source kit provides tools\extract.ps1. Place the original The Day The World Broke folder alongside tools, close PCem, and run .\tools\extract.ps1 from PowerShell with 7-Zip installed at C:\Program Files\7-Zip. This first copies the original installation to work\reference and extracts the required files to work\TDTWB. Allow room for the entire installation and extracted files.

## Playing and upgrading

The game starts in a window using the SDL surface renderer. Click to interact and move to the bottom edge to raise the control bar. Wait for the bar before pressing the gear. The kit is awarded by the engineers. In the game's Save screen choose an empty slot, type a short name and press Enter. Use the game's Load screen to restore. Quit the game before copying the whole saves folder, including the names file. Keep backups before trying a new version. An existing save with the kit already disabled may still need an earlier checkpoint.

The player keeps game, saves, player.ini and player.log beside Play.cmd. It does not import PCem or development saves. To upgrade, extract a new copy separately, run its installer using the previous game folder (or the original TDTWB directory for a three-file preview) and copy the contents of the old saves folder into the new empty saves folder. To uninstall, back up saves and remove the standalone player folder. The original installation remains independent.

Launch **Play-Smooth.cmd** for optional linear-light crossfades. **Play.cmd** keeps the original pattern. Both use the same saves and separate settings files (smooth.ini and player.ini). Close the game before switching. The smooth mode requires a 16-bit or 32-bit RGB output surface and falls back to the original on unsupported systems. Only pattern dissolves are replaced.

The common eight-step pattern dissolve now targets 450 ms based on the retirement photo in Part 2. Other transition presets retain their previous timing. The mask machine reveals both sizes after the generated image loads. Click the mask to start Manny's fitting conversation. The Hall of Records now shares search terms and result rows between the terminal keys. Record close-ups use the image dimensions for both drawing and clicking.

This preview is experimental. The native route through the four valves and border reached the credits in one continuous new game using scene-checked mouse input and no saves. Other routes, hardware audio and full visual parity remain unverified. Fades now pass through black. Some idle animations remain incomplete. If something stalls, keep the last save and player.log and record the room and last actions.

## Build and package on Windows

Only developers need this section. Use the supplied source kit, which contains work/source.tar from ScummVM revision 2bbefad4a420d18cb50a67e18749df05638f1c9e, plus patches and build scripts. Use an MSYS2 **UCRT64** terminal with a short, space-free toolchain path. The build uses MinGW-w64 GCC and Windows libraries. Run from the extracted source-kit root. If using Git for Windows instead of MSYS2 Git, add its cmd directory to PATH in that shell and omit git from the package command.

```bash
pacman -S --needed git make diffutils tar libarchive gzip mingw-w64-ucrt-x86_64-gcc mingw-w64-ucrt-x86_64-SDL2 mingw-w64-ucrt-x86_64-libpng mingw-w64-ucrt-x86_64-pkgconf
BUILD_MODE=release JOBS=6 bash tools/build.sh /tmp/tdtwb-release
bash tools/windows/package.sh /tmp/tdtwb-release win64
cd work/releases/win64
sha256sum -c SHA256SUMS
```

The source kit includes the ordered shared engine series under patches/engine, the World Broke detector override and separate input and capture controls. Keep the patches/series file with the engine directory. Use a new build directory and label on each rebuild. Reduce JOBS on memory-constrained machines. A git version probe may report that the archived tree is outside a repository. Check the final link and command exit code. The release profile enables optimization and only mTropolis, excludes state injection and bulk diagnostic patches, and includes optional scene-checked pointer and key replay and captures. The default Play.cmd never enables test input. Package contents include runtime licenses. The source kit records installed UCRT64 package versions.

## What changed in 0.3.0

This build uses the ten patches from [shared revision 6def039](https://github.com/fpqc/uncle-albert-mtropolis/tree/6def039280d55a45e9e6b9c2c03cdf0061f4b178). In the shop, idle choices use blue and hover uses cyan. The control bar check follows the up command and motion start and end events before the gear click. The [original pattern clock and indexed colors](https://github.com/fpqc/uncle-albert-mtropolis/blob/6def039280d55a45e9e6b9c2c03cdf0061f4b178/notes/keyboard-dispatch.md#the-retirement-photo) replace earlier estimates. Both photo modes must complete once and trigger MN10S01. The logo check follows indexed palette mapping through the final cel. These tests cover event delivery and sampled pixels. Hardware audio and a continuous playthrough of this binary remain open.

## Optional regression tests

Use Python 3 on Windows for these automated checks. From the source root, set $player to your installed Windows player folder. Test output folders must be new. The probes use dummy SDL drivers with a restricted executable search path. Only the test process is stopped at the capture deadline.

```powershell
$player = '.\work\player\tdtwb-win64'
python tools/windows/probe.py $player slot-save work/win-save
python tools/windows/probe.py $player slot-restore work/win-restore --saves work/win-save/saves
```

The following checks also require personal checkpoints from ordinary gameplay with the shop entrance in slot four and Manny's empty counter in slot five. The source kit contains no saves. In this checkout they came from work/shoplater/saves. The pixel comparison additionally needs Pillow and the same default 544 by 408 captures.

```powershell
python tools/windows/probe.py $player cursors work/win-cursors --saves work/shoplater/saves
python tools/check_cursors.py work/win-cursors
python tools/windows/probe.py $player photo work/win-photo --saves work/shoplater/saves
python tools/check_photo.py work/win-photo
python tools/windows/probe.py $player wear work/win-large --saves work/shoplater/saves
python tools/windows/probe.py $player wear-small work/win-small --saves work/shoplater/saves
python tools/check_masks.py work/win-large work/win-small
python tools/windows/probe.py $player shop work/win-dialog --saves work/shoplater/saves
python tools/windows/probe.py $player natural-busy work/win-busy --saves work/shoplater/saves
python tools/check_release.py work/win-dialog work/win-busy
python tools/check_text_pixels.py work/win-dialog work/win-busy
```

### Fitting, Hall of Records and first elevator

Use a fresh run directory per command. Each Windows test uses private copies of the specified saves. The fitting starts from the natural busy checkpoint. The top right slot is number seven. The bare control restores slot five from the same copy. These private saves and reference videos are excluded from the source kit.

```powershell
python tools/windows/probe.py $player fit-save work/fit-save --saves work/shoplater/saves
foreach ($run in 'fit-load','hall','hall-bare','records-retry','ohm') {
    python tools/windows/probe.py $player $run work/$run --saves work/fit-save/saves
}
python tools/check_fitted.py work/fit-save work/fit-load work/hall work/hall-bare
python tools/check_records.py work/records-retry work/ohm
python tools/windows/probe.py $player elevator work/ride-full
python tools/check_elevator.py work/ride-full/log
python tools/ride_timing.py work/video/elevator.webm work/ride-full
```

The optional timing comparison needs OpenCV and NumPy. Use Part 1 from 06:07 to 07:42 with the original webcam layout and both red door passes intact. The script compares image landmarks relative to the first crossing, so keyframe preroll does not change the interval. Native captures sample roughly once a second.

## Sculpture Garden preview

For a fresh install with the local game bundle, extract the whole ZIP and open Play.cmd. To bring saves forward, close both players, keep the old installation and copy its saves directory into the new player before playing. On a board already filled in a previous build, toggle one correct light off and back on to run the comparison again.

In the museum, drag the dispensed postcard down to the kit. If Ohm introduces himself on the first offer, offer it again after the conversation. Take the board to Sprocket at the Glassworks and speak again after she comes back. In the Sculpture Garden the pattern comes from Ohm's Hall of Records entry. Take the repaired board from the sculpture after the farewell.

For a release regression use a copy of the natural pre-puzzle garden save in slot 10. Run from the project root with a fresh output path for each run.

```powershell
python tools/windows/probe.py work/player/tdtwb-win64 brain work/test-brain --saves work/sp1/saves
python tools/check_board.py work/test-brain/log
python tools/windows/probe.py work/player/tdtwb-win64 brain-alt work/test-alt --saves work/sp1/saves
python tools/check_board.py work/test-alt/log --alternate
```

The second route tests a plain X, a mistaken click and its correction, then finishes the record pattern in a different order. Saves are private local fixtures, excluded from the source package. The release supports --live in an isolated probe. Use a clean player directory because a private sp.exe overrides the release in live mode.

## Diode and the pod room

Upgrade by extracting into a new folder and copying saves as above. If a previous build left the reply bar over a different room, reload before speaking to Diode. The new player waits for the departure scene before starting its footsteps.

For a native test use a private copy of the slot 12 save after Ohm leaves.

```powershell
python tools/windows/probe.py work/player/tdtwb-win64 diode work/test-diode --saves work/return2/saves
python tools/check_diode.py work/test-diode/log
python tools/windows/probe.py work/player/tdtwb-win64 diode-wait work/test-wait --saves work/return2/saves
python tools/check_diode.py work/test-wait/log
```

## Videophone

At the pod room phone, use the 1 key to place the first call. After that, use the screen. If a previous preview left the first call stuck on static, return to a save from before dialing.

For testing use the private work/di3/saves slot 9 before delivering the medallion. Run both commands again with videophone-alt, a different output folder and call-1 to test the other reply.

```powershell
python tools/windows/probe.py work/player/tdtwb-win64 videophone work/test-call --saves work/di3/saves
python tools/check_valves.py call-2 work/test-call/log
```

## Border regression

Use a private checkpoint from immediately before the magnetic panel with all four engineers out, saved in slot 9. The example uses the local gate save. Saves are excluded from all packages.

```powershell
python tools/windows/probe.py work/player/tdtwb-win64 border-back work/test-back --saves work/border2/saves
python tools/check_valves.py back work/test-back/log
python tools/windows/probe.py work/player/tdtwb-win64 ending work/test-credits --saves work/border2/saves
python tools/check_valves.py ending work/test-credits/log
```

These headless tests use private save copies. The first submits an incomplete code and backs out to open the menu. The second enters the solution right to left and checks for the final movie, credits and scripted close. Use new output folders for each run.

## Opening fade check

Use a fresh output directory and Python with Pillow for the pixel comparison. No save is needed.

```powershell
python tools/windows/probe.py work/player/tdtwb-win64 fade work/test-fade
python tools/check_fade.py work/test-fade
```

## Continuous Windows regression

Use a fresh directory with space for several thousand screenshots. The first command starts the opening route with seed 1997. In a second terminal use tools/windows/live.py with the same output folder and scene,operation,x,y arguments. reference/full.json records delivered actions after the opening route. Operations c, m, d and u mean click, move, press and release. Times include exploration and inspection. Wait for the corresponding scene and visible controls. The journal is evidence from one run, not a verified unattended macro. Run the checker after the game closes itself. Add --partial during play to locate the next milestone.

```powershell
python tools/windows/probe.py work/player/tdtwb-win64 elevator work/new-full --live --seconds 14400
python tools/check_full.py work/new-full/log
```

This probe uses SDL dummy devices. It does not test the desktop mouse or speaker output. To package an already tested executable, set TESTED_EXE to its absolute path in UCRT64 before running package.sh. The script compares a fresh strip of the build with that file, ignoring only PE timestamp and checksum, and packages the tested bytes.

## Presentation regressions

Use new probe folders and the same private slot 4, 5 and 7 saves described above. Compare a 43.87 second photo click in both modes with the next captured frame. The photo uses the original 16-tick pattern duration of 267 ms. The checker measures channel values, completion and sound, the two mask messages and the opening movie. It needs Pillow. A very busy machine can miss the mid-transition screenshot.

```powershell
python tools/windows/probe.py $player linear work/smooth --smooth --saves work/shoplater/saves
python tools/windows/probe.py $player linear work/classic --saves work/shoplater/saves
python tools/windows/probe.py $player ohm work/mask-test --saves work/fit-save/saves
python tools/windows/probe.py $player logo work/logo-test --smooth
python tools/check_light.py work/smooth work/classic work/mask-test work/logo-test
```

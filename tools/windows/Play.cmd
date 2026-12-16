@echo off
setlocal
pushd "%~dp0" || exit /b 1
for %%F in (TDTWB2.MPX RESOURCE\CURSORS.C95 RESOURCE\TDTWB.C95) do if not exist "game\%%F" (
    echo Run Install.ps1 first. See WINDOWS.md for instructions.
    pause
    exit /b 1
)
if not exist saves mkdir saves
set "config=player.ini"
if /I "%~1"=="smooth" (
    set "config=smooth.ini"
    if not exist smooth.ini (
        >smooth.ini echo [scummvm]
        >>smooth.ini echo worldbroke_linear=true
    )
)
start "" "scummvm.exe" --no-console --no-fullscreen --gfx-mode=surfacesdl --config="%CD%\%config%" --logfile="%CD%\player.log" --savepath="%CD%\saves" --path="%CD%\game" mtropolis:worldbroke
popd

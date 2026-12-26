@echo off
setlocal
set "engine=F:\Downloads\Godot_v4.8-stable_win64.exe\Godot_v4.8-stable_win64.exe"
if not exist "%engine%" set "engine=%~dp0Godot_v4.8-stable_win64.exe"
if not exist "%engine%" (
    echo Can Godot 4.8. Mo game\project.godot bang Godot va nhan F5.
    pause
    exit /b 1
)
if not exist "%~dp0game\.godot\imported" (
    echo Dang nhap model va hinh anh...
    start "" /wait "%engine%" --headless --path "%~dp0game" --import
    if errorlevel 1 exit /b 1
)
if /I "%~1"=="vanguard" (
    start "" "%engine%" --path "%~dp0game" -- --vanguard-range --close-up
) else if /I "%~1"=="tank" (
    start "" "%engine%" --path "%~dp0game" -- --tank-range --close-up
) else if /I "%~1"=="workshop" (
    start "" "%engine%" --path "%~dp0game" -- --arsenal --workshop --titan=7
) else if /I "%~1"=="arsenal" (
    start "" "%engine%" --path "%~dp0game" -- --arsenal --titan=5
) else if /I "%~1"=="titan" (
    start "" "%engine%" --path "%~dp0game" -- --planet=3 --arsenal --titan=5
) else if /I "%~1"=="navy" (
    start "" "%engine%" --path "%~dp0game" -- --planet=1 --spectate --takeover --at=139 --harbor --seed=731
) else (
    start "" "%engine%" --path "%~dp0game"
)

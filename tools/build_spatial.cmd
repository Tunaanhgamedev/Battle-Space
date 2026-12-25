@echo off
setlocal
cd /d "%~dp0.."
if not exist .range_work mkdir .range_work
if not exist .range_work\gdextension_interface.h (
  pushd .range_work
  godot --headless --dump-gdextension-interface
  popd
)
if not defined VCINSTALLDIR (
  for /f "usebackq tokens=*" %%G in (`"%ProgramFiles(x86)%\Microsoft Visual Studio\Installer\vswhere.exe" -latest -property installationPath`) do call "%%G\VC\Auxiliary\Build\vcvars64.bat"
)
cl /nologo /O2 /MT /EHsc /std:c++17 /I.range_work /LD tools\battle_spatial.cpp /Fo.range_work\battle_spatial.obj /link /out:game\battle\battle_spatial.dll /implib:.range_work\battle_spatial.lib

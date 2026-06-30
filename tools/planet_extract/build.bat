@echo off
REM Lean headless planet extractor build (MSVC). Run from repo root or here.
REM Stubs dir is FIRST on the include path so empty common.pch / minimal
REM BasicMath.hpp shadow the heavy real ones; everything else is the real
REM emulator core. No SDL, no Diligent, no graphics linkage.

call "C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat"

cd /d "%~dp0\..\.."
echo Building in: %CD%

set STUBS=tools\planet_extract\stubs
set VCPKG=vcpkg\installed\x64-windows

cl /nologo /TP /std:c++20 /EHsc /O2 /DSTARFLT1 /DNDEBUG ^
  /I %STUBS% ^
  /I src\emul /I src\cpu /I src\disasOV /I src\util /I src\tts /I src\patch ^
  /I %VCPKG%\include ^
  tools\planet_extract\main.cpp ^
  tools\planet_extract\gfxstub.cpp ^
  src\emul\call.cpp ^
  src\cpu\cpu.cpp ^
  src\cpu\8086emu.cpp ^
  src\emul\callstack.c ^
  src\emul\findword.cpp ^
  src\disasOV\global.c ^
  src\emul\fract.cpp ^
  src\util\lodepng.cpp ^
  src\patch\patch.c ^
  /Fe:tools\planet_extract\planet_extract.exe ^
  /Fo:tools\planet_extract\ ^
  /link %VCPKG%\lib\xxhash.lib %VCPKG%\lib\zstd.lib

echo exit code: %ERRORLEVEL%

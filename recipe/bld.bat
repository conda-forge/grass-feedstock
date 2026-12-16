@echo on
cmake -B build -G Ninja %CMAKE_ARGS% ^
    -DPython3_EXECUTABLE="%PYTHON%" ^
    -DWITH_OPENGL=OFF ^
    -DWITH_BZLIB=ON ^
    -DCMAKE_EXE_LINKER_FLAGS="/LIBPATH:%LIBRARY_LIB%" ^
    -DCMAKE_SHARED_LINKER_FLAGS="/LIBPATH:%LIBRARY_LIB%"
if errorlevel 1 exit /b 1

set CMAKE_BUILD_PARALLEL_LEVEL=1
cmake --build build --config Release -j%CPU_COUNT% --verbose
if errorlevel 1 exit /b 1

cmake --install build --config Release
if errorlevel 1 exit /b 1

"%PYTHON%" "%RECIPE_DIR%\fix_fontcap.py"
if errorlevel 1 exit /b 1

:: With /openmp:llvm, the linker finds libomp.lib of Visual Studio first
:: unless /LIBPATH points to conda's. Fail if grass_gis.dll imports the
:: OpenMP runtime of Visual Studio (libomp140.x86_64.dll), which is not
:: installed without Visual Studio. The tests cannot notice, because the
:: CI runners have Visual Studio.
set "GRASS_GIS_DLL="
for /f "delims=" %%f in ('dir /s /b "%LIBRARY_LIB%\grass_gis*.dll"') do set "GRASS_GIS_DLL=%%f"
if not defined GRASS_GIS_DLL exit /b 1
dumpbin /dependents "%GRASS_GIS_DLL%" > omp-dependents.txt
if errorlevel 1 exit /b 1
type omp-dependents.txt
findstr /i "libomp140" omp-dependents.txt && exit /b 1
findstr /i /c:"libomp.dll" omp-dependents.txt || exit /b 1

echo "===== Installed Files ====="
dir /s /b %PREFIX%

echo "===== bin/grass.bat ====="
type %PREFIX%\Library\bin\grass.bat
echo "===== End of bin/grass.bat ====="

#!/bin/sh
set -e

cmake -B build $CMAKE_ARGS \
	-DPython3_EXECUTABLE=$PYTHON \
	-DWITH_BZLIB=ON \
	-DWITH_READLINE=ON \
	-DCMAKE_CXX_FLAGS="$CXXFLAGS -D_LIBCPP_DISABLE_AVAILABILITY"
cmake --build build -j$CPU_COUNT
cmake --install build
$PYTHON "$RECIPE_DIR/fix_fontcap.py"

echo "===== Installed Files ====="
find $PREFIX
echo "===== End of Installed Files ====="

#!/bin/sh
set -e

if [ "$target_platform" = "osx-arm64" ]; then
	# Autotools build: unlike the CMake build, it installs include/Make,
	# which g.extension uses to compile addons with make
	export CXXFLAGS="$CXXFLAGS -D_LIBCPP_DISABLE_AVAILABILITY"

	./configure \
		--prefix="$PREFIX" \
		--with-blas \
		--with-bzlib \
		--with-geos="$PREFIX/bin/geos-config" \
		--with-lapack \
		--with-nls \
		--with-opengl=osx \
		--with-openmp \
		--with-postgres \
		--with-pthread \
		--with-readline \
		--with-x=no || (
			echo "===== config.log ====="
			cat config.log
			exit 1
		)
	sed -Ei 's/^(ICONVLIB *= *$)/\1-liconv/' include/Make/Platform.make

	make -j$CPU_COUNT
	make install
else
	cmake -B build $CMAKE_ARGS \
		-DPython3_EXECUTABLE=$PYTHON \
		-DWITH_BZLIB=ON \
		-DWITH_READLINE=ON \
		-DCMAKE_CXX_FLAGS="$CXXFLAGS -D_LIBCPP_DISABLE_AVAILABILITY"
	cmake --build build -j$CPU_COUNT
	cmake --install build
fi

echo "===== Installed Files ====="
find $PREFIX
echo "===== End of Installed Files ====="

"""Run GRASS pytest files from the source against the installed package

The test files and their conftest.py files come from the source tarball
(source_files in the test section of meta.yaml). The files to run are listed
in pytest_files.txt. The tests create their own data.
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

python_path = subprocess.run(
    [shutil.which("grass"), "--config", "python_path"],
    capture_output=True,
    text=True,
    check=True,
).stdout.strip()
# For the tests and for the tools they start
os.environ["PYTHONPATH"] = os.pathsep.join(
    filter(None, [python_path, os.environ.get("PYTHONPATH")])
)
sys.path.insert(0, python_path)

tests = Path(__file__).with_name("pytest_files.txt").read_text().split()
args = ["-p", "no:cacheprovider", "-ra", *tests]
if sys.platform == "win32":
    # In 8.5.0 on Windows, sessions started with grass.script.setup.init have
    # a doubled GISBASE, so tools do not find color rules (OSGeo/grass#8311).
    args.extend(
        f"--deselect={test}"
        for test in (
            "raster/r.out.gdal/tests/r_out_gdal_test.py::test_cog",
            "raster/r.slope.aspect/tests/r_slope_aspect_test.py::test_repeated_output",
            "python/grass/jupyter/tests/grass_jupyter_map_test.py::test_created_with_env",
            "python/grass/jupyter/tests/grass_jupyter_map_test.py::test_created_with_session",
        )
    )
sys.exit(pytest.main(args))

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

if sys.platform == "win32":
    # Keep only the conda environment and Windows on PATH, as GRASS CI does.
    # grass.lib adds all directories on PATH to the DLL search, and programs
    # on the CI runners have incompatible DLLs of libraries GRASS uses.
    keep = tuple(
        os.path.normcase(path) for path in (sys.prefix, os.environ["SystemRoot"])
    )
    os.environ["PATH"] = os.pathsep.join(
        path
        for path in os.environ["PATH"].split(os.pathsep)
        if os.path.normcase(path).startswith(keep)
    )

tests = Path(__file__).with_name("pytest_files.txt").read_text().split()
args = ["-p", "no:cacheprovider", "-ra", *tests]
if sys.platform == "win32":
    # db.test needs the diff program. test_grass_lib_usable_after_init is
    # marked as an expected failure on Windows (strict xfail), but the reason
    # applies only to MinGW builds, so it passes here.
    args.extend(
        f"--deselect={test}"
        for test in (
            "scripts/db.test/tests/db_test_test.py",
            "python/grass/script/tests/grass_script_setup_lib_loading_test.py::test_grass_lib_usable_after_init",
        )
    )
sys.exit(pytest.main(args))

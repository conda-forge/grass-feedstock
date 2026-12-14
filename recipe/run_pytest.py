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
sys.exit(pytest.main(["-p", "no:cacheprovider", "-ra", *tests]))

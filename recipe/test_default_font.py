"""Draw text with the default font and check that something is drawn"""

import os
import tempfile
from pathlib import Path

import grass.script as gs
from PIL import Image

with tempfile.TemporaryDirectory() as directory:
    image_file = Path(directory, "text.png")
    env = os.environ.copy()
    # The png driver draws the text even without the list of fonts.
    env["GRASS_RENDER_IMMEDIATE"] = "cairo"
    env["GRASS_RENDER_FILE"] = str(image_file)
    gs.run_command("d.text", text="GRASS", size=20, color="black", env=env)
    with Image.open(image_file) as image:
        darkest, _ = image.convert("L").getextrema()
assert darkest < 128, "No text drawn with the default font"

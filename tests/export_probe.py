"""Generate only synthetic ellipses. Pass the reviewed PSD2Live app root."""

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw
from psd_tools import PSDImage

scripts = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(scripts))
from production import digest, rig


def synthetic(path):
    psd = PSDImage.new("RGBA", (512, 512))
    for name, xy, size, color in [
        ("Topwear", (100, 350), (300, 220), "blue"),
        ("Face", (100, 50), (300, 330), "tan"),
        ("EyeWhite_L", (150, 175), (75, 40), "white"),
        ("EyeWhite_R", (280, 175), (75, 40), "white"),
        ("Iris_L", (170, 177), (35, 35), "black"),
        ("Iris_R", (300, 177), (35, 35), "black"),
        ("Mouth", (220, 290), (70, 33), "maroon"),
    ]:
        im = Image.new("RGBA", size)
        ImageDraw.Draw(im).ellipse((0, 0, size[0] - 1, size[1] - 1), fill=color)
        psd.create_pixel_layer(im, name=name, left=xy[0], top=xy[1])
    psd.save(path)


def run(app, work):
    source = work / "test.psd"
    synthetic(source)
    before = digest(source)
    raw = work / "raw"
    fixed = work / "fixed"
    rig(app / "bin/PSD2Live", source, raw)

    def invoke(folder, *args):
        output = subprocess.check_output(
            [
                sys.executable,
                "-B",
                str(scripts / "cubism.py"),
                str(app),
                str(folder / "avatar.model3.json"),
                *map(str, args),
            ]
        )
        return json.loads(output)

    project = raw / "avatar.cmo3"
    report = invoke(raw, "pair", project)
    # Template choice for this synthetic geometry only.
    recipe = work / "recipe.json"
    recipe.write_text(
        json.dumps(
            {k: r["uniform_keys"][-1] for k, r in report.items() if r["unsafe_keys"]}
        )
    )
    invoke(raw, "repair", project, recipe, fixed, "--margin", ".25")
    for path in raw.glob("*.json"):
        shutil.copyfile(path, fixed / path.name)
    shutil.copytree(raw / "avatar.2048", fixed / "avatar.2048")
    result = invoke(fixed, "check")
    if (result["base"]["samples"], result["sweep"]["samples"]) != (165, 1353) or digest(
        source
    ) != before:
        raise RuntimeError("unexpected coverage or changed input")
    print(result)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as temp:
        run(Path(sys.argv[1]).resolve(), Path(temp))

"""Assemble authorized PNG layers and optional shader bakes into a new PSD."""

import argparse
from pathlib import Path

from PIL import Image, ImageChops
from production import read_json
from psd_tools import PSDImage


def assemble(recipe, output):
    root = recipe.resolve().parent
    config = read_json(recipe)

    def load(name, mode="RGBA"):
        path = (root / name).resolve(strict=True)
        if not path.is_relative_to(root):
            raise ValueError("image outside recipe directory")
        with Image.open(path, formats=["PNG"]) as image:
            return image.convert(mode)

    base = load(config["neutral"])
    composite = Image.new("RGBA", base.size)
    doc = PSDImage.new("RGBA", base.size)
    expected = []
    for layer in config["layers"]:
        name = layer["name"]
        x, y = layer.get("offset", [0, 0])
        image = load(layer["file"])
        if (
            not name
            or x < 0
            or y < 0
            or x + image.width > base.width
            or y + image.height > base.height
        ):
            raise ValueError("invalid placement")
        if "mask" in layer:
            mask = load(layer["mask"], "L")
            if mask.size != image.size:
                raise ValueError("mask size mismatch")
            image.putalpha(ImageChops.multiply(image.getchannel("A"), mask))
        composite.alpha_composite(image, (x, y))
        if "bake" in layer:
            art = load(layer["bake"])
            if art.size != image.size:
                raise ValueError("bake size mismatch")
            art.putalpha(image.getchannel("A"))
            image = art
        box = image.getchannel("A").getbbox()
        if not box:
            raise ValueError("empty layer")
        crop = image.crop(box)
        pos = (x + box[0], y + box[1])
        doc.create_pixel_layer(crop, name=name, left=pos[0], top=pos[1])
        expected.append((name, pos, crop))
    if not expected or composite.tobytes() != base.tobytes():
        raise ValueError("neutral RGBA mismatch before bake")
    from io import BytesIO

    data = BytesIO()
    doc.save(data)
    data.seek(0)
    reopened = PSDImage.open(data)
    if len(reopened) != len(expected):
        raise ValueError("layer count")
    for layer, (name, pos, image) in zip(reopened, expected):
        if (
            layer.name != name
            or layer.offset != pos
            or layer.topil().convert("RGBA").tobytes() != image.tobytes()
        ):
            raise ValueError("layer readback mismatch")
    with output.open("xb") as stream:
        stream.write(data.getvalue())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("recipe", type=Path)
    parser.add_argument("output", type=Path)
    assemble(**vars(parser.parse_args()))
